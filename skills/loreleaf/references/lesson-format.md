# File formats

The look of a course is not here. It lives in `theme/`, see `themes.md`.

Everything is plain markdown plus a few special fences. `T build` turns it into the page and the PDFs, and refuses to build if something is off.

## course.json

```json
{ "name": "mitt", "type": "oss | app | service | data | coursework | topic | tool | paper | exam", "level": "...", "why": "one line shown on the front page",
  "case_name": "PRs",
  "sources": ["~/code/mitt"],
  "phases": [ { "name": "1. Foundations", "lessons": [ { "id": 1, "title": "...", "explain": "what they'll be able to explain", "example": "the piece of their work" } ] } ],
  "must_cover": [ { "what": "What happens when a handler throws", "lesson": 6 } ],
  "coverage": [ { "area": "...", "depth": "read | skimmed | not", "note": "..." } ] }
```

`sources` are the repo roots that `src=` paths are checked against. Leave it empty for a topic. Leave out `case_name` if there are no cases. `T status` lists each `must_cover` item until its lesson is written.

## lessons/01-short-name.md

Header: `id`, `title`, `goal`, `minutes`, `terms` (comma separated, each one in glossary.md), and `depth: short` only for a really small topic. Then text and blocks.

| Block | Inside |
|---|---|
| ` ```predict ` | `Q:` and `A:`. A guess before the explanation. Not scored |
| ` ```quiz ` | `Q:`, then `- [ ]` options with exactly one `- [x]`, then `WHY:` |
| ` ```open ` | `Q:` and `A:` (a model answer). They type, reveal, grade themselves |
| ` ```card ` | `Q:` and `A:`, short. Also printed on the cheat sheet |
| ` ```trace Title ` | Code lines, then steps. Each step is `# Name`, optional `@ 3,4` to highlight lines, prose, and `name = value` lines. Changed values light up |
| ` ```flow Title ` | One box per line: `Name \| what happens there` |
| ` ```try ` | `DO:`, `RUN:` (commands), `EXPECT:` (hidden at first), `WHY:` |
| ` ```picture Title ` | `LIKE:` the everyday comparison, `BREAKS:` where it stops being true |
| ` ```levels Title ` | `SIMPLE:`, `STUDENT:`, `ENGINEER:`. One idea for a child, a classmate, an interviewer |
| ` ```worked ` | `Q:` a problem, `STEPS:` the solution, `YOURS:` a similar one for them, `A:` its answer. `YOURS` joins the reviews |
| ` ```layers Title ` | One per line, top first: `Name \| what it does` |
| ` ```timeline Title ` | `When \| What \| detail` |
| ` ```compare Title ` | First line `A \| B`, then `aspect \| about A \| about B` |
| ` ```grid Title ` | One row per line, cells split by `\|`. `#` label, `*` highlight, `!` wrong, `-` empty |
| ` ```tree Title ` | Two spaces per level: `folder/ \| what is in it` |
| ` ```bars Title ` | `label = 48 MB \| note`. Same unit in every row, starts at zero |
| ` ```svg Title ` | A drawing with `viewBox` and `<title>`. Text 14 or larger in a 640 to 700 wide box. Colours: `var(--p)` strong, `var(--pt)` light, `var(--on)` text on strong, `var(--ink)`, `var(--good)`, `var(--bad)` |
| ` ```deeper Title ` | Extra depth, folded on the page |
| ` ```recap ` | 4 to 6 list items. Goes on the cheat sheet |
| ` ```say Title ` | A short spoken version |
| ` ```warn Title ` | The common mistake |
| ` ```widget Title ` | Raw HTML, `<style>` and `<script>` for something worth playing with. The script finds its parts with `root.getElementById(...)`. Use the page colours (`var(--ink)`, `var(--step)`, `var(--step-t)`, `var(--card)`, `var(--line)`). No `eval`, no outside files |
| ` ```cpp src=... ` | Real code. Paste the output of `T snip FILE:START-END` |
| ` ```python example ` | Code you made up to explain something. It's labelled as made up |

Tables, lists, `code`, **bold** and links work as usual. Known words are underlined by themselves the first time they appear on a page.

## glossary.md

```
## idempotent
MEANS: Doing it twice has the same effect as doing it once.
HERE: `off()` with a handler that isn't there changes nothing, so calling it twice is safe.
ALSO: idempotence
LESSON: 1
```

## cases/65.md

Header: `id`, `title`, `status`, `as_of` (the date you checked), `one_line`, and `url` if public.

Sections, in this order, dropping any that don't apply:

- **What went wrong**: what a user would see
- **How it was found**: the steps, including guesses that turned out wrong
- **The cause**: with the real lines
- **The fix**, and why not the obvious alternative
- **How you know it works**: fails before, passes after, and what was not tested
- **What the review taught**
- **Who did what**: the user, the AI, the reviewers
- A `say` block: the story in 30 seconds
- 2 to 4 questions, at least one an interviewer would ask

## Course page from a phone or another machine

`course.html` is a single file, so it can be sent, opened offline or published as a private page. Answers are kept in that browser only. "Copy today's answers" gives text to paste back, and `T record --paste -` saves it.
