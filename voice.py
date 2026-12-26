"""Text file -> natural voice WAV, made on a free Colab T4 GPU.

English uses Kokoro (Apache-2.0), with a different voice for each character. Other languages, and voice cloning
with --ref, use Chatterbox (MIT licence).

usage: .venv\\Scripts\\python.exe voice.py script.txt voice.wav [--lang hi] [--ref my_voice.wav]
       .venv\\Scripts\\python.exe voice.py --self-test

Also writes voice.json next to the WAV: [{line, text, start, end}] in seconds, one entry per sentence. English
entries also have the exact time of every word.
English lines can start with a Kokoro voice name, such as [af_heart] Hello. Without one the voice is am_fenrir.
--lang  hi (default) uses the dedicated Hindi model; en, es, ar and 20 others use the multilingual one.
--ref   10 s of clean speech to clone. Only your own voice, or one you have permission to use.
The script text and --ref clip go to a temporary Colab machine, which is released at the end.
Run `colab usage` once in a terminal first, to sign in.
"""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path

CODE = "git+https://github.com/resemble-ai/chatterbox@cc812d31d4a9b05452a1b906b086f5417a4cbd4a"
BASE = ("ResembleAI/chatterbox", "5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18")
HINDI = ("ResembleAI/Chatterbox-Multilingual-hi", "82ca71273cc2a9ab19efdf8315f865c1a5af0ee7")
MAX_CHARS = 250  # the model stops at 40 s of speech per call
PAUSE = 0.25     # seconds between sentences
KOKORO = "hexgrad/Kokoro-82M"
DEFAULT_VOICE = "am_fenrir"
SPEED = 1.08
SPACY = "https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"


def split_text(text):
    """Sentences (English or Hindi), each at most MAX_CHARS, cut at a comma or space when longer."""
    out = []
    for s in re.split(r"(?<=[.!?।॥])\s+", text):
        s = s.strip().rstrip("।॥").strip()
        while len(s) > MAX_CHARS:
            cut = max(s.rfind(",", 0, MAX_CHARS), s.rfind(" ", 0, MAX_CHARS))
            cut = cut if cut > 0 else MAX_CHARS
            out.append(s[:cut].strip(" ,"))
            s = s[cut:].strip(" ,")
        if s:
            out.append(s)
    return out


def read_lines(path):
    """[(line number, sentence)] for every non-empty line; line numbers start at 0."""
    lines = [t for t in Path(path).read_text(encoding="utf-8-sig").splitlines() if t.strip()]
    return [(n, s) for n, t in enumerate(lines) for s in split_text(t)]


def split_voice(text):
    """'[af_heart] Hello' -> ('af_heart', 'Hello')"""
    m = re.match(r"\[([ab][fm]_[a-z]+)\]\s*(.+)", text)
    return m.groups() if m else (DEFAULT_VOICE, text)


def trim(wav, rate, quiet=0.01):
    """The sound without the silence around it, and how many seconds were cut from the start."""
    import numpy as np

    loud = np.flatnonzero(np.abs(wav) > quiet)
    if not len(loud):
        return wav, 0.0
    first = max(0, loud[0] - int(0.04 * rate))
    return wav[first:loud[-1] + int(0.08 * rate)], first / rate


def on_gpu_english():
    import numpy as np
    from kokoro import KPipeline

    rate, t, audio, times, pipes = 24000, 0.0, [], [], {}
    lines = [x for x in Path("/content/script.txt").read_text(encoding="utf-8-sig").splitlines() if x.strip()]
    for n, line in enumerate(lines):
        voice, line = split_voice(line.strip())
        pipe = pipes.setdefault(voice[0], KPipeline(lang_code=voice[0], repo_id=KOKORO))
        for s in split_text(line):
            parts, words, length = [], [], 0.0
            for r in pipe(s, voice=voice, speed=SPEED):
                wav = r.audio.numpy()
                for tok in r.tokens or []:
                    if tok.start_ts is None or not re.search(r"\w", tok.text):
                        if words:
                            words[-1]["w"] += tok.text.strip()      # punctuation stays on the word before it
                    elif words and not space:
                        words[-1]["w"] += tok.text                   # the second half of a word such as don't
                        words[-1]["end"] = round(t + length + tok.end_ts, 3)
                    else:
                        words.append({"w": tok.text, "start": round(t + length + tok.start_ts, 3), "end": round(t + length + tok.end_ts, 3)})
                    space = bool(tok.whitespace)
                parts.append(wav)
                length += len(wav) / rate
            wav, cut = trim(np.concatenate(parts), rate)
            for w in words:
                w["start"], w["end"] = round(max(t, w["start"] - cut), 3), round(w["end"] - cut, 3)
            end = t + len(wav) / rate
            times.append({"line": n, "text": s, "start": round(t, 3), "end": round(end, 3), "words": words})
            audio += [wav, np.zeros(int(PAUSE * rate), dtype=np.float32)]
            t = end + PAUSE
    save(audio, rate, times, t)


def save(audio, rate, times, seconds):
    import numpy as np, soundfile as sf

    sf.write("/content/voice.wav", np.concatenate(audio), rate)
    Path("/content/voice.json").write_text(json.dumps(times, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(times)} sentences, {seconds:.1f} s of speech")


def on_gpu(lang, ref):
    import librosa, numpy as np, torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    from huggingface_hub import hf_hub_download

    def get(repo, name):
        return hf_hub_download(repo[0], name, revision=repo[1])

    model = Path("/content/model")
    model.mkdir(exist_ok=True)
    tokenizer, decoder = "grapheme_mtl_merged_expanded_v1.json", get(BASE, "s3gen.pt")
    for name in ("ve.pt", "conds.pt", "Cangjie5_TC.json"):
        (model / name).symlink_to(get(BASE, name))
    if lang == "hi":
        t3 = "t3_hi.safetensors"
        (model / t3).symlink_to(get(HINDI, t3))
        (model / tokenizer).symlink_to(get(HINDI, tokenizer))
        # The Hindi decoder file omits two constant tables the loader insists on; the base file has them.
        base = torch.load(decoder, map_location="cpu", weights_only=True)
        weights = torch.load(get(HINDI, "s3gen_v3.pt"), map_location="cpu", weights_only=True)
        weights |= {k: base[k] for k in ("tokenizer._mel_filters", "tokenizer.window")}
        torch.save(weights, model / "s3gen.pt")
        del base, weights
    else:
        t3 = "t3_mtl23ls_v3.safetensors"
        (model / t3).symlink_to(get(BASE, t3))
        (model / tokenizer).symlink_to(get(BASE, tokenizer))
        (model / "s3gen.pt").symlink_to(decoder)

    tts = ChatterboxMultilingualTTS.from_local(model, "cuda", t3_model=t3)
    if ref:
        tts.prepare_conditionals("/content/ref.wav")
    audio, times, t = [], [], 0.0
    for n, s in read_lines("/content/script.txt"):
        wav = tts.generate(s, language_id=lang).squeeze(0).numpy()
        wav, _ = librosa.effects.trim(wav, top_db=40)  # the model leaves up to 0.6 s of silence
        end = t + len(wav) / tts.sr
        times.append({"line": n, "text": s, "start": round(t, 3), "end": round(end, 3)})
        audio += [wav, np.zeros(int(PAUSE * tts.sr), dtype=np.float32)]
        t = end + PAUSE
    save(audio, tts.sr, times, t)


def make(script, out, lang="hi", ref=None):
    from gpu import run_on_gpu

    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    py = "/content/env/bin/python"
    with tempfile.TemporaryDirectory() as td:
        wav, times, uploads = Path(td) / "v.wav", Path(td) / "v.json", [(__file__, "/content/voice.py"), (script, "/content/script.txt")]
        if ref:
            clip = Path(td) / "ref.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(ref), "-t", "15", "-ac", "1", "-ar", "24000", str(clip)], check=True)
            uploads.append((clip, "/content/ref.wav"))
        # Colab's own Python and torch are newer than Chatterbox supports, so it gets a separate environment.
        # setuptools<81: the watermarker imports pkg_resources, which newer versions dropped.
        packages = ["kokoro==0.9.4", "torch==2.6.0", "transformers==5.2.0", "pip", SPACY] if lang == "en" and not ref else ["setuptools<81", CODE]
        run_on_gpu(uploads,
                   [["uv", "venv", "-q", "--python", "3.11", "/content/env"],
                    ["uv", "pip", "install", "-q", "--python", py, "soundfile", *packages],
                    [py, "/content/voice.py", "--on-gpu", "--lang", lang] + (["--ref", "yes"] if ref else [])],
                   [(wav, "/content/voice.wav"), (times, "/content/voice.json")])
        out.write_bytes(wav.read_bytes())
        out.with_suffix(".json").write_bytes(times.read_bytes())
    print(f"saved {out}")


def self_test():
    assert split_text("नमस्ते दोस्तों। आज कुछ नया सीखते हैं! चलो शुरू करें") == ["नमस्ते दोस्तों", "आज कुछ नया सीखते हैं!", "चलो शुरू करें"]
    assert split_text("Costs 3.5 lakh. Really? Yes.") == ["Costs 3.5 lakh.", "Really?", "Yes."]
    long = split_text("word " * 200)
    assert all(len(s) <= MAX_CHARS for s in long) and " ".join(long).split() == ["word"] * 200
    assert split_text("  । ") == []
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "s.txt"
        f.write_text("एक। दो।\n\nतीन\n", encoding="utf-8")
        assert read_lines(f) == [(0, "एक"), (0, "दो"), (1, "तीन")]
    assert split_voice("[af_heart] Hi there.") == ("af_heart", "Hi there.") and split_voice("Hi.") == (DEFAULT_VOICE, "Hi.")
    import numpy as np
    wav, cut = trim(np.concatenate([np.zeros(500), np.ones(1000), np.zeros(700)]), 1000)
    assert len(wav) == 40 + 1000 + 79 and cut == 0.46
    assert trim(np.zeros(10), 1000)[1] == 0.0
    print("self-test ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--lang", default="hi")
    ap.add_argument("--ref")
    ap.add_argument("--on-gpu", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
    elif a.on_gpu:
        on_gpu_english() if a.lang == "en" and not a.ref else on_gpu(a.lang, a.ref)
    elif not (a.script and a.out):
        ap.error("give a script text file and an output .wav")
    elif not read_lines(a.script):
        sys.exit(f"{a.script} has no text")
    elif a.ref and not Path(a.ref).is_file():
        sys.exit(f"--ref file not found: {a.ref}")
    else:
        make(a.script, a.out, a.lang, a.ref)
