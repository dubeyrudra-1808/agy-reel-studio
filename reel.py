"""reel.json -> finished 1080x1920 reel: AI voices, AI pictures that move, captions, sound, checks.

usage: .venv\\Scripts\\python.exe reel.py draft  reels\\my-reel\\reel.json    voice, images, first edit, contact sheet
       .venv\\Scripts\\python.exe reel.py render reels\\my-reel\\reel.json    final video from work/plan.json, after you improved it
       .venv\\Scripts\\python.exe reel.py --self-test

reel.json:
{"title": "hook on screen, 7 words at most",
 "lang": "en",                      voice and captions: en, hi and 21 others; Hindi in Devanagari
 "voices": {"hero": "am_fenrir", "friend": "af_heart"},   English only: one Kokoro voice per speaker
 "clone": "channel/voice.wav",      optional: 10 s of clean speech to clone, only the user's own or with permission
 "style": "bold-bounce",            a folder in pack/ with a 9:16 theme
 "look": "Stylized 3D animated film still, moody cinematic light",   added to every image prompt
 "hero": "channel/hero.png",        picture of the hero: face, hair and clothes are copied into every scene
 "same_character": true,            without a hero picture: scene 1's person or creature stays in every scene
 "music": "music/track.mp3",        optional; must be licensed for commercial use
 "scenes": [{"say": "one or two short sentences", "show": "what the picture shows, in English",
             "move": "how the people, hair, light and camera move, in English",
             "who": "friend"}, ...],
            without "move" the picture stays still; without "who" the first voice speaks;
            add "hero": false to a scene where the hero is not visible
 "caption": "Instagram caption", "hashtags": ["#one", "#two"],
 "youtube_title": "under 90 characters", "sound": "trending sound to look for in the app, or empty"}

draft writes work/plan.json (the edit) and contact_sheet.png. render writes final.mp4, and puts the
video and its copy-paste text in UPLOAD/ for the user.
draft makes only the voices, pictures and clips whose text changed, but always writes a new plan.json.
"""
import ctypes, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PACK = ROOT / "pack"
CORE = PACK / "video-studio-core" / "scripts"
GENRE = "faceless-explainer"


def stay_awake():
    """Windows does not go to sleep by itself until this program ends. Closing the lid still puts it to sleep."""
    if os.name == "nt":
        keep_on, system = 0x80000000, 0x00000001
        return ctypes.windll.kernel32.SetThreadExecutionState(ctypes.c_uint(keep_on | system)) != 0


def load(path):
    r = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    bad = []
    scenes = r.get("scenes") or []
    if len(scenes) < 3:
        bad.append("needs at least 3 scenes")
    for i, s in enumerate(scenes, 1):
        for key in ("say", "show"):
            if not str(s.get(key, "")).strip():
                bad.append(f"scene {i} has no '{key}'")
    for key in ("title", "caption", "hashtags", "youtube_title"):
        if not r.get(key):
            bad.append(f"needs '{key}'")
    if len(str(r.get("youtube_title", ""))) > 90:
        bad.append("'youtube_title' is over 90 characters")
    theme = PACK / r.setdefault("style", "bold-bounce") / "theme.json"
    if not theme.is_file():
        bad.append(f"style '{r['style']}' not found in pack/")
    else:
        t = json.loads(theme.read_text(encoding="utf-8"))
        if t.get("matte") or t.get("format") != "9:16":
            bad.append(f"style '{r['style']}' needs a filmed speaker or is not 9:16; pick another")
    for key in ("music", "hero", "clone"):
        if r.get(key) and not (ROOT / r[key]).is_file():
            bad.append(f"{key} file not found: {r[key]}")
    r.setdefault("lang", "en")
    for i, s in enumerate(scenes, 1):
        if s.get("who") and s["who"] not in r.get("voices", {}):
            bad.append(f"scene {i}: '{s['who']}' is not in 'voices'")
    if bad:
        sys.exit("reel.json problems:\n- " + "\n- ".join(bad))
    return r


def spoken(r, scene):
    """The line for voice.py, with the speaker's voice in front of English lines."""
    text = one_line(scene["say"])
    voices = r.get("voices") or {}
    if r["lang"] != "en" or r.get("clone") or not voices:
        return text
    return f"[{voices[scene['who']] if scene.get('who') else next(iter(voices.values()))}] {text}"


def one_line(text):
    return " ".join(str(text).split())


def image_prompt(look, scene):
    text = one_line(f"{look}. {scene['show']}. Vertical composition, no text.".lstrip(". "))
    return text if scene.get("hero", True) else f"[no hero] {text}"


def same_as_before(path, text):
    """Write text to path; True when it already held exactly that."""
    same = path.is_file() and path.read_text(encoding="utf-8") == text
    path.write_text(text, encoding="utf-8")
    return same


def scene_lengths(sentences, count):
    """Seconds each scene's image stays up: from its first word to the next scene's first word."""
    starts = [next(s["start"] for s in sentences if s["line"] == n) for n in range(count)]
    starts[0] = 0.0
    return [round(b - a, 3) for a, b in zip(starts, starts[1:] + [sentences[-1]["end"] + 0.4])]


def word_times(sentences):
    """Words spread over their sentence by length. shortcut: up to ~0.2 s off, use transcribe.py --text if it shows."""
    out = []
    for s in sentences:
        words = s.get("words")  # the English voice reports exact times
        if not words:
            words, t = [], s["start"]
            step = (s["end"] - s["start"]) / sum(len(w) + 1 for w in s["text"].split())
            for w in s["text"].split():
                end = t + step * (len(w) + 1)
                words.append({"w": w, "start": round(t, 3), "end": round(end, 3)})
                t = end
        out += [dict(w) for w in words]
        if out[-1]["w"][-1] not in ".!?":
            out[-1]["w"] += "."  # captions break at sentence ends, and do not show the mark
    return out


def use_hindi_font(theme):
    """The styles name fonts without Hindi letters, so put a bold one that has them first."""
    v = theme["vars"]
    for key in ("--font-display", "--font-cap", "--font-body"):
        v[key] = "'Baloo 2'," + v.get(key, "sans-serif" if key != "--font-cap" else v["--font-display"].removeprefix("'Baloo 2',"))
    url = theme.get("fontsUrl") or "https://fonts.googleapis.com/css2?display=swap"
    theme["fontsUrl"] = url.replace("css2?", "css2?family=Baloo+2:wght@800&", 1)


def core(script, *args):
    print(f"\n== {script}", flush=True)
    if subprocess.run([sys.executable, str(CORE / script), *map(str, args)]).returncode:
        sys.exit(f"{script} failed, see the message above")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def make_pictures(r, pics):
    """One picture per scene. Only scenes whose text or hero changed are made again."""
    import images

    prompts = [image_prompt(r.get("look", ""), s) for s in r["scenes"]]
    files = [pics / f"{n:02d}.png" for n in range(1, len(prompts) + 1)]
    made, hero = read_json(pics / "made.json"), r.get("hero", "")
    todo = [n for n, p in enumerate(prompts) if not files[n].is_file() or made.get(files[n].name) != [p, hero]]
    ref, same = ROOT / hero if hero else None, bool(r.get("same_character")) and not hero
    if same and 0 in todo:
        todo = list(range(len(prompts)))  # everyone copies scene 1, so a new scene 1 changes all
    elif same:
        ref, same = files[0], False
    if todo:
        with tempfile.TemporaryDirectory() as td:
            listing = Path(td) / "prompts.txt"
            listing.write_text("\n".join(prompts[n] for n in todo), encoding="utf-8")
            images.make(listing, Path(td) / "new", same, 1, ref=ref)
            pics.mkdir(exist_ok=True)
            for i, n in enumerate(todo, 1):
                shutil.move(Path(td) / "new" / f"{i:02d}.png", files[n])
                made[files[n].name] = [prompts[n], hero]
        (pics / "made.json").write_text(json.dumps(made, ensure_ascii=False, indent=1), encoding="utf-8")
    return files


def make_clips(r, pictures, lengths, clips):
    """{scene number: clip} for scenes with "move". Only scenes whose picture or motion changed are made again."""
    import animate

    made, jobs, found = read_json(clips / "made.json"), [], {}
    for n, s in enumerate(r["scenes"]):
        if not s.get("move") or lengths[n] > animate.MAX_SECONDS:
            continue
        found[n] = clips / f"{n + 1:02d}.mp4"
        motion, stamp = one_line(f"{r.get('look', '')}. {s['move']}".lstrip(". ")), pictures[n].stat().st_mtime
        old = made.get(found[n].name)
        if not (found[n].is_file() and old and old[:2] == [motion, stamp] and old[2] >= lengths[n]):
            jobs.append((n, [motion, stamp, lengths[n]]))
    if jobs:
        with tempfile.TemporaryDirectory() as td:
            animate.make([{"image": str(pictures[n]), "motion": key[0], "seconds": key[2]} for n, key in jobs], Path(td) / "new")
            clips.mkdir(exist_ok=True)
            for i, (n, key) in enumerate(jobs, 1):
                shutil.move(Path(td) / "new" / f"{i:02d}.mp4", found[n])
                made[found[n].name] = key
        (clips / "made.json").write_text(json.dumps(made, ensure_ascii=False, indent=1), encoding="utf-8")
    return found


def draft(path):
    import voice

    path = Path(path).resolve()
    r, here = load(path), path.parent
    work, pics, wav = here / "work", here / "images", here / "voice.wav"
    scenes = r["scenes"]

    script = here / "script.txt"
    lines = "\n".join(spoken(r, s) for s in scenes)
    script.write_text(lines, encoding="utf-8")
    if not (same_as_before(here / "voice.key", f"{r['lang']} {r.get('clone', '')}\n{lines}") and wav.is_file()):
        wav.unlink(missing_ok=True)
        voice.make(script, wav, r["lang"], ROOT / r["clone"] if r.get("clone") else None)
    want = make_pictures(r, pics)

    sentences = json.loads(wav.with_suffix(".json").read_text(encoding="utf-8"))
    lengths = scene_lengths(sentences, len(scenes))
    work.mkdir(exist_ok=True)

    clips = make_clips(r, want, lengths, here / "clips")
    shots = [{"src": str(clips[n]), "in": 0, "out": d, "audio": "mute"} if n in clips else {"src": str(p), "dur": d}
             for n, (p, d) in enumerate(zip(want, lengths))]

    spec = work / "spec.json"
    spec.write_text(json.dumps({
        "format": "9:16", "fps": 30, "language": r["lang"],
        "clips": shots,
        "music": {"src": str(wav), "volume": 1.0, "duck": False, "fadeOut": 0.2}}, indent=1), encoding="utf-8")
    core("timeline.py", "build", spec, "--work", work, "--no-transcribe")
    words = {"language": r["lang"], "words": word_times(sentences), "duration": round(sum(lengths), 3)}
    for name in ("words.json", "transcript.json"):
        (work / name).write_text(json.dumps({**words, "segments": []}, ensure_ascii=False, indent=1), encoding="utf-8")

    plan = work / "plan.json"
    core("make_plan.py", "--work", work, "--style", PACK / r["style"], "--genre", GENRE, "--format", "9:16", "--title", r["title"])
    p = json.loads(plan.read_text(encoding="utf-8"))
    p.setdefault("finish", {})["grade"] = "none"  # the styles' colour filters are for camera footage and make AI pictures too dark
    if r["lang"] == "hi":
        use_hindi_font(p["theme"])
    if r.get("music"):
        p["music"] = {"src": str(ROOT / r["music"]), "under": 20, "duck": "speech-aware"}
    plan.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    core("editor.py", "review", plan, "--genre", GENRE, "--fix")
    stills(plan, here)
    print(f"\nDRAFT READY: improve {plan}, then run: reel.py render {path}")


def stills(plan, here):
    total = json.loads(plan.read_text(encoding="utf-8"))["output"]["duration"]
    core("render.py", plan, "--frames", ",".join(f"{total * (i + 0.5) / 8:.1f}" for i in range(8)))
    for sheet in plan.parent.rglob("contact_sheet.png"):
        shutil.copy2(sheet, here / "contact_sheet.png")


def render(path):
    path = Path(path).resolve()
    r, here = load(path), path.parent
    work, plan = here / "work", here / "work" / "plan.json"
    if not plan.is_file():
        sys.exit("no work/plan.json yet: run `reel.py draft` first")
    stills(plan, here)
    core("render.py", plan, "--workers", 2)
    core("finish.py", plan, "--platform", "reels")
    core("qc.py", work / "final.mp4", "--plan", plan, "--platform", "reels", "--lang", r["lang"], "--out-dir", work)

    shutil.copy2(work / "final.mp4", here / "final.mp4")
    ready = ROOT / "UPLOAD"
    ready.mkdir(exist_ok=True)
    shutil.copy2(here / "final.mp4", ready / f"{here.name}.mp4")
    (ready / f"{here.name}.txt").write_text(post_text(r), encoding="utf-8-sig")
    print(f"\nDONE: {ready / here.name}.mp4 and {here.name}.txt")


def post_text(r):
    tags = " ".join(r["hashtags"])
    sound = f"\nSOUND: search this in the app and add it at low volume: {r['sound']}\n" if r.get("sound") else ""
    return f"""=== INSTAGRAM: copy this ===

{r['caption']}

{tags}

=== YOUTUBE SHORTS: title ===

{r['youtube_title']}

=== YOUTUBE SHORTS: description ===

{r['caption']}

{tags} #Shorts

=== BEFORE YOU PRESS POST ===
{sound}
Turn ON the AI label. Instagram: "AI info". YouTube: "AI use".
"""


def test_only_changes_are_made():
    import animate, images

    calls, real = [], (images.make, animate.make)

    def fake_pictures(listing, out, same, seed, square=False, ref=None):
        prompts = images.read_prompts(listing)
        calls.append((len(prompts), same, Path(ref).name if ref else None))
        Path(out).mkdir(parents=True)
        for i, (text, _) in enumerate(prompts, 1):
            (Path(out) / f"{i:02d}.png").write_text(text, encoding="utf-8")

    def fake_clips(jobs, out, base="."):
        calls.append([Path(j["image"]).name for j in jobs])
        Path(out).mkdir(parents=True)
        for i, j in enumerate(jobs, 1):
            (Path(out) / f"{i:02d}.mp4").write_text(j["motion"], encoding="utf-8")

    images.make, animate.make = fake_pictures, fake_clips
    try:
        with tempfile.TemporaryDirectory() as td:
            pics, clips = Path(td) / "images", Path(td) / "clips"
            r = {"same_character": True, "scenes": [{"show": x, "move": "m" + x} for x in "abc"]}

            def run(lengths):
                calls.clear()
                return make_clips(r, make_pictures(r, pics), lengths, clips)

            run([2, 2, 9])
            assert calls == [(3, True, None), ["01.png", "02.png"]]      # scene 3 is too long to move
            run([2, 1.5, 9])
            assert calls == []                                             # shorter scenes reuse their clip
            r["scenes"][1]["show"] = "B"
            run([2, 2, 9])
            assert calls == [(1, False, "01.png"), ["02.png"]] and "B." in (pics / "02.png").read_text(encoding="utf-8")
            r["scenes"][0]["move"] = "jump"
            assert set(run([2, 2, 9])) == {0, 1} and calls == [["01.png"]]
            r["scenes"][0]["show"] = "A"
            run([2, 2, 9])
            assert calls == [(3, True, None), ["01.png", "02.png"]]        # a new scene 1 changes everyone
    finally:
        images.make, animate.make = real


def self_test():
    s = [{"line": 0, "text": "एक दो", "start": 0.0, "end": 1.0}, {"line": 0, "text": "तीन", "start": 1.25, "end": 2.0},
         {"line": 1, "text": "four", "start": 2.25, "end": 3.0}]
    assert scene_lengths(s, 2) == [2.25, 1.15]
    w = word_times(s)
    assert [x["w"] for x in w] == ["एक", "दो.", "तीन.", "four."] and w[1]["end"] == 1.0 and w[2]["start"] == 1.25
    assert one_line(" a\n b ") == "a b"
    cast = {"lang": "en", "voices": {"hero": "am_fenrir", "friend": "af_heart"}}
    assert spoken(cast, {"say": "Hi."}) == "[am_fenrir] Hi." and spoken(cast, {"say": "Hi.", "who": "friend"}) == "[af_heart] Hi."
    assert spoken({"lang": "hi"}, {"say": "एक।"}) == "एक।"
    exact = word_times([{"line": 0, "text": "Go now", "start": 0, "end": 1, "words": [{"w": "Go", "start": .1, "end": .3}, {"w": "now", "start": .4, "end": .9}]}])
    assert exact[1] == {"w": "now.", "start": .4, "end": .9}
    assert image_prompt("L", {"show": "x"}) == "L. x. Vertical composition, no text."
    assert image_prompt("", {"show": "x", "hero": False}) == "[no hero] x. Vertical composition, no text."
    post = post_text({"caption": "C", "hashtags": ["#a"], "youtube_title": "T"})
    assert "#a #Shorts" in post and "SOUND" not in post and "AI label" in post
    t = {"vars": {"--font-display": "'Bangers',cursive"}, "fontsUrl": "https://fonts.googleapis.com/css2?family=Bangers&display=swap"}
    use_hindi_font(t)
    assert t["vars"]["--font-cap"] == t["vars"]["--font-display"] == "'Baloo 2','Bangers',cursive"
    assert t["fontsUrl"] == "https://fonts.googleapis.com/css2?family=Baloo+2:wght@800&family=Bangers&display=swap"
    assert os.name != "nt" or stay_awake()
    test_only_changes_are_made()
    print("self-test ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif len(sys.argv) == 3 and sys.argv[1] in ("draft", "render"):
        stay_awake()
        {"draft": draft, "render": render}[sys.argv[1]](sys.argv[2])
    else:
        sys.exit(__doc__)
