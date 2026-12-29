<p align="center"><img src="assets/hero.png" alt="Turn a rough idea into finished content. 15 free skills for Claude and ChatGPT." width="100%"></p>

<p align="center">
  <a href="https://github.com/ankaravanas/content-os-skills/releases/latest/download/all-skills.zip"><b>Download all 15</b></a> &nbsp;·&nbsp;
  <a href="#install"><b>Install</b></a> &nbsp;·&nbsp;
  <a href="#pick-a-skill"><b>Pick a skill</b></a> &nbsp;·&nbsp;
  <a href="https://github.com/ankaravanas/content-os-skills/issues/new/choose"><b>Suggest one</b></a>
</p>

<p align="center">
  <a href="https://github.com/ankaravanas/content-os-skills/releases/latest"><img src="https://img.shields.io/github/v/release/ankaravanas/content-os-skills?color=ff7a59" alt="Latest release"></a>
  <a href="https://github.com/ankaravanas/content-os-skills/actions/workflows/validate.yml"><img src="https://github.com/ankaravanas/content-os-skills/actions/workflows/validate.yml/badge.svg" alt="Validate"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-0b1230" alt="MIT license"></a>
</p>

# Content OS Skills

You ask in your own words. The skill brings the method: which questions to ask, how to open, what to show, what to cut and how to check it.

They are text files, with no API key. Two of them come with scripts that run on your own computer: `carousel-maker` designs the slides and `video-editor` cuts the video. Your AI app reads what you give it, as always.

## See what comes back

The idea, typed as it came: *"I take a photo of my handwritten supplier list, give it to ChatGPT, and get a clean Excel table. It flagged 2 items I had scribbled."*

<img src="assets/results.png" alt="From one cafe owner's idea: 3 hooks, a timed reel script, carousel slides and a LinkedIn post." width="100%">

<details>
<summary><b>Read the full reel script it wrote</b></summary>

#### Hooks

| | Spoken | On screen |
|---|---|---|
| ⭐ | This scribble is now a clean Excel table. I didn't type a single row. | Scribble in, Excel out |
| | If only you can read your supplier list, try this before your next order. | Can anyone else read your handwriting? |
| | Still typing your handwritten supplier list into Excel? Take a photo instead. | Paper to Excel with ChatGPT |

#### Script

| Sec | Said | On screen |
|---|---|---|
| 0 | This scribble is now a clean Excel table. I didn't type a single row. | Paper list in your hand, then cut to the table by second 3 |
| 5 | I run a small cafe, and this is my real supplier list. You can do this with yours. | You at the counter with the list |
| 11 | Step 1. Take a photo of the list, messy handwriting and all. | Phone taking the photo |
| 15 | Step 2. Give it to ChatGPT. Ask for a table with item, quantity and supplier. | Photo uploaded, first half of the prompt |
| 20 | But a wrong guess means a wrong order. So I added one line: flag anything you can't read. | "Flag anything you can't read", highlighted |
| 27 | And it flagged two items. Fair enough, I really had scribbled those. | Zoom on the 2 flags, then the same 2 scribbles on paper |
| 32 | So I fix those two, check the quantities, and my list is ready. | You correct the 2 cells, then the full table |
| 37 | Comment LIST and I'll send you the prompt. | The word LIST, large |

#### Shot list

1. Close-up of the handwritten list in your hand
2. You at the counter, holding the list
3. Your phone taking the photo
4. Screen recording: upload the photo and enter the prompt
5. Screen recording: the table, with a slow zoom on the 2 flags
6. Close-up of the same 2 scribbles on paper
7. Screen recording: you fix the 2 cells, then show the full table
8. You to camera for the last line

</details>

## Try one now

1. Download [**reel-script.zip**](https://github.com/ankaravanas/content-os-skills/releases/latest/download/reel-script.zip).
2. Add it to your AI ([how to](#install)).
3. Write: *"Write a reel script about..."* and your idea.

## Pick a skill

### Start

| Skill | What you get | Try saying |
|---|---|---|
| [start-here](skills/start-here) | One clear brief and the right format for your idea | "I have an idea and don't know what to make" |
| [brand-voice](skills/brand-voice) | A `brand-voice.md` built from texts you wrote | "Learn how I write from these emails" |

### Write

| Skill | What you get | Try saying |
|---|---|---|
| [hook-writer](skills/hook-writer) | 3 opening lines from 3 of the 23 templates, with on-screen text and first shot | "Give me hooks for this video" |
| [reel-script](skills/reel-script) | Hooks, timed script, shot list | "Write a reel script about..." |
| [caption-writer](skills/caption-writer) | A caption that is useful on its own | "Write the caption" |
| [linkedin-post](skills/linkedin-post) | A post from something that really happened, on one of 14 templates | "Turn this into a LinkedIn post" |
| [newsletter-writer](skills/newsletter-writer) | 3 subjects, 3 previews, a short body | "Email my list about this article" |
| [blog-article](skills/blog-article) | An article someone can follow, with the SEO done | "Write a guide from these notes" |
| [youtube-script](skills/youtube-script) | An outline before the shoot, packaging after the edit | "Plan a YouTube video about..." |

### Design and video

| Skill | What you get | Try saying |
|---|---|---|
| [carousel-maker](skills/carousel-maker) | Finished slides as images, with your colours, logo and photos, in 3 styles or in the look of your older posts | "Make a carousel that looks like my last one" |
| [video-editor](skills/video-editor) | Raw footage turned into a finished reel, with word by word captions and 22 animated effects, or an exact plan for CapCut | "Edit this video into a reel" |

### Check

| Skill | What you get | Try saying |
|---|---|---|
| [human-writing](skills/human-writing) | The same text without the AI patterns | "This sounds like AI" |
| [content-qa](skills/content-qa) | A grade from A to F with evidence | "Is this ready to publish?" |

### Get more out of it

| Skill | What you get | Try saying |
|---|---|---|
| [repurpose](skills/repurpose) | One finished piece turned into 3 or 4 others: a video into a carousel, an article, a post | "What else can I make from this?" |
| [post-breakdown](skills/post-breakdown) | Why someone else's post did well, and your own version of it | "Why did this go viral?" |

## Install

### Claude, web or desktop

1. Turn on code execution in **Settings > Capabilities**. Claude asks for it before it can open any skill, even one with only text.
2. Download the ZIP of the skill you want from the [latest release](https://github.com/ankaravanas/content-os-skills/releases/latest).
3. Open [claude.ai/plugins](https://claude.ai/plugins), choose **Add**, then **Upload plugin**, and pick the ZIP. If your sidebar shows **Customize**, use **Skills > + > Create skill > Upload a skill**.

Want them all? Upload `content-os-plugin.zip`, 1 file with all 15. `all-skills.zip` holds the 15 separate ZIPs, if you prefer to choose. If Safari unpacks a download into a folder, right-click the folder and choose **Compress**.

[Claude's own guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude) has the current steps.

### Claude Code

All 15 at once:

```
/plugin marketplace add ankaravanas/content-os-skills
/plugin install content-os@content-os-skills
```

You can then call one by name, for example `/content-os:hook-writer`.

### Codex

Write: *"Install all the skills from https://github.com/ankaravanas/content-os-skills"*. This is the way to go for `video-editor` if you use ChatGPT, because the video is made on your computer.

### ChatGPT

Skills work on ChatGPT Business, Enterprise, Healthcare and Edu. Open **Plugins > Skills > Add > Upload from your computer** and pick the ZIP ([OpenAI's guide](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)). On any other plan, use the next option.

### Any other AI

Open the skill's `SKILL.md`, copy it, and paste it at the start of the chat. If the folder has `references/examples.md`, paste that too.

## From idea to finished post

<img src="assets/steps.png" alt="Seven steps: start-here, hook-writer, a format skill, video-editor, human-writing, content-qa, repurpose." width="100%">

Run `brand-voice` once at the beginning. The writing skills look for the file it makes. Each skill also works alone.

### What carousel-maker needs

To make the images it needs an app that runs commands on your computer, such as Claude Code or Codex, with Python 3.9 or newer and Chrome, Edge, Brave or Chromium. There is nothing else to install. Anywhere else you get the text of every slide and what it shows.

### What video-editor puts on your video

You talk to the camera. It cuts the pauses and the repeated takes, writes the captions, and adds an effect on the word that needs it, in your colours:

| Under your face | Around you | Your whole screen |
|---|---|---|
| A chat that writes itself | A magazine cover, with the title behind your head | Warmer, cooler or black and white colours |
| The plan of the video, scene by scene | You, cut out of the room like a sticker | Your video inside a phone |
| Notifications that drop in | A new background that opens behind you | A screenshot, with you in a circle |
| A number that counts up | A giant word behind your head | One huge word, with a jump closer |
| A checklist that ticks as you speak | Your logos or videos circling around you | Your videos above, you below |
| Before and after, with the old way crossed out | | |

There are 22 in total, 4 caption fonts and 5 colour looks. [See them all](skills/video-editor/references/effects.md). You do not choose them one by one: say "edit this into a reel" and it picks them from what you say. Then ask for changes in your own words.

### The first time with video-editor

It makes the finished video file in Claude with code execution on, in Claude Code and in Codex. The first time, it installs what it needs. On your own computer it asks first:

| Tool | What it does |
|---|---|
| [ffmpeg](https://ffmpeg.org) | Cuts and joins the video |
| [Pillow](https://python-pillow.github.io) | Draws the captions, the hook text and the graphics |
| [Whisper](https://github.com/SYSTRAN/faster-whisper) | Writes what you say, with the time of every word |
| [HyperFrames](https://github.com/heygen-com/hyperframes), optional | Draws the animated effects, with its own small browser |
| [Robust Video Matting](https://github.com/PeterL1n/RobustVideoMatting), optional | Cuts you out of the room |

You only need [Python 3.10 or newer](https://www.python.org/downloads/). The rest takes a few minutes once, uses about 1 GB, or 1.5 GB with the effects, needs 2 GB free, and goes in one folder, `.content-os-skills` in your home folder. Delete it and everything is gone. If you skip the effects, you still get the cut, the captions and simple graphics.

Anywhere else, the skill gives you an exact edit plan to follow in CapCut or your own editor.

## Make them yours

Fork the repo, open a `SKILL.md` and change the rules to match how you work. Add your own examples in `references/examples.md`. That is the edit that changes the results most.

The skills ask for real facts, numbers and stories. Check what comes back before you publish it.

## Updates

Changes are in the [changelog](CHANGELOG.md). In Claude Code run `/plugin marketplace update content-os-skills`, then `claude plugin update content-os@content-os-skills` in your terminal. For uploaded ZIPs, download the new one and upload it again.

Found a weak spot? [Open an issue](https://github.com/ankaravanas/content-os-skills/issues/new/choose) with what you asked and what came back. To send a change, read [CONTRIBUTING.md](CONTRIBUTING.md).

## Who makes this

[Andreas Karavanas](https://andreaskaravanas.gr), founder of WEDOHYPE and co-founder of Liberators AI. These are public versions of the skills behind my own content.

[MIT license](LICENSE). Use them, change them, share them.

If they saved you a rewrite, a ⭐ helps the next person find them.
