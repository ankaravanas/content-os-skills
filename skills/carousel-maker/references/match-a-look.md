# Match a look

For someone who wants the next carousel to look like the ones they already have, or like one they saw and liked.

## 1. Get the pictures

- Ask for the images themselves: saved slides or screenshots, best 1 or 2 whole carousels. Put them in one folder. A link alone is often not enough, so try it once and then ask for screenshots.
- Cut away anything around the slide, such as the phone's bars.
- Several posts that differ? Find what stays the same in most of them. If there are 2 clear looks, show both and ask which one to keep.

## 2. Read the look

Open every picture at full size and write down, with numbers taken from a 1080 wide slide:

| Look at | Write down |
|---|---|
| **Page** | Size, background, margins, how much stays empty |
| **Titles** | Capitals or not, weight, size, line height, left or centred, where they start |
| **Text** | Size, weight, colour, width of the column, space under the title |
| **Pictures** | Shape, size, place, frame, whether they touch the edge |
| **Lists** | Icons, numbers or ticks, the shape behind them, space between lines |
| **Boxes** | Colour, corners, lines between sentences, centred or not |
| **Every slide** | Logo, name, page number: where, how large, on which slides |
| **The order** | What the cover has, what is on the last slide |

Take the colours from the pixels of the picture, not by eye. Ask for the name of the font, or use the closest one: Manrope for clean letters, Sofia Sans Extra Condensed for tall ones, Literata for serif ones. A free font that is closer, such as one from Google Fonts, can go in the look's folder: say which one you downloaded.

## 3. Whose is it?

- **Their own:** copy everything, as closely as you can. Fix only what stops people from reading, such as text over a photo, and say what you fixed.
- **Somebody else's:** copy how it is built: the layout, sizes, spacing, rhythm and type of picture. The colours, logo, name, photos, drawings and words are theirs, never the other person's. If they want the same colours too, tell them once that the 2 accounts will look alike.

## 4. Build it

Make a folder `carousel-look` next to their other files:

```
carousel-look/
  look.css      the design
  brand.json    {"style": "clean", "size": "4:5", "lang": "en", "ink": "#14213d", "accent": "#ffb703", "logo": "logo.png", "name": "...", "line": "..."}
  look.md       the table from step 2 in words, and what each type of slide is used for
  logo.png, fonts and icons
```

In `slides.json` write `"look": "carousel-look"` and leave out `style`, `size` and `brand`.

`style` in `brand.json` is only the start: choose the ready style that is closest, and `look.css` changes the rest. Read `scripts/slides.css` first. These are the parts:

| Part | What it is |
|---|---|
| `.slide` | One slide. `--pad` margins, `--bg` background, `--fg` text, `--soft` lighter text, `--panel` boxes, `--mark` highlight |
| `.is-cover`, `.is-text`, `.is-list`, `.is-number`, `.is-compare`, `.is-copy`, `.is-close` | The type of the slide |
| `.title`, `.text`, `.big` | Title, text, large number |
| `.pic`, `.pic img` | The frame of the picture and the picture |
| `.items`, `.item`, `.item i` | The list, one line, its icon or number |
| `.copy`, `.copy p`, `.side` | The boxes |
| `.foot`, `.who`, `.page` | Bottom line, logo with name, page number |

Start every rule with `.slide`, so that it wins: `.slide .title { text-transform: uppercase; }`. Multiply sizes by the scales, so long text still fits: `font-size: calc(84px * var(--t))` for titles, `var(--k)` for the rest, `var(--n)` for the large number. For example, a round photo at the bottom right:

```css
.slide .pic { flex: none; width: 600px; height: 600px; min-height: 0; border-radius: 50%; margin: auto 0 0 auto; }
```

They use icons? Draw simple ones as SVG files with the same line and colour, and put them in the list items.

## 5. Compare

```
python3 scripts/render.py slides.json --compare=older-posts
```

`compare.png` has the older posts on top and the new ones below. Look at it and list the 3 largest differences. Fix them and run again until what is left is only the topic. Then look at each slide at full size.

## 6. Keep it

Tell them the look is saved in `carousel-look` and that the next time they only need to say the topic. Say which parts are not the same, such as the font.
