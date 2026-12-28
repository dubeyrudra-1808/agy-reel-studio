---
name: threejs-3d
description: "Code-driven 3D animation reels with Three.js: build a real-time 3D scene in the browser (train on a bridge, city flythrough, product orbit, logo reveal), render it frame by frame to a vertical 9:16 reel, and finish with captions and sound in video-studio-core. The secret is naming real 3D techniques instead of feelings: PBR materials, HDRI environment lighting, soft shadows, depth of field, bloom, fog, instancing, easing curves. Use when the user says: 3D animation, three.js, WebGL, 3D scene, product spin, flythrough, epic 3D reel. No GPU model and no API key: the scene is code, so every frame is exact and repeatable."
license: MIT
---

# Three.js 3D

A 3D reel made of code, not of a video model. The same scene renders the same
way every time, the camera goes exactly where you say, and nothing melts,
grows a third hand, or forgets what the hero looks like.

- **Best for:** epic establishing shots, trains / cars / planes in motion, city
  and landscape flythroughs, product orbits, logo and title reveals, abstract
  loops, lyric-video backgrounds
- **Inputs:** one sentence describing the scene, optionally a logo / texture /
  model file (.glb) and the music or voice track
- **Formats:** 9:16 1080x1920 (default), 16:9 1920x1080, square loop
- **Duration target:** 7-15 s for a hook reel, up to 30 s with a camera story
- **Cost:** zero. No Colab GPU, no API key. A normal laptop renders it.

## The one rule: name techniques, not feelings

"Make it look epic" gets you a toy. Feelings are not render settings. Every
word below names a real technique the agent can actually switch on, and each
one visibly changes the frame:

| Say this | What it does |
| --- | --- |
| **PBR materials** | metal looks like metal, wet stone looks wet (roughness / metalness maps) |
| **HDRI environment lighting** | the scene is lit by a real sky, reflections come free |
| **Soft shadows (PCFSoft)** | shadow edges blur like sunlight, not like a stencil |
| **ACES tone mapping** | film-like contrast, highlights roll off instead of clipping |
| **Bloom** | lights, neon and sun glint glow |
| **Depth of field** | background melts, subject pops (use sparingly, it costs frames) |
| **Exponential fog** | distance fades into atmosphere, depth for free |
| **Instancing** | ten thousand trees / sleepers / stars for the price of one |
| **Normal-mapped detail** | surface detail without heavy geometry |
| **Easing curves** | camera and objects accelerate like real mass, never robot-linear |
| **Motion blur / frame blending** | fast motion smears like a camera, not a slideshow |

A weak prompt: "an epic train crossing a bridge at sunset, cinematic."
A strong prompt: "low tracking shot beside a steel truss bridge at golden
hour, PBR rusted steel, HDRI sky, exponential fog in the valley, soft
shadows, ACES tone mapping, slight bloom on the headlamp, camera eases from
a wide to a close pass as the train crosses."

Same train, same bridge, same camera. The words are the difference.

## Before you start

- Needs **video-studio-core** in the same skills folder for captions, sound
  and the final encode. `CORE` = `video-studio-core`.
- Check the machine: `node --version` (18+) and a Chromium-class browser.
  No GPU is required; WebGL on integrated graphics is enough for the scenes
  in this skill. Keep triangle counts honest (under ~500k) and it stays smooth.
- Agree the shot in one sentence first: subject, camera move, light, mood.
  One scene, one camera story. A reel is not a film.

## How a pro builds the scene

1. **Block out first.** Grey boxes, one light, the camera move. If the shot
   does not read in grey, no material will save it.
2. **Light before detail.** HDRI sky + one directional sun with soft shadows.
   Golden hour and blue hour forgive almost everything; noon forgives nothing.
3. **Materials second.** PBR with roughness variation. Perfectly clean and
   perfectly rough both look fake; break every surface up a little.
4. **Atmosphere third.** Fog for depth, bloom for lights, dust / rain /
   particles for air. Atmosphere is 80% of "epic".
5. **Camera last, with easing.** Slow push-ins, low tracking shots and gentle
   orbits read as expensive. Fast whips read as cheap. Ease every move.
6. **Post last.** ACES tone mapping always. Bloom lightly. Depth of field
   only when the subject must separate from a busy background.

## Render it to a reel

Render deterministically: step the scene clock by exactly 1/30 s per frame,
screenshot each frame, and encode with ffmpeg. Never screen-record in real
time; a dropped frame in a recording is forever, a rendered frame is exact.

```js
// scene.js - the pattern, whatever the scene is
const FPS = 30, SECONDS = 10;
for (let frame = 0; frame < FPS * SECONDS; frame++) {
  updateScene(frame / FPS);          // animation is a pure function of time
  renderer.render(scene, camera);
  await saveFrame(canvas, frame);    // PNG sequence, 1080x1920
}
```

```bash
ffmpeg -framerate 30 -i frames/%05d.png -i music.wav \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -shortest reel.mp4
```

Then hand `reel.mp4` to **video-studio-core** for captions, loudness
(-14 LUFS) and the quality check, exactly like any other footage.

## Camera recipes that always work

| Shot | Recipe |
| --- | --- |
| **Hero pass** | low camera, subject crosses frame, slight pan with easing |
| **Reveal** | start tight on a detail, pull back and rise to the wide |
| **Orbit** | slow 30-60 degree arc, subject centre, background parallaxes |
| **Flythrough** | camera on a spline through the scene, look-ahead point eased |
| **Loop** | end frame matches start frame; rotate or cycle one full turn |

## Common mistakes

- Asking for feelings ("epic", "stunning", "cinematic") instead of techniques.
- No fog and no atmosphere: the scene reads as a video game from 2005.
- Linear camera moves. Real cameras and real mass ease in and out.
- Too much bloom and depth of field: glow soup, nothing is sharp.
- Rendering at real time and screen-recording the stutters.
- A scene with no single subject. One hero per shot, everything else supports.
- Forgetting the safe area: captions live in the lower third, keep the
  subject's face and the action out of it.

## Client (viewer) judges

First frame stops the thumb. Motion feels heavy and real. Light looks like a
place, not a render. The loop or ending makes them watch twice.
