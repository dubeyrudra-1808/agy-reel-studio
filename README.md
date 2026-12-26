# agy reel studio

Say "make a video". Get a finished vertical reel, with the caption and title ready to paste.

An AI agent ([Google Antigravity CLI](https://antigravity.google/), command `agy`) invents the story and directs it.
The scripts in this repository make the voices, pictures and motion on a free Google Colab GPU, and edit the video on
your own PC. There are no paid tools and no API keys.

You get, for every reel:

- a 1080x1920 video for Instagram Reels and YouTube Shorts, with captions, sound effects and checked loudness
- pictures that move, with the same main character in every scene
- a different voice for each character (English), or one natural voice in 22 other languages, including Hindi
- a text file with the Instagram caption, hashtags, YouTube title and description

## What you need

- Windows 11, 8 GB of RAM and about 10 GB of free disk space. No graphics card is needed.
- A Google account for Antigravity and Colab. Use a personal one: the Colab tool asks for wide access to Google Cloud.
- Node.js is not needed.

## Start

```powershell
git clone https://github.com/dubeyrudra-1808/agy-reel-studio.git
cd agy-reel-studio
powershell -ExecutionPolicy Bypass -File setup.ps1
colab usage
agy
```

`setup.ps1` asks before it installs a missing program. `colab usage` signs you in once.

In `agy`, say **make a video**. The first time, you choose the theme, art style, character,
voices, caption style and length, or say "you choose". It writes your answers to `channel.md`. After that you only say "make a video", or double-click `Make Reel.cmd`.

`agy` asks before it runs a command. For the two `reel.py` commands you can choose "always allow". Do not allow
everything.

A reel takes about 25 to 45 minutes. The studio keeps the PC awake while it works, but leave the lid open and the charger
in. The video and its text appear in `UPLOAD/`. You post them yourself.

## Change anything

Talk to `agy` in plain words, before or after a video is made:

- "Show me the script first from now on."
- "The ending is boring. Give me three other endings."
- "Make scene 3 a rooftop chase."
- "Use voice 4 for the hero."
- "Change the art style to claymation."
- "Bigger captions, and no sound effects."

It remakes only the parts that changed, and keeps the old script so you can go back.

## Your main character

Save a clear front view of your character as `channel/hero.png`. Every scene copies the face, hair and clothes from it.
Without a picture, the first scene of each reel sets the look.

## Your voices

Listen to [voice-samples.mp3](voice-samples.mp3) and pick numbers from [VOICES.md](VOICES.md), or record 10 seconds of
your own voice. You can change them at any time: just tell `agy`.

## Good to know

- **Free GPU:** Colab gives one free GPU at a time, does not promise one, and has a daily limit. See the
  [Colab FAQ](https://research.google.com/colaboratory/faq.html). One reel a day is realistic.
- **Colab on Windows:** Google does not officially support its command-line tool on Windows yet. It works here, but an
  update may break it, so the version is fixed.
- **AI label:** turn it on when you post. Instagram can stop recommending
  [realistic AI videos without a label](https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/).
- **Earning money:** YouTube does not pay for
  [mass-produced or template content](https://support.google.com/youtube/answer/1311392). Tell your own stories.
- **Views:** no tool can promise them.
- **Voices and faces:** clone only your own voice, or one you have permission to use. Do not use real people or
  characters from existing shows.
- **Privacy:** your scripts, prompts, hero picture and voice sample go to a temporary Colab machine, which is released
  after each step. Your channel files and videos are in `.gitignore`, so they stay out of Git.

## How it works

| File | What it does |
| --- | --- |
| `.agents/skills/make-reel/SKILL.md` | The steps the agent follows, from idea to final check |
| `reel.py` | Turns `reel.json` into a reel in two steps: `draft`, then `render` after the agent improves the edit |
| `voice.py`, `images.py`, `animate.py` | Voices, pictures and motion |
| `gpu.py` | Rents the Colab GPU, survives dropped connections, and always releases the machine |
| `pack/` | The editing engine: timeline, captions, sound, quality checks, 46 styles |
| `FIXES.md` | Known problems. The agent reads it, and adds what it learns |

Every script has a self-test: `.venv\Scripts\python.exe reel.py --self-test`

To edit footage you filmed yourself, put it in `footage/` and tell `agy` what you want.

## Licences

The code is under the MIT licence. `pack/` is a copy of
[claude-video-editing-skills](https://github.com/Viprasol-Tech/claude-video-editing-skills) at commit `0a0e8a4`, also
MIT, see `pack/LICENSE`.

The scripts download these models when they run:

| Model | Used for | Licence |
| --- | --- | --- |
| [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) | pictures | Apache-2.0 |
| [FastWan 2.2 TI2V 5B](https://huggingface.co/FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers) | motion | Apache-2.0 |
| [TAEHV](https://github.com/madebyollin/taehv) | motion decoding | MIT |
| [Kokoro 82M](https://huggingface.co/hexgrad/Kokoro-82M) | English voices | Apache-2.0 |
| [Chatterbox](https://github.com/resemble-ai/chatterbox) | other languages, voice cloning | MIT |

Chatterbox adds an inaudible watermark to its audio.
