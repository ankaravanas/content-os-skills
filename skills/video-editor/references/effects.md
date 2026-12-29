# Animated effects

Each one is an insert in `edit.json`. Give it `effect`, `at` and `for`, in seconds of the final video, and its own fields.

```json
{"effect": "checklist", "at": 5.7, "for": 2.4, "items": [
  {"text": "Products", "at": 5.8}, {"text": "Sizes", "at": 6.3}, {"text": "Prices", "at": 6.8}
], "seal": {"icon": "star", "text": "Done", "at": 7.2}}
```

## Pick by what is being said

| They say | `effect` | Fields | Good length |
|---|---|---|---|
| The one word that matters | `word`, with a jump closer | `text` | 1 to 1.6 |
| A new part or step starts | `title` | `text`, `number` | 2 to 4 |
| 2 or 3 things in a row | `checklist` | `items`, `seal` with `icon` and `text` | 2 to 4 |
| A conversation, a customer asks | `chat` | `title`, `icon`, up to 5 `messages` with `from` (`me` or `them`) and `text` | 2.5 to 5 |
| Messages or orders keep coming | `notifications` | up to 3 `items` with `icon`, `title`, `text`, `time` | 2 to 3 |
| Comment this word | `comment` | `name`, `text`, `reply`, `message` that comes back | 2.5 to 4 |
| It asks, you approve | `approve` | `icon`, `title`, `text`, `button`, `done`, `then` for the tap | 2.5 to 4 |
| A number | `number` | `to`, `text`, `from`, `before`, `after`, `thousands`, `point` | 2 to 3 |
| 2 to 4 tools or topics | `tiles` | `items` with `icon` or `image`, and `text`. `cross: true` strikes one out at `then` | 2 to 3 |
| The old way and the new way | `versus` | `before` and `after`, each with `label` and `text`, `then` for the switch | 2.5 to 4 |
| Look at this part of the screen | `screen` | `image`, `mark` as left, top, width, height in %, `then` for the mark | 2.5 to 4 |
| A screen people must read | `corner`, the person stays in a circle | `image`, `text` | 3 to 6 |
| One short word as a statement | `behind` the head | `text` of 3 to 5 letters, `colour` | 1.5 to 2.5 |
| The big moment | `cutout`, the person on paper shapes | `text` | 1.2 to 2.5 |
| A new world for each thing | `backdrop` behind the person | up to 4 `items` with `text`, `icon` or `image`, and `colour` or `background` photo | 1.3 to 4 |
| Everything connects to me | `orbit` around the person | 3 to 6 `items` with `icon` or `image` | 2.5 to 4 |
| Like a magazine | `cover`, the title goes behind the head | `text` of 4 to 10 letters, `date`, up to 3 `items` with `text`, `colour` | 2 to 4 |
| A short line that must hit | `kinetic`, big words behind the person | up to 6 `items` with `text`, `at`, `style`, `colour` | 1.5 to 4 |
| Look at these, and I keep talking | `split`, the person in the lower half | 1 to 3 `items` with `image` or `icon`, and `text`. `text` for a title | 2.5 to 5 |
| It cuts, it edits | `timeline` of an editor, the bad parts leave at `then` | `text` | 2.5 to 4 |
| The plan, the scenes, the steps of a video | `storyboard` | `title`, up to 6 `items` with `text`, and `image` if you have one | 2.5 to 4 |
| An app, a post, a video | `phone`, the video plays inside it | up to 4 `items` with `icon` and `text` | 3 to 5 |

Every line in `items` and `messages`, and the `seal`, can have its own `at`: the second its word is said. Without it they come one after the other.

**Icons:** `check`, `cross`, `spark`, `chat`, `bell`, `mail`, `cart`, `calendar`, `clock`, `user`, `heart`, `file`, `search`, `bolt`, `send`, `star`, `camera`, `chart`, `euro`, `dollar`, `shield`, `store`, `phone`, `idea`. For an app or a brand use `image` with its real logo.

**Videos inside the effects.** In the `items` of `orbit`, `split`, `tiles` and `storyboard`, `image` can be a vertical video, such as `"image": "reel1.mp4"`. It plays without sound.

**Colours of the effects** come from `brand`. `y` moves most effects up or down, in pixels from the top.

## Colours of the picture

`look` changes the picture itself: `warm`, `cool`, `bright`, `contrast` or `mono`. For the whole video write `"look": "warm"` next to `source`. For a part of it, or to show the change, use an insert. It can run together with any other effect.

```json
{"effect": "look", "style": "warm", "at": 11.5, "for": 8.5, "wipe": 0.6}
```

`wipe` is how many seconds the new colour takes to slide in from the left. Leave it out for a straight change.

## Fonts of the captions

`caption_style` next to `source` is `clean`, `condensed`, `elegant`, `hand` or `none`. To change it for a few words:

```json
"caption_changes": [{"style": "elegant", "at": 16.0, "for": 0.7}, {"style": "none", "at": 0, "for": 4}]
```

If someone asks to see options, make one still frame of each style and let them choose. `kinetic` words take the same names in `style`. A font of their own goes in `font`.

## Rules that make it look edited by a person

1. The effect lands on the word that names it, never before.
2. One main effect at a time, about every 3 to 5 seconds. Let the face alone in between.
3. Use 4 to 6 different effects in a 30 second video. Keep `cover`, `cutout`, `backdrop`, `kinetic` and `phone` for 1 or 2 big moments.
4. The words on the effect are fewer than the words they say.
5. Numbers, messages and names are real, or clearly an example that promises nothing. Never show a customer's private message.

## Place

Most effects sit under the chin, from pixel 1000 down, and the captions move below them by themselves.

- Look at one frame first. If the chin is lower than the middle of the picture, set `"closer": 1.15` in `edit.json`, or up to 1.25. It crops from the top and the sides, so the face goes up.
- `face` is the middle of the face as part of the width and height, after `closer`. Default `[0.5, 0.36]`. `word` and `corner` use it.
- `title`, `behind`, `cover`, `kinetic`, `split`, `phone` and `corner` need the place of the hook, so start them after it leaves.

## Check the cut out person

`cutout`, `backdrop`, `behind`, `cover`, `kinetic` and `orbit` cut the person out of the room. The title of `cover` should lose only its lower part behind the hair. If it hides more, make `y` smaller. Look at the hair, the hands and the chair. If a piece of the room stays, start the effect on a calmer moment or use another one. A plain wall and good light help most.
