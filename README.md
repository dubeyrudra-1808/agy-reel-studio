<div align="center">

# agy reel studio

### Say what you want. Get a finished reel.

Song reels and stories in 3D, animated AI stories, and photo reels. An AI agent plans it with you, makes it, checks it
and writes the text for your post.<br>
**No API keys. No subscriptions. 3D reels are made on your own PC.**

[![self-tests](https://github.com/dubeyrudra-1808/agy-reel-studio/actions/workflows/test.yml/badge.svg)](https://github.com/dubeyrudra-1808/agy-reel-studio/actions/workflows/test.yml)
[![MIT licence](https://img.shields.io/badge/licence-MIT-22c55e?style=flat-square)](LICENSE)
![Cost: 0 dollars](https://img.shields.io/badge/cost-%240-f5b942?style=flat-square)
![No API keys](https://img.shields.io/badge/API_keys-none-7b3df0?style=flat-square)
![Windows 11](https://img.shields.io/badge/Windows-11-2e5bff?style=flat-square)
![Voices in 23 languages](https://img.shields.io/badge/voices-23_languages-ef4444?style=flat-square)

| 3D story, about 15 minutes to make | AI clips, about 45 minutes to make |
| :---: | :---: |
| <img src="docs/demo-3d.gif" width="270" alt="A 3D couple under the moon, in the field and under sky lanterns, with captions"> | <img src="docs/demo.gif" width="270" alt="An animated claymation reel about a watchmaker, with captions"> |
| **[Watch it with sound](https://github.com/dubeyrudra-1808/agy-reel-studio/releases/tag/v1.1.0)** | **[Watch it with sound](https://github.com/dubeyrudra-1808/agy-reel-studio/releases/tag/v1.0.0)** |

</div>

**Left:** the agent offered three ideas, and the answer was "2, 1, 1". It wrote the script, chose the scenes, three voices
and the clothes, showed the plan, and built it after a yes.

**Right:** the agent got one line, *"make a video. This is a new channel: English, you choose the theme."* It invented the
channel, the watchmaker and the twist, cast three voices, animated nine scenes, and fixed what it did not like.

## Three steps

```powershell
git clone https://github.com/dubeyrudra-1808/agy-reel-studio.git
cd agy-reel-studio
powershell -ExecutionPolicy Bypass -File setup.ps1
```

1. Run the three lines above. The setup asks before it installs a missing program.
2. Run `colab usage` and sign in with Google, once. 3D song reels work without this step.
3. Run `agy` and say **make a video**.

The first time, you choose the theme, art style, character, voices, caption style and length, or say "you choose".
After that, say "make a video", answer a few questions with a number, and say yes to the plan. The reel and its caption,
title and hashtags appear in `UPLOAD/`.

## What it can make

- **Song reels in 3D:** name a famous song. The agent finds the words and their times, and a 3D couple lives the song
  while every word appears as it is sung. The camera never stops. It is made on your PC in about 6 minutes, without
  Colab. The video is silent: you add the song in the Instagram app, and a text file tells you the second to start at.
  Say "make a song reel".
- **Stories in the same 3D world:** a narrator and two characters with their own voices. Say "make a 3D story".
- **Pictures that zoom and pan:** your photos or AI pictures, for a song or a story. Say "make a photo reel".
- **Stories with moving AI clips:** your own character in any world you can describe, made on a free Colab GPU. Say
  "make a video".
- **An edit of a video you filmed:** put it in `footage/` and say what you want.

Pick one of six looks for the 3D world:

<img src="docs/lyric-styles.jpg" width="100%" alt="The same two scenes as voxel, clay, toy, toon, paper and neon">

The agent asks what you want, shows you the whole plan, and starts building only when you say yes.

There is more for the curious:

- **Other 3D scenes** (experimental): `pack/threejs-3d` teaches the agent to write a new Three.js scene, such as a train
  on a bridge. There is no ready scene for it yet.
- **96 skills in all** — weddings, podcasts, ads, tutorials, sports, news and
  more. The agent picks the right one; the full list is in
  [docs/SKILLS.md](docs/SKILLS.md).

## Pick any look for AI pictures

One scene, eight styles, all made on the free GPU. A picture takes about 12 seconds, so it is easy to pick the best of a
few tries. Your own idea for a style works too.

<img src="docs/styles.jpg" width="100%" alt="The same scene as 2D anime, 3D cartoon, claymation, paper cut-out, comic book, watercolour, pixel art and oil painting">

## What you get

| | |
| --- | --- |
| **A character people remember** | Save one picture of your hero. Every scene copies the face, hair and clothes. |
| **Real motion** | People walk, hair moves, the camera pushes in. It is not a slideshow. |
| **A cast** | A different voice for each character in English. One natural voice, or your own, in 22 other languages. |
| **A real edit** | Word-by-word captions, zooms, sound effects, even loudness, and a quality check before you see it. |
| **Changes in plain words** | "The ending is boring, give me three others." Only the changed scenes are made again. |
| **An agent that learns** | Tell it how many views a reel got. It keeps notes, and repeats what worked. |

## What you need

- Windows 11, 8 GB of RAM and about 10 GB of free disk space. No graphics card is needed: the graphics
  chip built into the processor is enough for 3D.
- A Google account for Antigravity and Colab. Use a personal one: the Colab tool asks for wide access to Google Cloud.

## Daily use

Say "make a video" in `agy`, or double-click `Make Reel.cmd`.

`agy` asks before it runs a command. For the two `reel.py` commands you can choose "always allow". Do not allow
everything.

A 3D song reel takes about 6 minutes. A story with moving AI clips takes about 45, and most of that is waiting for the free GPU. The studio keeps the PC awake while
it works, but leave the lid open and the charger in. You post the video yourself.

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

- **AI mistakes:** a third hand or a floating object still happens. The agent checks every picture, but look at the video
  yourself before you post it, and tell `agy` which scene to redo.
- **Free GPU:** Colab gives one free GPU at a time, does not promise one, and has a daily limit. See the
  [Colab FAQ](https://research.google.com/colaboratory/faq.html). One reel a day is realistic.
- **Colab on Windows:** Google does not officially support its command-line tool on Windows yet. It works here, but an
  update may break it, so the version is fixed.
- **AI label:** turn it on when you post. Instagram can stop recommending
  [realistic AI videos without a label](https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/).
- **Earning money:** YouTube does not pay for
  [mass-produced or template content](https://support.google.com/youtube/answer/1311392). Tell your own stories.
- **Views:** no tool can promise them.
- **Songs:** the studio never downloads music. Whether your account may use a song, and show its words, depends on the
  song and on Instagram's rules. Business accounts have a smaller music library.
- **Voices and faces:** clone only your own voice, or one you have permission to use. Do not use real people or
  characters from existing shows.
- **Privacy:** your scripts, prompts, hero picture and voice sample go to a temporary Colab machine, which is released
  after each step. Your channel files and videos are in `.gitignore`, so they stay out of Git. For a song reel, the name of the song goes to
  [lrclib.net](https://lrclib.net), a free public list of song words.

## How it works

| File | What it does |
| --- | --- |
| `.agents/skills/make-reel/SKILL.md` | The steps the agent follows, from idea to final check |
| `reel.py` | Turns `reel.json` into a reel in two steps: `draft`, then `render` after the agent improves the edit |
| `lyric.py`, `lyric.html` | Turns a song and its words into a 3D story reel, on your own graphics chip |
| `voice.py`, `images.py`, `animate.py` | Voices, pictures and motion |
| `gpu.py` | Rents the Colab GPU, survives dropped connections, and always releases the machine |
| `pack/` | The editing engine: timeline, captions, sound, quality checks, and [96 skills](docs/SKILLS.md) |
| `scripts/check_skills.py` | Checks every skill and regenerates the skills index |
| `FIXES.md` | Known problems. The agent reads it, and adds what it learns |

Every script has a self-test: `.venv\Scripts\python.exe reel.py --self-test`

To edit footage you filmed yourself, put it in `footage/` and tell `agy` what you want.

## Help wanted

This is a young project, tested on one Windows PC so far. The most useful things you can do:

- **Try it and tell us** where the setup failed, in an [issue](https://github.com/dubeyrudra-1808/agy-reel-studio/issues).
- **Mac and Linux:** the scripts are plain Python, but there is only a Windows setup.
- **Show your reel** in an issue. Good ones go into this page, with a link to your channel.

See [CONTRIBUTING.md](CONTRIBUTING.md). If the studio made you a reel you like, a star helps other people find it.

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

The 3D reels use [Three.js](https://threejs.org) (MIT) and the font [Baloo 2](https://fonts.google.com/specimen/Baloo+2)
(OFL), both loaded from the internet while the video is made.
