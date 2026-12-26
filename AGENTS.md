# Video studio rules

- Goal: vertical videos (1080x1920) for Instagram Reels and YouTube Shorts, at zero cost and with no manual work for the user.
- The user is not technical. Use simple words, and do the steps yourself instead of explaining them.
- To create a new AI video, use the `make-reel` skill. To edit footage the user filmed, use the `video-director` skill.
- For `video-director`, `CORE` is `pack/video-studio-core` and `SKILLS` is `pack`. The genre and style skills there are not listed to you: open `pack/<name>/SKILL.md` when the director picks one.
- Run every studio script with `.venv\Scripts\python.exe`, not plain `python`.

## Commands

Every new command stops and asks the user, who wants no work. So for a new AI video, run only these, one at a time, written exactly like this from this folder:

```powershell
.venv\Scripts\python.exe reel.py draft reels\<name>\reel.json
.venv\Scripts\python.exe reel.py render reels\<name>\reel.json
explorer UPLOAD
```

Never list folders, create folders, check versions or read files with a command. Use your file tools: they do not ask. Creating `reels/<name>/reel.json` also creates its folder. Both `reel.py` commands take many minutes and print progress. Wait for them to finish, and never start a second one.

What is where: `channel.md` (theme, hero and voices), `VOICES.md` (voices to choose from), `ideas.md` (past reels and results), `FIXES.md` (known problems), `reels/<date-name>/` (one folder per reel, with `images/`, `clips/`, `work/plan.json`, `work/review.md`, `contact_sheet.png`), `UPLOAD/` (finished videos and their text), `pack/` (editing engine and styles), `footage/` and `music/` (the user's own files). The format of `reel.json` is at the top of `reel.py`. A file that is missing has not been made yet.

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
