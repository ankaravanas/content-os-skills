# Edit plan and edit.json

## The plan, for any editor

Write it only after you have the words with their times.

**Length:** 1:52 raw, 0:41 final

| # | From | To | What they say | We see | Text on screen |
|---|---|---|---|---|---|
| 1 | 0:31.2 | 0:35.0 | This scribble is now a clean Excel table. | Paper in hand, then the table | Scribble in, Excel out |
| 2 | 0:12.4 | 0:16.1 | Take a photo of the list. | Phone taking the photo | |
| 3 | 1:04.0 | 1:09.3 | I added one line: flag anything you can't read. | The prompt, on that line | |

**What came out**

| From | To | Why |
|---|---|---|
| 0:00.0 | 0:12.4 | 2 takes of the opening that stopped halfway |
| 0:16.1 | 0:19.8 | "Take a picture of it", said again |
| 1:09.3 | 1:11.0 | Pause |

**To record:** the prompt on screen, the finished table.

## edit.json, for scripts/edit.py

```json
{
  "source": "raw.mp4",
  "output": "final.mp4",
  "words": "raw.json",
  "keep": [[31.2, 35.0], [12.4, 16.1], [64.0, 69.3]],
  "hook": {"text": "Scribble in,\nExcel out", "until": 3.8},
  "inserts": [
    {"file": "table.png", "at": 1.6, "for": 2.2, "mode": "top"},
    {"file": "prompt.mp4", "at": 8.0, "for": 3.0, "mode": "full"},
    {"graphic": {"kind": "word", "word": "LIST"}, "at": 11.4, "for": 1.3}
  ],
  "brand": {"ink": "#14213d", "accent": "#ffb703"}
}
```

| Field | Meaning |
|---|---|
| `source` | The original. It is never changed |
| `keep` | Pieces of the original in seconds, in the order they will play |
| `words` | The JSON that `transcribe.py` wrote for the original. Leave it out for no captions |
| `hook.until` | Second of the final video when the hook text leaves. `hook.y` moves it, default 330 |
| `inserts.at`, `for` | Start and length, in seconds of the final video |
| `inserts.mode` | `full` covers the screen, `top` puts it above the speaker and moves the captions to the seam, `card` floats it at the top. Default `full` for a file, `card` for a graphic |
| `inserts.graphic` | A drawn card instead of `file`. See below |
| `inserts.effect` | An animated effect instead of `file`. See `references/effects.md` |
| `closer` | From 1 to 1.25. Crops in and lifts a face that sits low in the frame. Default 1 |
| `brand` | `ink` is the background of the graphics, `accent` the colour that stands out |
| `face_y` | In `top` mode, which part of the frame goes in the lower half, counted from the top. Default 300 |
| `look` | Colours of the whole picture: `warm`, `cool`, `bright`, `contrast`, `mono` |
| `caption_style`, `caption_changes` | Fonts of the captions. See `references/effects.md` |
| `caption_y` | Middle of the captions. Default 1400 |
| `font` | Path to a bold font file, if you do not want the one that comes with the skill |

### Graphics, when the animated effects are not installed

| `kind` | Fields | Best `mode` |
|---|---|---|
| `steps` | `title`, `items` with 3 to 5 lines. Give each line `text` and `at`, the second its word is said, and it appears then | `top` |
| `number` | `number`, and what it counts in `title` | `card` or `full` |
| `compare` | `title`, `sides` with 2 of `label` and `text` | `top` |
| `word` | `word`: the one to comment, or the name of a tool | `card` |

```json
{"graphic": {"kind": "steps", "title": "From photo to table", "items": [
  {"text": "Take a photo", "at": 4.2},
  {"text": "Ask for a table", "at": 6.0},
  {"text": "Check the flags", "at": 7.9}
]}, "at": 4.2, "for": 5.6, "mode": "top"}
```

Start a `steps` graphic on its first line, so the title is never alone. A `card` sits from pixel 200 down, so if the head is high in the frame use `top`.

Paths count from the folder of `edit.json`. Fix a wrong word by correcting it in the `words` file.
