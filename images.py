"""Text prompts -> vertical AI images, made on a free Colab T4 GPU with FLUX.2 klein 4B (Apache-2.0).

usage: .venv\\Scripts\\python.exe images.py prompts.txt out_folder [--same-character | --ref hero.png] [--square] [--seed 1]

prompts.txt has one English prompt per line; the images are saved as 01.png, 02.png, ... in that order.
--same-character  image 1 becomes the reference for all others, so the same person or creature stays in every scene.
--ref             a picture of the hero; every scene copies the hero's face, hair and clothes from it.
A line that starts with [no hero] is made without the reference.
--square          1024x1024, for a profile picture.
"""
import argparse, sys, tempfile, zipfile
from pathlib import Path

REPO, REV = "black-forest-labs/FLUX.2-klein-4B", "e7b7dc27f91deacad38e78976d1f2b499d76a294"
NO_HERO = "[no hero]"
W, H = 768, 1360  # about 9:16, and both divide by 16 as the model needs


def read_prompts(path):
    """[(prompt, whether it uses the reference picture)]"""
    lines = [p.strip() for p in Path(path).read_text(encoding="utf-8-sig").splitlines() if p.strip()]
    return [(p.removeprefix(NO_HERO).strip(), not p.startswith(NO_HERO)) for p in lines]


def on_gpu(same_character, seed, width, height, ref):
    import gc, os, time

    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
    import torch
    from diffusers import Flux2KleinPipeline, Flux2Transformer2DModel

    # The T4 has no memory-saving attention or convolution for bfloat16, so those two steps run in another format.
    F, half = torch.nn.functional, torch.bfloat16
    attention, conv = F.scaled_dot_product_attention, F.conv2d

    def light_attention(query, key, value, *args, **kw):
        if query.dtype != half:
            return attention(query, key, value, *args, **kw)
        return attention(query.half(), key.half(), value.half(), *args, **kw).to(half)

    def light_conv(input, weight, bias=None, *args, **kw):
        if input.dtype != half:
            return conv(input, weight, bias, *args, **kw)
        return conv(input.float(), weight.float(), None if bias is None else bias.float(), *args, **kw).to(half)

    F.scaled_dot_product_attention, F.conv2d = light_attention, light_conv

    def load(**skip):
        return Flux2KleinPipeline.from_pretrained(REPO, revision=REV, torch_dtype=torch.bfloat16, device_map="cuda", **skip)

    # The text encoder and the image model do not fit in 15 GB together, so they take turns.
    enc = load(transformer=None, vae=None)
    with torch.no_grad():
        embeds = [(enc.encode_prompt(p)[0].cpu(), hero) for p, hero in read_prompts("/content/prompts.txt")]
    del enc
    gc.collect()
    torch.cuda.empty_cache()

    # In float16 the T4 makes a picture in 12 seconds, in bfloat16 it needs 62. Only the decoder stays in bfloat16.
    net = Flux2Transformer2DModel.from_pretrained(REPO, subfolder="transformer", revision=REV, torch_dtype=torch.float16, device_map={"": 0})
    pipe = load(text_encoder=None, tokenizer=None, transformer=net)
    decode = pipe.vae.decode
    pipe.vae.decode = lambda z, **kw: decode(z.to(half), **kw)
    hero = None
    if ref:
        from PIL import Image
        hero = Image.open("/content/hero.png").convert("RGB")
        hero.thumbnail((1024, 1024))
    with zipfile.ZipFile("/content/images.zip", "w") as z:
        for i, (e, use_hero) in enumerate(embeds, 1):
            t = time.time()
            img = pipe(image=hero if use_hero else None, prompt_embeds=e.to("cuda", torch.float16), width=width, height=height, num_inference_steps=4, guidance_scale=1.0,
                       generator=torch.Generator("cuda").manual_seed(seed + i)).images[0]
            if same_character and hero is None and use_hero:
                hero = img
            img.save(f"/content/{i:02d}.png")
            z.write(f"/content/{i:02d}.png", f"{i:02d}.png")
            print(f"image {i}/{len(embeds)}: {time.time() - t:.0f} s")
    print(f"peak GPU memory {torch.cuda.max_memory_allocated() / 2**30:.1f} GB")


def make(prompts, out, same_character, seed, square=False, ref=None):
    from gpu import run_on_gpu

    args = ["--on-gpu", "--seed", str(seed)] + (["--same-character"] if same_character else []) + (["--square"] if square else []) + (["--ref", "yes"] if ref else [])
    uploads = [(__file__, "/content/images.py"), (prompts, "/content/prompts.txt")] + ([(ref, "/content/hero.png")] if ref else [])
    with tempfile.TemporaryDirectory() as td:
        got = Path(td) / "images.zip"
        run_on_gpu(uploads,
                   [["uv", "pip", "install", "-q", "--system", "diffusers==0.43.0", "transformers", "accelerate"],
                    ["python3", "/content/images.py", *args]],
                   [(got, "/content/images.zip")])
        Path(out).mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(got) as z:
            z.extractall(out)
            print(f"saved {len(z.namelist())} images in {out}")


def self_test():
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "p.txt"
        f.write_text("a cat\n\n[no hero] a city\n", encoding="utf-8")
        assert read_prompts(f) == [("a cat", True), ("a city", False)]
    assert W % 16 == H % 16 == 0
    print("self-test ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompts", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--same-character", action="store_true")
    ap.add_argument("--square", action="store_true")
    ap.add_argument("--ref")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--on-gpu", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
    elif a.on_gpu:
        on_gpu(a.same_character, a.seed, *((1024, 1024) if a.square else (W, H)), a.ref)
    elif not (a.prompts and a.out):
        ap.error("give a prompts file and an output folder")
    elif not read_prompts(a.prompts):
        sys.exit(f"{a.prompts} has no prompts")
    elif a.ref and not Path(a.ref).is_file():
        sys.exit(f"--ref file not found: {a.ref}")
    else:
        make(a.prompts, a.out, a.same_character, a.seed, a.square, a.ref)
