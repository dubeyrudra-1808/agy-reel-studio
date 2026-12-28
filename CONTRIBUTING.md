# Contributing

Bug reports, ideas and pull requests are welcome, also if this is your first one.

## Report a problem

Please include the last 20 lines that were printed, your Windows version, and the step that failed: `setup.ps1`, voices,
pictures, motion or editing. Remove your email address and any sign-in link first.

## Change the code

- Every script has a self-test. Run all six before you open a pull request:

  ```powershell
  foreach ($s in 'gpu', 'voice', 'images', 'animate', 'reel', 'lyric') { .venv\Scripts\python.exe "$s.py" --self-test }
  ```

- If you change what runs on the GPU, make one real reel and say in the pull request which part you tested.
- Keep it free: no paid services, and only models whose licence allows commercial use. Link the licence.
- `pack/` is a copy of another project. Please send fixes for it
  [there](https://github.com/Viprasol-Tech/claude-video-editing-skills).
- `.agents/skills/make-reel/SKILL.md` is what the agent reads. Short, plain sentences work best.
