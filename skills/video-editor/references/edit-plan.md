# Edit plan and edit.json

## The plan, for any editor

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
    {"file": "prompt.mp4", "at": 8.0, "for": 3.0, "mode": "full"}
  ]
}
```

| Field | Meaning |
|---|---|
| `source` | The original. It is never changed |
| `keep` | Pieces of the original in seconds, in the order they will play |
| `words` | The JSON that `transcribe.py` wrote for the original. Leave it out for no captions |
| `hook.until` | Second of the final video when the hook text leaves |
| `inserts.at`, `for` | Start and length, in seconds of the final video |
| `inserts.mode` | `full` covers the screen, `top` puts it above the speaker, `card` floats it at the top |
| `face_y` | In `top` mode, which part of the frame goes in the lower half, counted from the top. Default 300 |
| `caption_y` | Middle of the captions. Default 1400 |
| `font` | Path to a bold font file, if you do not want the system one |

Paths count from the folder of `edit.json`. Fix a wrong word by correcting it in the `words` file.
