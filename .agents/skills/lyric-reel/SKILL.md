---
name: lyric-reel
description: Makes the smooth reels of lyric.py - a famous song with its words on screen, or a story told by voices - either in a living 3D world with a couple (looks voxel, clay, toy, toon, paper, neon) or from pictures that slowly zoom and pan. Use for "lyrical reel", "song reel", "gaane ki reel", "music video", "3D story", "3D narration", "photo reel", "picture story". For AI clips where people really move, use make-reel instead.
---

# Song and story reels

| | Song: words on screen as they are sung | Story: voices tell it |
| --- | --- | --- |
| **3D couple** | this PC only, about 6 minutes | voice from Colab, about 8 minutes, then 6 on this PC |
| **Pictures that zoom and pan** | pictures from Colab, about 10 minutes, then 3 | voice and pictures from Colab, about 15 minutes, then 3 |

With the user's own photos no pictures are made on Colab.

## 1. Plan with the user

`AGENTS.md` says how: talk until everything below is decided, show the whole plan, and build only after the user says yes. Ask at most three things in one message, always with your own suggestion, so "you choose" or a number is enough of an answer.

**Song**

1. Song and singer. Then get its words and times, before you ask anything else about the song:

   ```powershell
   .venv\Scripts\python.exe lyric.py find "<song and singer>"
   ```

   Read `reels/lyrics.txt`. Use version 1, unless its words are in the wrong script or language and another version of about the same length is right. Hindi words belong in Devanagari: if every version is in English letters, write the same words in Devanagari and change nothing else. Never type words from memory, and never download the song.
2. Which part: offer two or three, each 20 to 30 seconds, with its time and its first words. Suggest the chorus everybody knows.
3. The scenes, the clothes colours and the words to colour.

**Story**

1. What it is about. If the user has no idea, offer three in one line each: a hook, a turn and an ending.
2. Who speaks. Offer voices by their number in `VOICES.md`. Only English has several voices. Hindi and other languages have one, or the user's own from `channel/voice.wav`.
3. The script: 6 to 10 lines of 5 to 12 words, numbered, each with who says it and what is seen. Line 1 must make people stop. Something changes near the middle. The last line leads back to the first.

**Pictures:** ask if the user has photos (a folder is fine) or if you should make them. For made ones agree on one art style, and on the main character.

**The plan** is one short message: kind, look, length, every line with its scene, colours or voices, the post caption, and how long the build takes. End with one question: shall I build it? If something changes, show only the changed part and ask again.

For a 3D song, write the file of step 2 and run the `draft` of step 3 before you show the plan. It takes half a minute and nothing is lost, and the user can look at `contact_sheet.png` before saying yes. Every other kind uses Colab in the draft, so ask before it.

## 2. Write `reels/<date-name>/lyric.json`

Every field is explained at the top of `lyric.py`. Use your file tool, and write nothing else in the file.

A song in 3D:

```json
{
 "app_song": "Song name - Singer",
 "clip": [42, 53],
 "lang": "hi",
 "style": "clay",
 "lines": [
  {"text": "सरसों के खेत में / तेरा साया मिला", "shot": "walk", "who": "girl", "glow": {"सरसों": "#ffc21a"}, "start": 42.7},
  {"text": "चाँद उतरा है छत पे / तेरी बाहों में", "shot": "hug", "who": "boy", "glow": {"चाँद": "#ffd76a", "बाहों": "#ff4d2e"}, "start": 48.1, "end": 52.2}
 ],
 "cast": {"girl": {"top": "#dc8d12", "scarf": "#b01d15"}, "boy": {"vest": "#1c7a80"}},
 "caption": "...", "hashtags": ["#one", "#two", "#three"], "youtube_title": "...", "sound": ""
}
```

- **`app_song`** is for a famous song: the video is silent, and the user adds the song in the Instagram app. For a file of the user's own in `music/`, use `"song": "music/name.mp3"` instead.
- **`clip`:** whole seconds, from 1 to 2 seconds before the first line to 1 second after the last one.
- **Times:** seconds in the whole song, copied from `lyrics.txt`. Do not subtract anything. Without `end` a line stays until just before the next one. Give an `end` when music without singing follows. Only with a `song` file you may leave out every `start`, and the program listens to the song.
- **Lines:** 3 to 8 words. Split a longer line of the song into two, and join very short ones. Put `/` where the singer breathes.
- **Glow:** 1 or 2 strong words in each line. In a song, hearts rise at the first 8 of them.

A story in 3D has no `app_song`, `song`, `clip`, `start` or `end`. The voices set the times:

```json
{
 "voices": {"narrator": "bm_george", "girl": "af_heart", "boy": "am_puck"},
 "lang": "en",
 "style": "clay",
 "lines": [
  {"text": "She came back after seven years.", "shot": "meet"},
  {"text": "You kept the swing.", "who": "girl", "shot": "girl"},
  {"text": "I kept everything.", "who": "boy", "shot": "boy", "light": "dusk"}
 ],
 "caption": "...", "hashtags": ["#one", "#two", "#three"], "youtube_title": "...", "sound": ""
}
```

**Pictures instead of 3D**, for a song or a story: `"style": "pictures"`, and no `shot`, `light` or `cast`. Give a line `"show": "..."` (what the picture shows, in English) or `"picture": "footage/name.jpg"` (the user's own) where the picture changes, at least in line 1. For made pictures add `"look"`, and `"hero"` or `"same_character": true`, exactly as in the `make-reel` skill. A new picture every 2 to 5 seconds looks best.

**Shots in 3D.** Change the shot every 1 or 2 lines, and let it follow the words. `light` can be `gold`, `dusk` or `night` in any of them, so the same place can come back looking new.

| Shot | What is seen | Its own light |
| --- | --- | --- |
| `walk` | hand in hand through a mustard field | gold |
| `swing` | she is on a rope swing, he pushes | dusk |
| `hug` | close together on a roof terrace, moon | night |
| `away` | they walk off under sky lanterns | night |
| `girl`, `boy` | one of them alone, talking to the viewer | gold, dusk |
| `talk` | the two face each other and talk | gold |
| `meet` | they come towards each other, he waves | gold |
| `sit` | side by side on the terrace wall, moon behind | night |

There are only these two people and these places. If the story needs others, say so and suggest pictures.

**Styles:** `docs/lyric-styles.jpg` shows `voxel` (game blocks), `clay` (soft, warm), `toy` (shiny vinyl), `toon` (anime lines), `paper` (cut paper) and `neon` (night, party). **Cast:** new clothes colours for every reel. **Post text:** as in the `make-reel` skill.

## 3. Draft, then look

```powershell
.venv\Scripts\python.exe lyric.py draft reels\<name>\lyric.json
```

Open `contact_sheet.png` in the reel folder. The words must be right and easy to read, and no face covered. For made pictures open every file in `images/` too, and check hands, faces and whether the picture fits its line. To redo one, change its `show` and run the draft again: only changed voices and pictures are made again. If the program timed a song file, open `work/spec.json`: no line shorter than 1 second, and no long gap where somebody sings.

## 4. Render

```powershell
.venv\Scripts\python.exe lyric.py render reels\<name>\lyric.json
```

It prints how many minutes are left. Wait for it, and ask nothing. The video and its text land in `UPLOAD/`. Hand it over as in step 5 of the `make-reel` skill.

For an `app_song`, tell the user in 3 short steps what the text file says: choose the video, search the song, slide it to the start time and check the first word. Say that the times come from a public list, so they should watch it once with the song before posting.

## A new place or a new action

Only when the user asks for one. Add it to `SHOTS` in `lyric.html`; `lyric.py` finds it by itself. Copy the closest shot and change it. A new look goes into `STYLES` the same way. Keep these rules, because they are what makes it smooth:

- Everything is a function of time. No random numbers and no saved state inside a shot.
- Every move goes through `ease`. Nothing starts or stops suddenly.
- The camera always moves a little, and faces stay below the words (the top third).
- People are never still: `alive` adds breath, hair and cloth. Give each shot its own look, blink and smile.
