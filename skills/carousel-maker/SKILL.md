---
name: carousel-maker
description: Writes and designs carousels for Instagram and LinkedIn, from the story to finished PNG slides or a PDF, in the look of their older posts, of a carousel they like, or in 1 of 3 ready styles, with their own colours, logo and photos. Use when someone asks for a carousel, slides for a post, a swipe post a LinkedIn document post, or a new one that looks like a carousel they already have or like.
license: MIT
compatibility: The text works anywhere. Making the images needs an app that can run commands on your computer, such as Claude Code, with Python 3.9 or newer and Chrome, Edge, Brave or Chromium. It installs nothing.
metadata:
  author: Andreas Karavanas
  version: "1.4.0"
---

# Carousel maker

Write the story in 4 sentences first. If it holds there, it will hold in 8 slides.

For templates and worked examples read `references/examples.md`. If there is a `brand-voice.md`, read it first and write in that voice.

## Step 1. The story in 4 sentences

1. Who is this person and what do they want?
2. What gets in the way?
3. What do they do, step by step?
4. What do they have at the end?

Show these to the person before the slides if the topic is new to you.

## Step 2. Pick the recipe

| Recipe | Slides |
|---|---|
| **Tool** | Cover with the result, why it matters, 3 to 5 steps with a real screen each, the result, close |
| **Save it** | Cover with the number, one item per slide, one slide with all of them together, close |
| **Proof** | Cover with the result, where it started, what changed, the evidence, how to do the same, close |
| **Position** | Cover with the statement, the reason, 3 arguments with examples, what to do about it, close |

Up to 10 slides, with at least 4 that teach or show something.

## Step 3. Write the cover

If a hook is already chosen, build the cover on it. Otherwise give 3 titles. Each is one full sentence with a verb and carries the whole message alone. No small label above it.

Test with a stranger: seeing only the cover, do they know what it is about and what they get?

Say what the image is: the finished result, a number with a picture, a big statement, or one calm photo.

## Step 4. Write the slides

- **Slide 2 is a second cover.** Many people will see it first, so it must work without slide 1.
- One idea per slide: a title of up to 9 words, then up to 25 words.
- The slide made to be saved may be longer.
- The title is what they read first and it says the whole point.
- A list has 3 items or more.
- After the problem, one line leads to the solution.
- If you name an app, its logo or a real screen goes on the slide.
- One slide is made to be saved: all the steps or the full prompt in one place.
- The last slide has one request.

Do not write "swipe" or "see slide 5". A good slide leaves a question that the next one answers.

## Step 5. Design it

Show the slides as a table (slide, title, text, what it shows) before you design, unless they asked for finished images at once. If you cannot run commands, stop at the table and say which photo or screen goes on each slide.

**Get the brand.** Look in their folder and ask only for what is missing: logo, 2 colours, name and one line under it. If they give a website or an older post, take the colours from there. With no brand, choose a dark and a bright colour that suit the topic and say which.

**Get real pictures.** Their photos, screens and results come first. Look at every picture before you use it and check that it shows what the slide says. With no picture, use a slide type that works with words only. Never draw a fake screen, client or result.

**Pick the look.** Take the first line that fits:

1. **There is a `carousel-look` folder.** Use it and ask nothing about design.
2. **They already post carousels,** or show one they like. Follow `references/match-a-look.md`. It copies the look and saves it for every next carousel. If they post already and sent no example, ask once for 1 or 2 of their best.
3. **Nothing yet.** Choose 1 of the 3 ready styles:

| Style | Looks like | Good for |
|---|---|---|
| `clean` | White, one brand colour, rounded photos | Health, services, software, how-to |
| `bold` | Full colour, very large letters | Opinions, tips, few or no photos |
| `editorial` | Magazine page, photo on top, serif titles | Food, fashion, travel, stories, portraits |

Not sure? Run it with `--styles` and let them choose from the picture.

**Make it.** Write `slides.json` as described in `references/design.md`, then:

```
python3 scripts/render.py slides.json
```

It writes one PNG per slide and `overview.png`. Add `--pdf` for LinkedIn. On Windows the command may be `python` or `py`.

**Look at the overview, then at every slide,** and fix what you see: a crop that cuts the subject, a title that breaks badly, 2 slides in a row that look the same, text that shrank. Run it again until nothing is left to fix. Use at least 3 different slide types in one carousel.

## What to deliver

1. The images, and the folder they are in.
2. The table of slides, and 2 other cover titles they could use.
3. What they must confirm: facts, permissions, photos to replace.
4. The caption, if asked.

## Check before you deliver

- Read only the titles, in order. Do they tell the story?
- Take out any slide. If nothing is lost, leave it out.
- Is every screen and photo real, and allowed to be public? Mark the ones to capture.
- Did you look at every finished slide at full size? Can you read the smallest text on a phone?
- Matching a look? Put the new slides next to the older ones in `compare.png`. Would a follower notice a difference?
- Is there a price or version number that will be old in a month? Remove it.
