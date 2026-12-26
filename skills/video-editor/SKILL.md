---
name: video-editor
description: Edits talking-head footage into a finished vertical video for Reels, TikTok or Shorts, by choosing the takes, cutting pauses and repetition, and adding captions, on-screen hook and inserts. Sets up the tools it needs the first time, then makes the video file, or writes an exact edit plan to follow in CapCut or another editor. Use when someone has raw video or a transcript and asks to edit, cut, trim, add captions or B-roll, or wants an edit plan.
license: MIT
compatibility: The edit plan works anywhere. Making the video file needs an app that can run commands on your computer, such as Claude Code, with Python 3.10 or newer. The skill installs the rest.
metadata:
  author: Andreas Karavanas
  version: "1.2.0"
---

# Video editor

Keep the best take of every sentence, take out everything said twice, and show what the words talk about.

If there is a script, it is the plan. What the person said on camera wins over what was written.

## First time. Get the tools ready

Do this before you ask for footage. Skip it when you cannot run commands, or when they only want an edit plan.

1. Run `python3 scripts/setup.py` from this skill's folder. On Windows the command may be `python` or `py`. It only looks and changes nothing.
2. **It says READY:** go to step 1 and do not mention the setup.
3. **It says NOT READY:** stop here. Explain in plain words, ask once if you may install, and wait for the answer:
   - **ffmpeg** cuts and joins the video. **Pillow** draws the captions. **Whisper** listens and writes what is said, with the time of every word.
   - It downloads under 1 GB, once, takes a few minutes and needs 2 GB free. These tools run on their computer and do not upload the video. You do read the transcript and some still frames, so say that too.
   - It goes in one folder, `.content-os-skills` in their home folder. Nothing else on the computer changes, and deleting the folder removes it.
   Ask even if you find similar tools on the computer. The scripts are tested with this set, so do not rewrite them around another one.
4. After a yes, run `python3 scripts/setup.py --install`. It finishes with a small test edit. Tell them "Ready" and ask for the footage.
5. **No, or it fails:** say in one sentence what stopped it, and carry on with the edit plan. If Python is missing or old, send them to python.org/downloads and offer to continue after.

## Step 1. See what you have

- **You can run commands and have the file:** make the video. Work on a copy and never write over the original.
- **You cannot:** give the edit plan from `references/edit-plan.md`, for them to follow in their editor.

Ask for what is missing: the footage, the screens or photos the video talks about, and where it will be posted.

Then write down what is said:

```
python3 scripts/transcribe.py raw.mp4
```

It saves `raw.json` next to the video. Read it and correct names and brands there, because the captions come from it. If many words are wrong, move that file and run again with `--model large-v3-turbo`, which is slower and downloads about 1.6 GB more.

If you cannot run commands, ask for a transcript with times. CapCut and most editors can export one.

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
