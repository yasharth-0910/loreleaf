<p align="center"><a href="https://yasharth-0910.github.io/loreleaf/"><img src="assets/covers.png" alt="Two course covers made by Loreleaf: Docker as a container ship, and the library mitt as an old telephone switchboard" width="760"></a></p>

# Loreleaf

**Every subject deserves its own book.**

You built it with AI. Can you explain it? Loreleaf is a skill for coding agents that teaches you anything: the repo you're in, an open source library, Docker, a paper, a PDF, an exam. It reads the real sources, writes you an illustrated course, and quizzes you until it sticks.

**[Open two finished courses](https://yasharth-0910.github.io/loreleaf/)**, or read the PDFs: [Docker](docs/docker/Docker-guide.pdf), [mitt](docs/mitt/mitt-guide.pdf)

<p align="center"><img src="assets/demo.gif" alt="A lesson in use: guess, step through a bug, answer a question, and see the lamps light up" width="760"></p>

## Install

**Claude Code**

```
/plugin marketplace add yasharth-0910/loreleaf
/plugin install loreleaf@loreleaf
```

**Other agents** (Codex, Cursor, Gemini CLI and any other that reads Agent Skills)

```bash
npx skills add yasharth-0910/loreleaf
```

You need Python 3.9 or newer. The PDFs also need Chrome, Chromium or Edge. There's nothing else to install.

## Use it

Just say what you want to learn:

```
teach me this repo
teach me Docker from zero
I have an exam on operating systems on Friday, here's the syllabus
explain PR 42 like I'm new here
quiz me
mock interview me on this project
what's new since last time?
```

The first request makes a plan, a theme and the first few lessons. That's a lot of work for an agent, so it takes a while and uses a fair number of tokens. Ask for "just one lesson" if you want a taste. Say "next" when you're ready for more.

## What you get

| | |
|---|---|
| **An interactive page** | Guess first, step through what happens, solve, answer, tap any word for its meaning. One HTML file that works on a phone too |
| **A PDF guide** | For reading away from the screen, with space to write and answers at the back |
| **A cheat sheet** | For the night before |
| **Reviews that come back** | What you missed returns tomorrow. What you know returns later and later |

They all live in `~/loreleaf/<name>/` as plain text files you can read and edit.

## What makes it different

**Every course has its own world.** Docker is a harbour where each lesson is a container loaded onto a ship. mitt, a tiny event library, is a telephone switchboard. The story comes from the subject, and the picture fills in as you learn. Loreleaf won't build a course that looks like one you already have.

**It can't make up your code.** Excerpts are copied from the real files, and the build compares them again. If one differs, it stops.

**It refuses thin lessons.** Each lesson needs a guess, an everyday picture and where that picture breaks, drawings, a worked example, an exercise, a common mistake, enough questions and a recap. If one is missing, it doesn't build.

**It teaches the why.** For a repo it reads the history too: the bug that took two tries, the option that was thrown out, what a reviewer objected to.

## Your data

- Loreleaf has no servers, no account and no telemetry.
- To teach you something new, your agent looks it up on the web: official docs, papers, the project's own site. The course has a Sources page that lists what it used.
- Your agent reads your files to teach you, so they go to whichever AI model it already uses, like everything else you do with it.
- It skips `.env` files, keys, and folders named `private` or `secrets`. It never commits, pushes or posts.
- Courses are kept outside your repos, so your notes can't end up in a commit.

## Run the tool yourself

The agent does this for you, but it's one plain Python file:

```bash
T=skills/loreleaf/scripts/learn.py
python3 $T init ~/loreleaf/redis --name Redis --type tool
python3 $T scan ~/loreleaf/redis --src ~/code/redis   # what to read, and what changed since last time
python3 $T build ~/loreleaf/redis --pdf               # check everything, write the page and the PDFs
python3 $T due ~/loreleaf/redis                       # what to review today
python3 $T status ~/loreleaf/redis                    # progress, weak spots, gaps
```

If the PDFs can't find your browser, set `LORELEAF_CHROME` to its path.

## Good to know

- This is an early version. The two example courses are the start of longer ones: Docker has 1 of 8 lessons written, mitt 2 of 5.
- An AI writes the lessons. The checks catch wrong code and missing parts, not every wrong sentence. If something looks off, ask your agent where it comes from.
- Quality depends on the model you use. Theme drawings need a strong one.

Found a mistake, or made a course you're proud of? [Open an issue](https://github.com/yasharth-0910/loreleaf/issues).

## Licence

MIT. The bundled fonts have their own open licences (SIL Open Font License, and Apache 2.0 for Special Elite), see [the full texts](skills/loreleaf/assets/fonts/LICENSES.txt). The mitt example quotes code by Jason Miller, also MIT.
