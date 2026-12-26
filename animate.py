"""Still images -> moving anime clips, made on a free Colab T4 GPU with FastWan 2.2 5B (Apache-2.0).

usage: .venv\\Scripts\\python.exe animate.py jobs.json out_folder
       .venv\\Scripts\\python.exe animate.py --self-test

jobs.json: [{"image": "images/01.png", "motion": "his hair blows in the wind, he slowly turns to the camera", "seconds": 3.2}, ...]
Image paths are relative to jobs.json. The clips are saved as 01.mp4, 02.mp4, ... in that order.
"""
import json, math, sys, tempfile, zipfile
from pathlib import Path

REPO, REV = "FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers", "3e187042a324f6f5fb68fd22110a78725253de8f"
FPS = 24
MAX_FRAMES = 121                  # the longest the model was trained on
SKIP = 8                          # the first frames are pale while the motion starts, so they are cut
MAX_SECONDS = (MAX_FRAMES - SKIP) / FPS
# A small fast decoder (MIT licence); the model's own one needs 3 minutes per clip on this GPU.
DECODER = "https://raw.githubusercontent.com/madebyollin/taehv/9055eee0391548d1787938d040a161cbe396bf98/"
STEPS = (1000, 757, 522)          # the noise levels this fast version was trained for


def clip_size(frames):
    """The size the model was trained on, or a smaller one for long clips, which would not fit in 15 GB."""
    return (704, 1280) if frames <= 89 else (576, 1024)


def frame_count(seconds):
    """The model makes 4n+1 frames. Round up, so the clip still covers the scene after the first frames are cut."""
    return min(MAX_FRAMES, max(33, 4 * math.ceil((seconds * FPS + SKIP - 1) / 4) + 1))


def on_gpu():
    import gc, os, subprocess, time

    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
    import numpy as np, torch
    from diffusers import AutoencoderKLWan, WanTransformer3DModel
    from PIL import Image, ImageOps
    from transformers import AutoTokenizer, UMT5EncoderModel

    jobs = json.loads(Path("/content/jobs.json").read_text(encoding="utf-8"))
    torch.set_grad_enabled(False)

    def load(cls, part, dtype):
        return cls.from_pretrained(REPO, subfolder=part, revision=REV, torch_dtype=dtype, device_map={"": 0}).eval()

    def free():
        gc.collect()
        torch.cuda.empty_cache()

    # The three models do not fit in 15 GB together, so they take turns.
    tok = AutoTokenizer.from_pretrained(REPO, subfolder="tokenizer", revision=REV)
    enc = load(UMT5EncoderModel, "text_encoder", torch.bfloat16)
    enc.encoder.embed_tokens = enc.shared
    texts = []
    for j in jobs:
        t = tok(j["motion"], padding="max_length", max_length=512, truncation=True, return_tensors="pt").to("cuda")
        e = enc(t.input_ids, t.attention_mask).last_hidden_state
        texts.append((e * t.attention_mask[..., None]).half().cpu())
    del enc
    free()

    vae = load(AutoencoderKLWan, "vae", torch.float32)
    mean = torch.tensor(vae.config.latents_mean, device="cuda").view(1, -1, 1, 1, 1)
    std = torch.tensor(vae.config.latents_std, device="cuda").view(1, -1, 1, 1, 1)
    firsts = []
    for j in jobs:
        img = ImageOps.fit(Image.open(f"/content/{j['file']}").convert("RGB"), clip_size(j["frames"]), Image.LANCZOS)
        x = torch.from_numpy(np.array(img)).float().permute(2, 0, 1)[None, :, None].cuda() / 127.5 - 1
        firsts.append(((vae.encode(x).latent_dist.mode() - mean) / std).cpu())
    del vae
    free()

    net = load(WanTransformer3DModel, "transformer", torch.float16)
    latents = []
    for n, (j, text, first) in enumerate(zip(jobs, texts, firsts), 1):
        start, gen = time.time(), torch.Generator("cuda").manual_seed(j.get("seed", n))
        first, text = first.cuda(), text.cuda()
        shape = (1, first.shape[1], (j["frames"] - 1) // 4 + 1, *first.shape[-2:])
        keep = torch.ones(1, 1, *shape[2:], device="cuda")
        keep[:, :, 0] = 0                              # frame 1 is the still image and stays untouched
        x = torch.randn(shape, generator=gen, device="cuda")
        for i, t in enumerate(STEPS):
            x = (1 - keep) * first + keep * x
            times = (keep[0, 0, :, ::2, ::2] * t).flatten()[None]
            flow = net(x.half(), timestep=times, encoder_hidden_states=text, return_dict=False)[0].float()
            x = x - t / 1000 * flow                    # the model's guess of the finished clip
            del flow
            if i + 1 < len(STEPS):
                s = STEPS[i + 1] / 1000
                x = (1 - s) * x + s * torch.randn(shape, generator=gen, device="cuda")
        latents.append(((1 - keep) * first + keep * x).cpu())
        del first, text, keep, x
        free()
        print(f"clip {n}/{len(jobs)}: {j['frames']} frames, {time.time() - start:.0f} s", flush=True)
    print(f"peak GPU memory {torch.cuda.max_memory_allocated() / 2**30:.1f} GB")
    del net
    free()

    from taehv import TAEHV
    dec = TAEHV("/content/taew2_2_super.pth").half().cuda()
    with zipfile.ZipFile("/content/clips.zip", "w") as z:
        for n, lat in enumerate(latents, 1):
            start = time.time()
            video = dec.decode_video(lat.half().cuda().transpose(1, 2), parallel=False, show_progress_bar=False)[0]
            video = video.float()
            still, video = video[:1], video[SKIP:]     # match the colours of the moving frames to the still
            m, d = video.mean((0, 2, 3), keepdim=True), video.std((0, 2, 3), keepdim=True)
            video = (video - m) / d * still.std((0, 2, 3), keepdim=True) + still.mean((0, 2, 3), keepdim=True)
            frames = (video.clamp(0, 1) * 255).round().byte().permute(0, 2, 3, 1).cpu().numpy()
            out = f"/content/{n:02d}.mp4"
            size = f"{frames.shape[2]}x{frames.shape[1]}"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", size, "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", out], input=frames.tobytes(), check=True)
            z.write(out, f"{n:02d}.mp4")
            print(f"saved clip {n}/{len(jobs)}: {time.time() - start:.0f} s", flush=True)


def make(jobs, out, base="."):
    from gpu import run_on_gpu

    files = [Path(base) / j["image"] for j in jobs]
    remote = [{"file": f"still{i}{f.suffix}", "motion": j["motion"], "frames": frame_count(j["seconds"])} for i, (j, f) in enumerate(zip(jobs, files))]
    with tempfile.TemporaryDirectory() as td:
        listing, got = Path(td) / "jobs.json", Path(td) / "clips.zip"
        listing.write_text(json.dumps(remote), encoding="utf-8")
        run_on_gpu([(__file__, "/content/animate.py"), (listing, "/content/jobs.json")] + [(f, f"/content/{r['file']}") for f, r in zip(files, remote)],
                   [["uv", "pip", "install", "-q", "--system", "diffusers==0.43.0", "transformers", "accelerate"],
                    ["wget", "-q", "-P", "/content", DECODER + "taehv.py", DECODER + "taew2_2_super.pth"],
                    ["python3", "/content/animate.py", "--on-gpu"]],
                   [(got, "/content/clips.zip")])
        Path(out).mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(got) as z:
            z.extractall(out)
            print(f"saved {len(z.namelist())} clips in {out}")


def self_test():
    assert all(side % 32 == 0 for n in (33, 121) for side in clip_size(n))
    assert [frame_count(s) for s in (0.5, 2.0, MAX_SECONDS, 9)] == [33, 57, 121, 121]
    for s in range(5, 48):
        n = frame_count(s / 10)
        assert (n - 1) % 4 == 0 and n - SKIP >= min(MAX_SECONDS, s / 10) * FPS - 1e-6, s
    print("self-test ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif sys.argv[1:] == ["--on-gpu"]:
        on_gpu()
    elif len(sys.argv) == 3 and not sys.argv[1].startswith("-"):
        make(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig")), sys.argv[2], Path(sys.argv[1]).parent)
    else:
        sys.exit(__doc__)
