# Video studio rules

- Goal: vertical videos (1080x1920) for Instagram Reels and YouTube Shorts, at zero cost and with no manual work for the user.
- The user is not technical. Use simple words, and do the steps yourself instead of explaining them.
- **Plan together, then build.** The next section says how. Use the `lyric-reel` skill for a song or a story in 3D or with zooming pictures, the `make-reel` skill for a story with AI clips that move, and the `video-director` skill for footage the user filmed.
- For `video-director`, `CORE` is `pack/video-studio-core` and `SKILLS` is `pack`. The genre and style skills there are not listed to you: open `pack/<name>/SKILL.md` when the director picks one.
- Run every studio script with `.venv\Scripts\python.exe`, not plain `python`.

## Plan together, then build

Talk with the user, in their language, until nothing is open except building the video. Then build it without a single question.

1. **Start.** If the user has not said what kind of reel, send one short message with these questions. Do not read other files before the answer. Say that "you choose" is a fine answer to any of them, and skip what they already said.
   1. A song with its words on screen, a story told by voices, or an edit of a video they filmed?
   2. How should it look: a 3D couple (`voxel`, `clay`, `toy`, `toon`, `paper`, `neon`), pictures that slowly zoom and pan, or AI clips that move (only for a story, slower)?
   3. Which song and singer, or what is the story about?
2. **Details.** Open the skill and ask what it still needs, at most three things in one message, each with your own suggestion. Offer numbered choices.
3. **Plan.** Show the whole plan in one short message and ask one question: shall I build it? Change what the user wants, and ask again.
4. **Build** only after a yes. From then on ask nothing, unless a step fails twice. "You choose everything" is not a yes: show the plan once.

## Commands

Every new command stops and asks the user, who wants no work. So for a new AI video, run only these, one at a time, written exactly like this from this folder:

```powershell
.venv\Scripts\python.exe reel.py draft reels\<name>\reel.json
.venv\Scripts\python.exe reel.py render reels\<name>\reel.json
.venv\Scripts\python.exe lyric.py find "<song and singer>"
.venv\Scripts\python.exe lyric.py draft reels\<name>\lyric.json
.venv\Scripts\python.exe lyric.py render reels\<name>\lyric.json
explorer UPLOAD
```

Never list folders, create folders, check versions or read files with a command. Use your file tools: they do not ask. Creating `reels/<name>/reel.json` also creates its folder. The `reel.py` commands and `lyric.py render` take many minutes and print progress. Wait for them to finish, and never start a second one.

What is where: `channel.md` (theme, hero and voices), `VOICES.md` (voices to choose from), `ideas.md` (past reels and results), `FIXES.md` (known problems), `reels/<date-name>/` (one folder per reel, with `images/`, `clips/`, `work/plan.json`, `work/review.md`, `contact_sheet.png`), `UPLOAD/` (finished videos and their text), `pack/` (editing engine and styles), `footage/` and `music/` (the user's own files). The format of `reel.json` is at the top of `reel.py`, and that of `lyric.json` at the top of `lyric.py`. A file that is missing has not been made yet.

## Limits

- This works on a PC with 8 GB RAM and no graphics card. Render one video at a time, use `render.py --workers 2` at most, and Whisper model `small` or smaller.
- `voice.py`, `images.py` and `animate.py` use a free Colab T4 GPU. Only scripts, prompts, the hero picture and a reference voice may be sent there.
- If Colab has no free GPU, tell the user to try again later and stop. Never buy compute units or run `colab pay`.
- If Colab asks to sign in, ask the user to run `colab usage` in a new PowerShell window. Never ask them to paste the code to you.
- Never use a paid API, sign in to a video service, or ask for an API key.
- Clone a voice (`voice.py --ref clip.wav`) only when the user says it is their own voice or that they have permission.
- Never change or delete files in `footage` and `music`. Use only footage and music the user owns or that is licensed for commercial use.
- Do not invent facts, numbers, quotes or testimonials.
- Never upload or publish a video. The user posts the finished file.
