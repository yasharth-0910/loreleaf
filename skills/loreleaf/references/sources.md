# Finding everything about a subject

Work down this list and stop when the lesson is covered. Record what you used in `coverage`.

| Source | Where | What it's good for | Watch out |
|---|---|---|---|
| Their notes | README, CLAUDE.md, AGENTS.md, `docs/`, bug files, decision logs | The why. Root causes, dead ends, numbers | Often says "unverified". Keep that |
| Spreadsheets | trackers, logs, plans | Decisions, timeline, glossary | `T sheets FILE`, then `--sheet NAME`. Status columns go stale |
| Git | `git log --author`, `git show`, `git blame`, diffs | What changed and in which order | Read-only commands |
| Code | the files their diffs touch, then callers and tests | How it really works | Copy with `T snip` |
| Tests and results | test files, eval JSON, CSVs, notebooks, figures | Proof, and numbers with their limits | Check which version made them |
| GitHub, live | PR text, review threads, issue discussion, CI | What the maintainers taught them. Review comments are the best lessons | `gh pr view N --comments` or a web page. Read only |
| Official docs | the project's site, the paper, the standard, library docs | Correct names, the general idea | Link it. Check the version |
| Past chats | past-chat search, if this session has it | Decisions and explanations that never reached the notes | Ask first. A suggestion made by an AI isn't a decision the user made |
| Old agent sessions | for Claude Code, `~/.claude/projects/<folder>/*.jsonl` | The prompts, what the agent did, what failed | Ask first. Huge, so pull user messages and final replies only |
| Uploads and slides | PDFs, decks, briefs, assignment sheets | What was asked for, how it was judged | Course material is for their study. Don't republish it |

## No repo

For a tool, topic, paper or exam, look in this order:

1. **What they already have:** uploads, notes, old quizzes, past chats. Start from what they know.
2. **The official source:** the tool's own docs, the standard, the paper itself, the exam body's syllabus. Open it now. Note the version and the date in `coverage`.
3. **One good second explanation**, to find a different picture of the hard part. Never copy its wording or figures.
4. **Running it.** The best source for how something behaves. Paste real output and say what it ran on.
5. **Their own projects**, for examples. Docker is easier on an app they wrote than on a made-up one.

Look things up on the web while you do this, don't teach a new topic from memory alone. If this session can't reach the web, say so, ask for the docs or a PDF, and mark what you couldn't check in `coverage`.

Put the links in the `coverage` notes, so the Sources page shows where everything came from. If two sources disagree, say so and prefer the official one.

## Chat and Claude Code see different things

- **In chat:** past chats, connected apps, and files through the linked computer.
- **In Claude Code:** the repo, `gh`, builds, tests and old sessions. Not the chats.

`from-chat.md` is the bridge. In chat, add decisions, reasons and explanations that exist only there, with a date and the chat's name. In Claude Code, read it first. When Claude Code needs something that only chat has, write the question at the end of `from-chat.md` and tell the user to open the skill in chat once.

## Big repos

Read the top-level README and the folder list, then only the parts their work touches. For each touched file: what it's for, who calls it, what it calls, which test covers it. Draw that as a `flow`. That path is the course. Everything else gets one line on the map and `skimmed` or `not`.

## Websites

If the project has pages (its own site, a store or release page, a leaderboard, an issue tracker, a competition page), open the public ones and compare them with the code and notes. Say so if they disagree. Don't sign in, submit or post. If a page needs a login, ask the user for the part that matters.

## Leave out

Folders named private or secrets, `.env`, keys, tokens, unreported vulnerabilities, other people's personal data, model weights, build output, vendored code.
