---
name: prompt-builder
description: Builds a strong prompt for content work with the RICEQ method (Role, Instructions, Context, Example, Questions), or improves one that gives weak answers. Use when someone asks for a prompt for a post, script, image idea or article, says the AI gives generic or wrong answers, wants to turn a repeated task into a reusable prompt, or mentions RICEQ.
license: MIT
metadata:
  author: Andreas Karavanas
  version: "1.0.0"
---

# Prompt builder

A prompt fails mostly because of what it leaves out. RICEQ is a list of the 5 things to put in.

## The 5 parts

| | Part | The question it answers |
|---|---|---|
| R | Role | Who should answer, with what experience? |
| I | Instructions | What exactly should come out, in what form and length? |
| C | Context | What does it need to know about you, the reader and the situation? |
| E | Example | What does a good one look like? |
| Q | Questions | What should it ask you before it starts? |

RICEQ is the structure you think with. The finished prompt reads as normal sentences, without the letters or labels.

## Way 1. You know what you want

1. Ask for the task in one sentence and what they will do with the answer.
2. Ask only for the missing parts, one at a time. Context is usually the thin one.
3. Ask for a real example of a good result. If there is none, leave the part out and say that adding one later will help more than any other change.
4. Write the prompt.
5. Close the instructions with: "If anything is unclear, ask me before you write." Any long material to work on goes after it.

## Way 2. RICEQ in reverse

For when you do not know what a good prompt needs. Paste this:

```
You are [role with real experience]. I want to [task].

Before you write anything, ask me one question at a time until you know everything an expert would want to know. Wait for my answer each time.

When you have enough, write the full prompt I should have given you, and then do the task.
```

Keep the prompt it writes. Next time you start from there.

## Repair a weak prompt

| What comes back | Usually missing |
|---|---|
| Could be for anyone | Context: who you are, who reads it |
| Right topic, wrong shape | Instructions: format, length, what to leave out |
| Correct but does not sound like you | Example |
| Invents details | Questions, and "if something is missing, tell me" |
| Starts well, drifts | Too many tasks. Split into steps and check each one |

Show the old prompt, what was missing, and the new one.

## Example

Before:

```
Write an Instagram post about our new breakfast.
```

What the person answered when asked: it is a small hotel, breakfast is now served until 1 p.m., guests kept missing it after late flights, there is a photo of the terrace, and they want people to book direct.

After:

```
You have written social media for small hotels for 10 years. Write the caption for one Instagram post.

Breakfast is now served until 1 p.m., because guests who landed late kept missing it. The photo shows the terrace with a set table. The post is for people planning a weekend trip, and I want them to book on our site.

Up to 80 words. Start with the late landing. One request at the end. No hashtags and no words like "indulge" or "experience".

Here is a caption of ours I liked, for the tone:
[paste it]

If anything is unclear, ask me before you write.
```

## Check before you deliver

- Could a new colleague do the task from this prompt alone?
- Is every fact in it from the person? Mark gaps with [brackets].
- Is there private data? Suggest what to replace.
- If the person will use it every week, suggest saving it as a skill or a project instruction.
