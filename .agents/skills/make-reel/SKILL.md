---
name: make-reel
description: Makes a finished AI-generated vertical reel (Instagram Reels, YouTube Shorts) from a topic, or from no topic at all. Finds a trending angle, writes the hook and script, then generates voice, images, captions and the final video at zero cost. Use for "make a video", "make a reel", "make a short", "make today's video", "make 3 reels", faceless or AI video requests. For editing footage the user filmed, use video-director instead.
---

# Make a reel

The user wants no manual work. First agree on the plan as `AGENTS.md` says: idea, script, look and voices. After the user says yes, do every step yourself, and do not ask questions unless a step fails twice.

## 0. Know the channel

Read `channel.md`. It keeps the channel the same from reel to reel, which is what turns viewers into followers. Follow its language, hero, look, voices and story plan exactly, and never replace it.

If the file does not exist, this is a new channel, and the user decides what it becomes. Send one short message with these numbered choices. Say that "you choose" is a fine answer to any of them, or to all:

1. **Theme:** offer four different ideas, such as an original anime story, strange true facts, tiny moral stories or a funny everyday hero.
2. **Art style:** 2D anime, 3D cartoon, claymation, paper cut-out, comic book, watercolour, pixel art, oil painting, or their own idea. Point to `docs/styles.jpg`, which shows all eight.
3. **Main character:** they describe one, save a picture as `channel/hero.png`, or let you invent one.
4. **Language and voices:** point to `voice-samples.mp3` and the numbers in `VOICES.md`. They can also use their own voice.
5. **Caption style:** offer three from the list in step 2 of this skill, each with four words on how it looks.
6. **Length:** about 20, 30 or 45 seconds.
7. **Script check:** should you show the script before making the video, or just make it?

Then write `channel.md` with these parts:

- **Theme:** one narrow theme with endless stories, the feeling, and who it is for.
- **Hero:** one original character with a name, age, clothes, colours, a funny habit and a voice. Write the exact English description to paste into every `show`.
- **Others:** up to four people or creatures who return, described the same way.
- **Look:** one stylised art style and light, used in every reel.
- **Cast:** the `voices` for `reel.json`, one name from `VOICES.md` for each character. If the user records their own voice, write `clone` instead. Change them whenever the user asks.
- **Story plan:** if it is a series, ten episodes in one line each, with a question at the end of every one.
- **Captions, length and script check:** what the user chose.
- **Never:** what this channel does not do.

The hero, look and voices stay the same. The story, setting, hook and twist must be new every time, because YouTube does not pay for videos that feel copied from one template.

## 1. Pick the idea

- Read `ideas.md` if it exists. It lists past reels and what the user said about their results. Never repeat an idea or a hook.
- If `channel.md` has a story plan, make the next episode that `ideas.md` does not list yet. Read the earlier `reel.json` files first, so names, places and events stay true. A made-up story needs no web search and no `sources.md`.
- Otherwise, if the user gave no topic, search the web for what the channel's audience is talking about this week. Pick one with a surprising fact, a strong emotion or a story twist. Check every fact on two separate sites, and save the links in `reels/<name>/sources.md`.
- Never use: real people's faces or voices, fake news, made-up quotes or numbers, brand logos, copyrighted characters, sexual content, or an AI "expert" on health, law, money or politics. These get accounts limited or removed.

## 2. Write it

Create `reels/<name>/reel.json`. The format is at the top of `reel.py`.

- **Hook:** scene 1 opens with the most surprising part, in under 3 seconds. No greeting and no introduction.
- **Length:** the one in `channel.md`, otherwise 20 to 35 seconds. Plan 7 to 10 scenes and 55 to 80 spoken words for 30 seconds.
- **Each scene:** one sentence of 5 to 12 words. Every scene adds something new. Put a turn or twist near the middle.
- **Ending:** the last line leads back into the first line, so the video loops.
- **Language:** the one in `channel.md`. For English set `lang` to `en`, and write short, plain, spoken lines that a 14-year-old anywhere understands. For Hindi set `hi`, and write everything in Devanagari, also common English words such as फ़ोन.
- **Title:** 7 words at most. It is the on-screen hook, so do not copy scene 1 word for word.
- **`show`:** one clear subject doing one thing, with setting, light and camera angle. Write it in English. Never ask for text inside an image.
- **`move`:** give it to every scene. A scene spoken for more than 4.7 seconds stays still, so split long lines. Say what the people do, how hair and cloth react, and how the camera moves: "She turns to the window, her hair swings, the camera slowly pushes in." One clear action works best. The picture in `show` is the first frame, so describe the moment just before the action there.
- **`who`:** in English reels, the speaker's name from `voices`. The first voice in the list is the narrator.
- **`look`:** copy it from `channel.md`. It should be stylised, such as 3D animation, claymation, anime or paper cut-out, not photo-realistic.
- **Hero:** if `channel.md` names a hero picture, put it in `hero`, and add `"hero": false` to scenes where the hero is not visible. Without a picture, set `same_character` to true and show the hero clearly in scene 1, because every other scene copies that image.
- **Style:** `bold-bounce`, `comic-panel`, `paper-cut`, `sticker-pop`, `vhs-tape`, `kinetic-launch`, `halo-cut` or `doc-real`. Pick what fits the story.
- **Post text:** fill in `caption`, `hashtags` (3 to 5), `youtube_title` and `sound`. The caption has a first line that makes people curious, one or two short lines about the story, and one easy question at the end, so people comment. Do not add a list of search words.

### Script check

If `channel.md` says to show the script first, stop here. Show the title, then one numbered line per scene with what is said and what is seen, and ask what to change. Change only what the user asks for, show those lines again, and go on when they agree. The slow GPU work starts only after that.

## 3. Make the draft

```powershell
.venv\Scripts\python.exe reel.py draft reels\<name>\reel.json
```

This makes the voices, pictures and motion on the free GPU, then a first edit in `work/plan.json`. It takes 25 to 40 minutes, and prints progress as it goes. Let it finish, and run one reel at a time.

Open `contact_sheet.png` and every file in `images/`. Look at each picture on its own, and check in this order: two hands and two arms for every person, fingers, faces, objects that float or are held by nobody, a character that changes, and whether the picture matches its line. Say in `show` what each hand does when somebody holds something. To redo images, change the `show` text of those scenes and run the draft again. To redo only the motion, change `move`. If any step fails, read `FIXES.md`, fix the cause, and run the same command again in the same turn. Do not end your turn with a plan or a progress report: you are done only when the video is in `UPLOAD/`, or when the user must do something.

## 4. Edit it like a professional

The draft is automatic, so it is average. Never deliver it as it is. Before the first reel of a session, read `craft.md` sections 0, 3 and 4, `plan-schema.md` and `motion.md`, all in `pack/video-studio-core/references/`. Then improve `work/plan.json`:

1. **First 1.5 seconds:** put the hook on screen as a `headline`, 7 words at most. Add a zoom and one `impact` or `whoosh` sound.
2. **Something changes every 1.5 to 3 seconds:** a new image, a zoom, a text pop or a sound. Vary the zoom sizes and the gaps, because an even rhythm feels like a machine.
3. **Emphasis:** choose 5 to 8 words that carry the meaning and list them as caption `keywords`. Remove weak ones that the draft picked.
4. **Match picture to words:** use a `counter` or `bars` for numbers, a `scribble` arrow or circle to point, and a short `burst` for a strong feeling. Use 2 overlays at once at most.
5. **The turn:** just before the twist, leave a short gap with no overlay. Then hit with a zoom and a sound together.
6. **Captions:** they must match the script exactly and stay clear of faces. Keep all text between 10% and 80% of the height, because app buttons cover the rest.
7. **End:** finish within 1 second of the last word. No outro.

Then render:

```powershell
.venv\Scripts\python.exe reel.py render reels\<name>\reel.json
```

Now judge the result as a stranger who is scrolling. Score each from 1 to 10: hook, clarity, pace, look, sound, ending. Check the new `contact_sheet.png` and the QC report. Fix every FAIL and anything you scored below 8, then render again. Stop after 3 rounds and tell the user what is still weak.

## 5. Hand over

- Name each reel folder with the date first, such as `reels/2026-12-27-ep1-first-zero`.
- Add one line to `ideas.md`: date, name, idea, hook and style.
- `reel.py render` puts the video and its text file in `UPLOAD/`. Open that folder for the user with `explorer UPLOAD`.
- Reply in 3 short lines: the video is ready, copy the text from the file next to it, and turn on the AI label. Instagram can stop recommending realistic AI videos that are not labelled.
- Then ask one thing: how many views did yesterday's reel get? Do not ask before the video is ready.
- Never promise views.

## 6. When the user wants changes

Do it yourself, and tell the user only what changed and how long it takes. Copy the reel folder's `reel.json` to `reel.old.json` first, so you can go back.

| The user says | Change | Then run |
| --- | --- | --- |
| The story, a line or the ending is not good | `say`, and `show` where needed, in `reel.json` | `draft`, edit again, `render` |
| A picture is wrong | `show` of that scene | `draft`, edit again, `render` |
| The movement is wrong | `move` of that scene | `draft`, edit again, `render` |
| Another voice | `voices` in `reel.json` | `draft`, edit again, `render` |
| Captions, zooms, sounds or music | `work/plan.json` | `render` |
| Another caption style | `style` in `reel.json` | `draft`, edit again, `render` |
| Always do it this way from now on | `channel.md` | nothing |
| A new theme, hero or art style for the whole channel | show the new `channel.md` part first, and save the old file as `channel.old.md` | nothing |

`draft` makes only what changed: new voices when a line changed, new pictures when a `show` changed, and new motion for changed pictures. It always writes a new `work/plan.json`, so do your edit of step 4 again.

If the user only says "I don't like it", offer three short, clearly different directions and let them pick one.

## 7. Get better every time

- When the user reports results, write views, average watch time and shares in `ideas.md` next to that reel.
- After every 5 reels with numbers, compare the best and the worst. Write what the best had in common as a rule at the top of `ideas.md`, and follow it.
- Make 2 of every 3 reels close to what worked, with a new idea. Use the third to test something new.
- When you solve a new problem, add the fix to `FIXES.md`.
