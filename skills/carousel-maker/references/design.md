# slides.json

```json
{
  "style": "clean",
  "size": "4:5",
  "lang": "en",
  "output": "slides",
  "brand": {
    "ink": "#14213d",
    "accent": "#ffb703",
    "logo": "logo.png",
    "name": "Corner Cafe",
    "line": "Coffee and small plates"
  },
  "slides": [
    {"type": "cover", "title": "Turn a pile of invoices into ==one clean table==", "image": "pile.jpg"},
    {"type": "text", "title": "Put all the PDFs in one chat", "text": "Upload them **together**, so you get one table for the whole month.", "image": "upload.png", "fit": "contain"},
    {"type": "list", "title": "Ask for these columns", "items": ["Supplier and date", "Invoice number", "Net, tax and total"]},
    {"type": "number", "number": "3", "title": "Check 3 numbers before you trust the rest", "text": "The biggest invoice, the smallest one and the grand total."},
    {"type": "compare", "title": "Ask it to flag what it can't read", "sides": [
      {"label": "Without that line", "text": "A guess that looks right"},
      {"label": "With it", "text": "An empty cell and the name of the file"}]},
    {"type": "copy", "title": "The full prompt, ready to copy", "lines": ["Make a table with supplier, date, invoice number, net, tax and total.", "One row per invoice. If a number is unclear, leave the cell empty and tell me which file."]},
    {"type": "close", "title": "Send this to whoever does your invoices"}
  ]
}
```

| Type | Use it for | Fields |
|---|---|---|
| `cover` | Slide 1 | `title`, `text`, `image` |
| `text` | One idea, with or without a picture | `title`, `text`, `image` |
| `list` | 3 to 5 things | `title`, `items`, `"numbered": false` for ticks. An item can be `{"text": "...", "icon": "clock.svg"}` |
| `number` | One number that matters | `number` up to 6 characters, `title`, `text` |
| `compare` | Before and after, this or that | `title`, 2 `sides` with `label` and `text` or `image` |
| `copy` | The slide to save: a prompt, all the steps | `title`, `lines` |
| `close` | The last slide | `title`, `text`, `image` |

| Field | Meaning |
|---|---|
| `size` | `4:5` for Instagram and LinkedIn, `3:4`, `1:1`, `9:16` for stories |
| `lang` | Language code of the text, so lines break correctly |
| `ink` | Dark colour: titles and dark slides |
| `accent` | Second colour: highlights and panels. A bright or light one works best |
| `logo` | PNG, JPG or WebP. An SVG works only if it does not load another file |
| `font`, `title_font` in `brand` | Their own font files, TTF. The second is only for titles and large numbers |
| `look` | A saved look, such as `"carousel-look"`. See `match-a-look.md` |
| `fit` | `contain` shows the whole picture, for screens. Without it the picture fills its frame |
| `focus` | Which part of a photo to keep, such as `"50% 20%"` for a face near the top |
| `caption` | A few words on the picture |

`**words**` makes them stronger. `==words==` highlights them: once in a title, on 1 to 3 words. Paths count from the folder of `slides.json`.

The text shrinks to fit its slide. When the script says a slide has too much text, cut words.
