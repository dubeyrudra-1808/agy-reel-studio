# Known problems and fixes

Add a line here each time you solve something new.

| What you see | What to do |
| --- | --- |
| `Lost contact with the Colab machine` | The PC was asleep, its lid was closed or the internet was off, so Google ended the job. Keep it plugged in with the lid open and run the same command again. Finished steps are reused. |
| `Allocation refused` or `Colab step failed: new` | Colab allows one free GPU at a time, and has a daily limit. Run `colab sessions`. If one is left from this studio (`studio-...`), run `colab stop -s <name>`. Otherwise wait a few hours. |
| Colab prints a Google sign-in link | The sign-in expired. Ask the user to run `colab usage` in a new PowerShell window and sign in with the same Google account. |
| `CUDA out of memory` in `images.py` | Lower `H` and `W` at the top of `images.py`, for example 672 x 1184. Both must divide by 16. |
| `CUDA out of memory` in `animate.py` | In `clip_size`, lower 89, for example to 73. Longer clips then use the smaller size. |
| The voice says a word wrongly | Spell it the way it sounds, or use a simpler word. Write numbers as words. |
| The voice adds noise or repeats itself | Split the sentence into two shorter ones and run the draft again. |
| The character changes between scenes | Describe the same clothes, hair and age in every `show`, and use the `hero` picture from `channel.md`. |
| The hero appears in a scene where nobody should be | Add `"hero": false` to that scene and run the draft again. |
| A face or a detail changes while it moves | Ask for one small action in `move` instead of several, or remove `move` so the picture stays still. |
| A scene does not move | It is spoken for more than 4.7 seconds. Split it into two scenes. |
| Captions show empty boxes | The style's font has no letters for this language. Pick another style from the list in the `make-reel` skill. |
| Captions are slightly off the voice | Run `pack/video-studio-core/scripts/transcribe.py` with `--text` on the sentence that is off, and copy its times into `words` in `work/plan.json`. |
| The render is very slow or the PC freezes | Close Chrome and other apps. Change `--workers` from 2 to 1 in `reel.py`. |
| `ffmpeg` is not found | Open a new terminal. If it still fails, run `winget install Gyan.FFmpeg`. |
