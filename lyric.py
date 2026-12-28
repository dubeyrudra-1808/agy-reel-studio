"""A song or a told story -> a smooth reel (1080x1920), in 3D or from pictures that zoom and pan.

The video is made on this PC. Only a voice and AI pictures come from the free Colab GPU.

usage: .venv\\Scripts\\python.exe lyric.py find   "song name and singer"     words and line times of a famous song
       .venv\\Scripts\\python.exe lyric.py draft  reels\\my-song\\lyric.json    word times and contact_sheet.png
       .venv\\Scripts\\python.exe lyric.py render reels\\my-song\\lyric.json    final video, put in UPLOAD/
       .venv\\Scripts\\python.exe lyric.py --self-test

lyric.json:
{"song": "music/song.mp3",          only music the user owns or has a licence for
 "app_song": "Name - Singer",       instead of "song", for a famous song: the video is silent, and the user
                                    adds the song in the Instagram app. Needs "clip" and a "start" in every line
 "clip": [42, 66],                  the part of the song to use, in seconds; whole seconds for an app_song
 "lang": "hi",
 "style": "clay",                    voxel (default), clay, toy, toon, paper or neon: see docs/lyric-styles.jpg
 "lines": [{"text": "मेरे दिल का / सोना भी खरा",   the exact words, 3 to 8 of them; "/" starts the second row
            "shot": "hug",          3D only: walk, swing, hug, away, girl, boy, talk, meet or sit; without it the last one goes on
            "light": "night",       3D only, optional: gold, dusk or night
            "who": "boy",           whose lips move: girl (default) or boy
            "glow": {"दिल": "#ff4d2e"},          words in colour; hearts rise when they are sung
            "start": 45.2, "end": 48.0}],        optional: seconds in the whole song; without "end" it fills up to the next line
 "cast": {"girl": {"top": "#dc8d12", "scarf": "#b01d15"}, "boy": {"vest": "#1c7a80"}},     optional colours
 "caption": "...", "hashtags": ["#one"], "youtube_title": "...", "sound": ""}

A told story: leave out "song" and "app_song", and give the voices. Lines are then full sentences without times.
 "voices": {"narrator": "am_fenrir", "girl": "af_heart", "boy": "am_puck"},     the first one speaks when a line has no "who";
                                    names are in VOICES.md. Other languages than English use one voice for all
 "clone": "channel/voice.wav",      optional: 10 s of the user's own voice
 "music": "music/calm.mp3",         optional, quiet under the voice; the user's own or licensed

Pictures instead of 3D: "style": "pictures", and in each line where the picture changes:
 "show": "what the picture shows, in English"      made on Colab, with "look", "hero" and "same_character" as in reel.py
 "picture": "footage/photo.jpg"                    or the user's own picture

When no line has a "start", the words are timed by listening to the song. Shots change with a whip pan
between two lines. The world, the people and the camera are in lyric.html.
"""
import base64, json, re, shutil, subprocess, sys, time, urllib.parse, urllib.request
from collections import Counter
from pathlib import Path

from reel import CORE, ROOT, make_pictures, post_text, same_as_before, spoken, stay_awake

FPS = 30
PAGE = ROOT / "lyric.html"
STYLES, SHOTS, LIGHTS = (tuple(re.findall(rf"^  (\w+): {{ {key}:", PAGE.read_text(encoding="utf-8"), re.M)) for key in ("round", "light", "top"))


def load(path):
    r = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    bad, lines = [], r.get("lines") or []
    clip, app, voices, flat = r.get("clip"), r.get("app_song"), r.get("voices"), r.get("style") == "pictures"
    if voices:
        if app or r.get("song") or clip:
            bad.append("a story has 'voices' and no 'song', 'app_song' or 'clip'. Quiet music goes in 'music'")
        for key in ("clone", "music"):
            if r.get(key) and not (ROOT / r[key]).is_file():
                bad.append(f"{key} file not found: {r[key]}")
    elif app:
        if r.get("song"):
            bad.append("give 'song' or 'app_song', not both")
        if not clip or any(x != int(x) for x in clip):
            bad.append("an app_song needs 'clip' in whole seconds, because the app cannot be set finer")
    elif not r.get("song") or not (ROOT / r["song"]).is_file():
        bad.append(f"song file not found: {r.get('song')}")
    if len(lines) < 2:
        bad.append("needs at least 2 lines")
    for key in ("caption", "hashtags", "youtube_title"):
        if not r.get(key):
            bad.append(f"needs '{key}'")
    if r.get("style", STYLES[0]) not in (*STYLES, "pictures"):
        bad.append(f"style '{r['style']}' is not one of {', '.join(STYLES)} or pictures")
    if flat and lines and not (lines[0].get("show") or lines[0].get("picture")):
        bad.append("line 1 needs 'show' or 'picture'")
    if r.get("hero") and not (ROOT / r["hero"]).is_file():
        bad.append(f"hero file not found: {r['hero']}")
    if clip and not (len(clip) == 2 and 0 <= clip[0] < clip[1]):
        bad.append("'clip' must be [start, end] in seconds")
    timed = ["start" in x for x in lines]
    if voices and any(timed):
        bad.append("a story is timed by its voice: leave out 'start' and 'end'")
    elif (app or any(timed)) and not all(timed):
        bad.append("give a 'start' to every line" + ("" if app else ", or to none"))
    elif any(timed):
        fill_ends(lines, clip)
    for i, x in enumerate(lines, 1):
        words = plain(x).split()
        if not words:
            bad.append(f"line {i} has no 'text'")
        if x.get("shot", SHOTS[0]) not in SHOTS:
            bad.append(f"line {i}: shot '{x['shot']}' is not one of {', '.join(SHOTS)}")
        if x.get("light", LIGHTS[0]) not in LIGHTS:
            bad.append(f"line {i}: light '{x['light']}' is not one of {', '.join(LIGHTS)}")
        if x.get("picture") and not (ROOT / x["picture"]).is_file():
            bad.append(f"line {i}: picture not found: {x['picture']}")
        if x.get("who") and x["who"] not in (voices or ("girl", "boy")):
            bad.append(f"line {i}: '{x['who']}' is not in {'voices' if voices else 'girl, boy'}")
        for w in x.get("glow", {}):
            if w not in words:
                bad.append(f"line {i}: glow word '{w}' is not in its text")
        if "end" in x and not (x["start"] < x["end"] and (i == 1 or x["start"] >= lines[i - 2].get("end", 0))):
            bad.append(f"line {i}: times must go forward and not overlap")
        if "end" in x and clip and not (clip[0] <= x["start"] and x["end"] <= clip[1]):
            bad.append(f"line {i}: is outside the clip {clip[0]} to {clip[1]}. Times are seconds in the whole song")
    if bad:
        sys.exit("lyric.json problems:\n- " + "\n- ".join(bad))
    return r


def fill_ends(lines, clip):
    """A line without an end is sung until just before the next one, but not slower than 0.9 seconds a word."""
    for x, after in zip(lines, lines[1:] + [None]):
        stop = after["start"] - 0.5 if after else clip[1] - 0.5 if clip else x["start"] + 60
        x.setdefault("end", round(min(stop, x["start"] + 0.9 * len(plain(x).split())), 3))


def plain(line):
    """The words that are sung, without the "/" that splits the rows."""
    return " ".join(str(line.get("text", "")).replace("/", " ").split())


def spread(text, start, end):
    """Words shared over their line by length."""
    words = text.split()
    step, out = (end - start) / sum(len(w) + 1 for w in words), []
    for w in words:
        out.append({"w": w, "start": round(start, 3), "end": round(start + step * (len(w) + 1), 3)})
        start = out[-1]["end"]
    return out


def short_groups(words, most=5):
    """A spoken sentence in caption-sized pieces, cut after a comma or full stop when there is one."""
    out = [[]]
    for w in words:
        if len(out[-1]) >= most or out[-1] and re.search(r"[.,!?;:।]$", out[-1][-1]["w"]) and len(out[-1]) > 1:
            out.append([])
        out[-1].append(w)
    if len(out) > 1 and len(out[-1]) == 1:
        out[-1].insert(0, out[-2].pop())
    return out


def make_spec(r, words, duration):
    """What lyric.html needs. words: one list of timed words for each line."""
    lines, shots, now, voices = [], [], None, r.get("voices")
    for n, (x, ws) in enumerate(zip(r["lines"], words)):
        top = len(x["text"].partition("/")[0].split())
        if top < len(ws):
            ws[top]["row"] = 1
        who = x.get("who") or (next(iter(voices)) if voices else None)
        lines += [{"words": g, "who": who, "glow": x.get("glow")} for g in (short_groups(ws) if voices else [ws])]
        if r.get("style") == "pictures":
            new = {"line": n} if x.get("show") or x.get("picture") else now
        else:
            new = {"shot": x.get("shot", (now or {}).get("shot", SHOTS[0])), "light": x.get("light", None if x.get("shot") else (now or {}).get("light"))}
        if new != now:
            now, cut = new, (words[n - 1][-1]["end"] + ws[0]["start"]) / 2 if n else 0
            if shots:
                shots[-1]["end"] = cut
            shots.append({**now, "start": cut, "end": duration})
    gap = 0.2 if voices else 0.3  # gone before the next line comes in
    for x, after in zip(lines, lines[1:] + [None]):
        ws = x["words"]
        end = min(ws[-1]["end"] + 0.35, after["words"][0]["start"] - gap if after else duration)
        x.update(start=ws[0]["start"], end=max(end, ws[-1]["start"] + (0.05 if voices else 0.2)), fade=0.1 if voices else 0.28)
    flat = r.get("style") == "pictures"
    return {"fps": FPS, "duration": duration, "lines": lines, "pictures" if flat else "shots": shots, "hearts": not voices,
            "style": STYLES[0] if flat else r.get("style", STYLES[0]), "cast": r.get("cast")}


def tell(r, work):
    """The told story: work/song.wav with the voice (and quiet music), and the timed words of every line."""
    import voice

    script, wav, song = work / "script.txt", work / "voice.wav", work / "song.wav"
    r.setdefault("lang", "en")
    text = "\n".join(spoken(r, {"say": plain(x), "who": x.get("who")}) for x in r["lines"])
    script.write_text(text, encoding="utf-8")
    if not (same_as_before(work / "voice.key", f"{r['lang']} {r.get('clone', '')}\n{text}") and wav.is_file()):
        wav.unlink(missing_ok=True)
        voice.make(script, wav, r["lang"], ROOT / r["clone"] if r.get("clone") else None)
    parts = json.loads(wav.with_suffix(".json").read_text(encoding="utf-8"))
    words = [[w for s in parts if s["line"] == n for w in s.get("words") or spread(s["text"], s["start"], s["end"])] for n in range(len(r["lines"]))]
    music = ["-stream_loop", "-1", "-i", str(ROOT / r["music"])] if r.get("music") else []
    mix = "[0:a]loudnorm=I=-15:TP=-2,apad=pad_dur=0.9[v]" + (";[1:a]loudnorm=I=-34[m];[v][m]amix=duration=first:normalize=0[a]" if music else ";[v]anull[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), *music, "-filter_complex", mix, "-map", "[a]", "-ar", "48000", str(song)], check=True)
    return words


def add_pictures(r, spec, here):
    """Put the pictures into the spec: the user's own, or made on Colab from 'show'."""
    import io
    from PIL import Image, ImageOps

    asked = [x for x in r["lines"] if x.get("show") and not x.get("picture")]
    made = iter(make_pictures({**r, "scenes": asked}, here / "images")) if asked else iter(())
    files = [ROOT / x["picture"] if x.get("picture") else next(made) for x in r["lines"] if x.get("show") or x.get("picture")]
    for p, f in zip(spec["pictures"], files):
        data, img = io.BytesIO(), ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        img.thumbnail((2160, 2880))
        img.save(data, "JPEG", quality=93)
        p["src"] = "data:image/jpeg;base64," + base64.b64encode(data.getvalue()).decode()


def prepare(path):
    """Cut the song, time the words, and write work/spec.json."""
    r, work = load(path), path.parent / "work"
    work.mkdir(exist_ok=True)
    song, clip = work / "song.wav", r.get("clip")
    words = tell(r, work) if r.get("voices") else None
    if r.get("app_song"):
        source = ["-f", "lavfi", "-t", str(clip[1] - clip[0]), "-i", "anullsrc=r=48000:cl=stereo"]
    elif not words:
        source = [*(["-ss", str(clip[0]), "-t", str(clip[1] - clip[0])] if clip else []), "-i", str(ROOT / r["song"])]
    if not words:
        subprocess.run(["ffmpeg", "-y", "-v", "error", *source, "-vn", "-ar", "48000", str(song)], check=True)
    duration = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(song)],
                                    check=True, capture_output=True, text=True).stdout)
    if duration > 90:
        sys.exit(f"it is {duration:.0f} s long, and 90 is the most. " + ("Shorten the story" if words else 'Add "clip": [start, end] with the best 20 to 60 seconds'))
    if words:
        pass
    elif "start" in r["lines"][0]:
        zero = clip[0] if clip else 0
        words = [spread(plain(x), x["start"] - zero, x["end"] - zero) for x in r["lines"]]
    else:
        text = work / "lines.txt"
        text.write_text("\n".join(plain(x) for x in r["lines"]), encoding="utf-8")
        if subprocess.run([sys.executable, str(CORE / "transcribe.py"), "--work", str(work), "--audio", str(song), "--text", str(text),
                           "--language", r.get("lang", "hi"), "--no-vad"]).returncode:
            sys.exit("the words could not be timed: give 'start' and 'end' to every line")
        heard = json.loads((work / "words.json").read_text(encoding="utf-8"))["words"]
        words = [[{k: w[k] for k in ("w", "start", "end")} for w in heard if w["line"] == n] for n in range(len(r["lines"]))]
    if words[-1][-1]["end"] > duration + 0.05:
        sys.exit(f"the last line ends after the song, which is {duration:.1f} s long")
    spec = make_spec(r, words, duration)
    (work / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    if "pictures" in spec:
        add_pictures(r, spec, path.parent)
    return r, spec, song


def pictures(spec, times, quality=1):
    """JPEG bytes for each time in seconds."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        # The default headless browser draws 3D on the CPU, about 60 times slower.
        browser = p.chromium.launch(channel="chromium", args=["--use-angle=d3d11" if sys.platform == "win32" else "--enable-gpu", "--ignore-gpu-blocklist"])
        page, errors = browser.new_page(), []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.goto(PAGE.as_uri())
        try:
            page.wait_for_function("window.ready === true", timeout=60000)
            gpu = page.evaluate("s => start(s)", spec)
        except Exception as e:
            sys.exit(f"the 3D page did not start: {errors[:3] or e}. It needs the internet for Three.js and the font.")
        if "SwiftShader" in gpu:
            print("  warning: no graphics chip found, so this will be very slow", flush=True)
        for t in times:
            yield base64.b64decode(page.evaluate("([t, q]) => frame(t, q)", [t, quality]).split(",", 1)[1])
            if errors:
                sys.exit(f"the 3D page failed at {t:.2f} s: {errors[:3]}")
        browser.close()


def draft(path):
    _, spec, _ = prepare(path)
    times = [spec["duration"] * (i + 0.5) / 12 for i in range(12)]
    sheet = path.parent / "contact_sheet.png"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-i", "-", "-vf", "scale=360:-2,tile=6x2", "-frames:v", "1", str(sheet)], stdin=subprocess.PIPE)
    for jpg in pictures(spec, times):
        p.stdin.write(jpg)
    p.stdin.close()
    if p.wait():
        sys.exit("contact sheet failed, see the message above")
    print(f"\nDRAFT READY: look at {sheet}, then run: lyric.py render {path}")


def render(path):
    r, spec, song = prepare(path)
    here, count, began = path.parent, round(spec["duration"] * FPS), time.monotonic()
    out = here / "final.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-i", str(song),
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "17", *([] if r.get("app_song") or r.get("voices") else ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11"]), "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                          "-t", f"{count / FPS:.3f}", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for n, jpg in enumerate(pictures(spec, [i / FPS for i in range(count)]), 1):
        p.stdin.write(jpg)
        if n % 60 == 0 or n == count:
            spent = time.monotonic() - began
            print(f"  picture {n}/{count}, about {spent / n * (count - n) / 60:.1f} min left", flush=True)
    p.stdin.close()
    if p.wait():
        sys.exit("the video could not be written, see the message above")
    ready = ROOT / "UPLOAD"
    ready.mkdir(exist_ok=True)
    shutil.copy2(out, ready / f"{here.name}.mp4")
    (ready / f"{here.name}.txt").write_text(song_note(r, spec) + post_text(r), encoding="utf-8-sig")
    print(f"\nDONE: {ready / here.name}.mp4 and {here.name}.txt")


def song_note(r, spec):
    """How to add the song in the app, for the text file."""
    if not r.get("app_song"):
        return ""
    at, first = int(r["clip"][0]), spec["lines"][0]
    return f"""=== FIRST: ADD THE SONG (the video is silent) ===

1. Instagram app: +, Reel, choose this video, then the music button.
2. Search: {r["app_song"]}
3. Slide the song so that it starts at {at // 60}:{at % 60:02d}.
4. Play it. The word "{first["words"][0]["w"]}" must appear {first["start"]:.1f} seconds after the start, exactly when it is sung.
   If all words come early or late, slide the song a little.

"""


def stamps(text):
    """'[01:02.50] words' lines -> [(62.5, 'words')]"""
    found = re.findall(r"^\[(\d+):(\d+(?:\.\d+)?)\][ \t]*(.*)$", text or "", re.M)
    return [(round(int(m) * 60 + float(s), 2), words.strip()) for m, s, words in found]


def best_versions(found):
    """Versions with line times, the most common song length first: that is nearly always the one in the app."""
    found = [x for x in found if len([w for _, w in stamps(x.get("syncedLyrics")) if w]) >= 4]
    if not found:
        return []
    near = Counter(round(x["duration"] / 4) for x in found)
    return sorted(found, key=lambda x: -near[round(x["duration"] / 4)])


def find(song):
    """Write the words of a famous song with their times to reels/lyrics.txt. From lrclib.net, free and without a key."""
    ask = urllib.request.Request("https://lrclib.net/api/search?" + urllib.parse.urlencode({"q": song}), headers={"User-Agent": "lyric-reel-script"})
    try:
        with urllib.request.urlopen(ask, timeout=30) as answer:
            found = best_versions(json.load(answer))
    except (OSError, ValueError) as e:
        sys.exit(f"lrclib.net did not answer: {e}. Try again, or ask the user for the words with times.")
    if not found:
        sys.exit("no words with line times for this song. Try 'name singer' in English letters, or ask the user for them.")
    out = ROOT / "reels" / "lyrics.txt"
    out.parent.mkdir(exist_ok=True)
    parts = []
    for n, x in enumerate(found[:3], 1):
        parts.append(f"=== VERSION {n}: {x['trackName']} - {x['artistName']} | {x['albumName']} | {x['duration']:.0f} seconds ===\n"
                     + "\n".join(f"{at:7.2f}  {words or '(music)'}" for at, words in stamps(x["syncedLyrics"])))
    out.write_text("\n\n".join(parts), encoding="utf-8")
    print(f"{len(parts)} versions, the most likely one first. Read {out}. Times are seconds in the whole song.")


def self_test():
    w = spread("एक दो तीन", 1.0, 2.0)
    assert [x["w"] for x in w] == ["एक", "दो", "तीन"] and w[0]["start"] == 1.0 and abs(w[-1]["end"] - 2.0) < 0.01
    r = {"lines": [{"text": "a b", "shot": "walk"}, {"text": "c / d"}, {"text": "e f", "shot": "hug", "glow": {"e": "#f00"}}]}
    s = make_spec(r, [spread("a b", 0.5, 2), spread("c d", 2.1, 4), spread("e f", 5, 7)], 8.0)
    assert [(x["shot"], x["start"], x["end"]) for x in s["shots"]] == [("walk", 0, 4.5), ("hug", 4.5, 8.0)]
    assert all(a["end"] < b["start"] for a, b in zip(s["lines"], s["lines"][1:])) and s["lines"][2]["glow"] == {"e": "#f00"}
    tale = {"voices": {"narrator": "x", "boy": "y"}, "style": "pictures", "lines": [{"text": "a b c, d e f g.", "show": "s"}, {"text": "h i", "who": "boy"}, {"text": "j k", "picture": "p"}]}
    s2 = make_spec(tale, [spread("a b c, d e f g.", 0, 4), spread("h i", 4.2, 5), spread("j k", 5.2, 6)], 7.0)
    assert [" ".join(w["w"] for w in x["words"]) for x in s2["lines"]] == ["a b c,", "d e f g.", "h i", "j k"] and [x["who"] for x in s2["lines"]] == ["narrator", "narrator", "boy", "narrator"]
    assert [(p["line"], p["start"], p["end"]) for p in s2["pictures"]] == [(0, 0, 5.1), (2, 5.1, 7.0)] and not s2["hearts"]
    assert [len(g) for g in short_groups([{"w": c} for c in "abcdef"])] == [4, 2]
    assert {"girl", "boy", "talk", "meet", "sit"} <= set(SHOTS) and set(LIGHTS) == {"gold", "dusk", "night"}
    song = [{"text": "a b", "start": 40.0}, {"text": "c / d", "start": 43.0}, {"text": "e", "start": 50}]
    fill_ends(song, [40, 60])
    assert [x["end"] for x in song] == [41.8, 44.8, 50.9]
    assert stamps("[00:01.50] a b\n[01:02.25]\nx") == [(1.5, "a b"), (62.25, "")]
    words = "".join(f"[00:0{i}.00] w\n" for i in range(5))
    assert [x["id"] for x in best_versions([{"id": i, "duration": d, "syncedLyrics": words} for i, d in enumerate((180, 268, 267))] + [{"id": 9, "duration": 267, "syncedLyrics": None}])][:2] == [1, 2]
    note = song_note({"app_song": "Song - Singer", "clip": [62, 80]}, s)
    assert "starts at 1:02." in note and "0.5 seconds" in note and song_note({}, s) == ""
    assert plain({"text": " a  b /c "}) == "a b c" and "row" not in s["lines"][0]["words"][1] and s["lines"][1]["words"][1]["row"] == 1
    assert {"walk", "swing", "hug", "away"} <= set(SHOTS) and {"voxel", "clay", "toy", "toon", "paper", "neon"} <= set(STYLES) and s["style"] == "voxel"
    print("self-test ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif len(sys.argv) >= 3 and sys.argv[1] == "find":
        find(" ".join(sys.argv[2:]))
    elif len(sys.argv) == 3 and sys.argv[1] in ("draft", "render"):
        stay_awake()
        {"draft": draft, "render": render}[sys.argv[1]](Path(sys.argv[2]).resolve())
    else:
        sys.exit(__doc__)
