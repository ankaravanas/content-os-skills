---
name: video-editor
description: Edits talking-head footage into a finished vertical video for Reels, TikTok or Shorts, by choosing the takes, cutting pauses and repetition, and adding captions, on-screen hook and inserts. Makes the video file when it can run ffmpeg, or an exact edit plan to follow in CapCut or another editor. Use when someone has raw video or a transcript and asks to edit, cut, trim, add captions or B-roll, or wants an edit plan.
license: MIT
compatibility: The edit plan works anywhere. Making the video file needs ffmpeg, Python 3 with Pillow, and a transcript with word times.
metadata:
  author: Andreas Karavanas
  version: "1.1.0"
---

# Video editor

Keep the best take of every sentence, take out everything said twice, and show what the words talk about.

If there is a script, it is the plan. What the person said on camera wins over what was written.

## Step 1. See what you have

- **You can run commands and have the file:** make the video. Work on a copy and never write over the original.
- **You cannot:** give the edit plan from `references/edit-plan.md`, for them to follow in their editor.

Ask for what is missing: the footage, a transcript with times, the screens or photos the video talks about, and where it will be posted.

For the transcript, use what they already have, such as Whisper with word times: `whisper raw.mp4 --word_timestamps True --output_format json`. Ask before you install anything.

## Step 2. Choose what stays

Read the whole transcript before you cut.

1. **Takes.** When a line was said more than once, keep the last complete one.
2. **Repetition.** Find the same idea in other words, even inside one sentence. Keep the clearer version, usually the second.
3. **Dead air.** Cut pauses over about half a second, false starts, "um", and the look at the phone at the start and end.
4. **Order.** If the best line comes late, copy it to the front as the hook. It can stay in its place too.

Cut only inside a pause. Start a piece 2 to 4 frames before the voice and end it after the last sound has faded, because "s" and "t" go on longer than they look. Never cut out half a thought.

Show the list of what came out, so the person can bring something back.

## Step 3. Decide what we see

Go sentence by sentence:

| The sentence | What to show |
|---|---|
| The hook | Face with on-screen text, or the result in the top half |
| Names an app or site | The real screen |
| A step | Screen recording of that step |
| Compares 2 things | Both, one above the other |
| An opinion or something personal | Only the face |
| The request at the end | The word to comment, large |

- Every insert stays 2 to 3 seconds or more. 1 to 3 inserts for each part of the video.
- It appears on the word that names it, never before.
- Use their own material first. No stand-in for a screen they could record.
- Few zooms and effects. 6 to 8 sounds in the whole video are plenty.

## Step 4. Text on screen

For a 1080 x 1920 video:

- **Hook text:** from the first frame until the hook sentence ends. Up to 10 words on 2 lines, on a solid background, with other words than the ones they say.
- **Captions:** the whole video, 2 to 4 words at a time, exactly what is said. Below the chin, never over the mouth.
- **Safe area:** nothing important in the top 220 pixels or below 1600.

## Step 5. Make it

Write `edit.json` as described in `references/edit-plan.md`, then:

```
python3 scripts/edit.py edit.json
```

It cuts, joins, crops to vertical, adds inserts, hook and captions, sets the volume, and writes the video plus a sheet of frames from every cut and insert.

Look at the sheet. Check that no cut lands on a blink or half-open mouth, that captions stay off the face, and that each insert shows the right thing. Fix `edit.json` and run again.

Start with the first 20 seconds if the video is long, and show it before you do the rest.

## What to deliver

1. The video, or the edit plan.
2. Length before and after, and what came out.
3. Anything missing: screens to record, a take to redo.

## Check before you deliver

- Transcribe the finished video, or listen to it once. Is any word cut or said twice?
- Read only the captions. Do they match the voice?
- Watch the first 3 seconds with the sound off. Is the topic clear?
- Is there private data on any screen: names, emails, prices, other tabs?
- Say what you have not seen or heard yourself.
