# Agent Money Map

An interactive map that shows what an AI tool can and can't do with a business account at Mercury.

**[Try it live](https://tonii-commits.github.io/agent-money-map/)**

This is an unofficial sample I made for a job application. Mercury didn't make or approve it. The product facts come from Mercury's public docs, read on December 23, 2026.

![The machine](img/machine.webp)

## The idea

In October 2026, JPMorgan Chase said outside AI agents couldn't act in customer accounts. Two days later, Mercury let AI tools prepare payments that a person approves.

I think buyers want to know what the AI can't do before they care what it can do. So I built a ball machine that shows where each request stops, and the message I'd test first is: *Your AI can prepare the payment. Only you can send it.*

## What's on the page

- A 3D ball machine with six requests, permissions you can switch on and off, and a fake invoice that fools the AI
- A gate that only opens when you press the button
- Who I'd talk to first, and what I'd be careful with
- Answers for the sales team
- How I'd measure it, and what I don't know yet

## A decision worth pointing out

Approval protects money, but it doesn't protect data. An AI that can look at an account can also see vendor bank details. The page says so instead of hiding it.

## How it's built

- `rules.js` decides where each request goes. It has no page code, so every rule is tested.
- `index.html` is the page, and rolls the ball.
- `scene/` builds and renders the 3D machine in Blender.

Open `index.html` to run it. Run the tests with `node --test`.

Built with Claude Code.

Typeface: Instrument Sans, under the SIL Open Font License (`fonts/OFL.txt`).
