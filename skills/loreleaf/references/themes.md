# Every course has its own world

People come back to a book that feels like its own place. A shared template in another colour feels like homework. So before the first build, give the course a **theme**: a story, a picture that fills in as they learn, colours, lettering and a page style. The PDF guide, the web page and the cheat sheet all use it. `T build` refuses a course without one, one that's hard to read, and one that looks like a neighbour.

Do this after the plan is written, because the picture is drawn from the plan.

## 1. Find the story

Don't start from colours. Ask two questions and look for the place where the answers meet:

1. **What does the subject itself look like?** Its name, history, materials, tools, the place it comes from.
2. **What does it mean to this user?** A dream, a first job, a fear, a competition. Read their notes and chats.

- mitt, a tiny event library: handlers are plugged into named events, and one call reaches everyone on that line. An old telephone switchboard.
- Docker: image layers look like stacked containers, and a docker is someone who loads ships. A harbour.

A good motif passes these tests:

- **It explains something.** Containers stacked on a ship *are* image layers. If the motif could be swapped for any other, it's wallpaper.
- **It has parts that can be counted**, so lessons and cases can live in it: leaves, containers, stations, frames, lanterns, floors, stars.
- **It moves from start to end.** The phases are stages of one journey, not four unrelated pictures.
- **It's concrete.** A vine, a harbour, a night train. Not "innovation", "network" or "flow".

First ideas that tend to be the lazy ones: a mountain with a flag, a rocket, a road with signposts, glowing nodes, a brain, puzzle pieces. Use one only if it truly belongs to the subject.

**No logos or mascots.** Never draw the project's own logo, mascot or a known character, even in another pose. Docker's whale belongs to Docker, so the course has a ship. Build the world around it instead.

Run `T themes <folder of courses>` to see what is already taken: motifs, lettering and colours.

### More examples of the match

Only to show the kind of thinking. Find the user's own.

| Course | A world that could fit, and why |
|---|---|
| Kubernetes | A beehive: many workers, no single one matters, the hive keeps its shape |
| Git | Tree rings, or a railway junction where lines split and join |
| SQL | An archive with drawers and index cards |
| A machine learning competition | A city rail map: stations are lessons, lines are phases, the final run is the express |
| A repo whose name means something | Start from the name. Many authors hid the story there |
| A language | An old post road, one town per lesson |
| Exam or interview prep | A theatre: rehearsal, dress rehearsal, first night |

## 2. Make the files

All in `<course>/theme/`:

| File | What it is |
|---|---|
| `theme.json` | Story, words, colours, phases, page settings. Copy the shape from an example |
| `cover.svg` | The PDF cover, `viewBox="0 0 1050 1485"`. The one picture they'll remember. Leave a calm area for the title |
| `scene.svg` | The same world, wide: `0 0 1600 400`. Top of the web page, contents page and cheat sheet |
| `phase-1.svg`, `phase-2.svg`... | One per phase, `0 0 500 320`, sitting at the right of each lesson title on the phase colour (`var(--op)`). The same subject moving through its stages |
| `mark.svg` | A small sign, `0 0 100 100`, for the page header and the end of each lesson |
| `edge.svg`, `edge-1.svg`... | Optional but worth it: a drawing along one edge of every PDF page. One per phase, `edge.svg` for the rest. Needs `xmlns`, and plain hex colours because it can't see the page's variables |
| `style.css` | Page style: corners, box edges, title style, how parts of the picture look in each state |
| `draw.py` | The script that draws the SVGs. Keep it, so the picture can grow with the plan |

**The picture is alive.** Give the parts that stand for lessons `data-lesson="1"`, `"2"` and so on, by position in the plan. The page adds `written` or `planned`, and `known` once they still remember it days later. On the web those parts open the lesson. Parts for cases get `data-case="1"` and become `open` or `done`: draw about ten more than you need, spare ones are removed. Phase names go in `<text data-phase="1">`. Style the states in `style.css`, and make `known` a small reward.

**Draw with a script.** Hand-typed SVG comes out poor and stiff. A short Python script with loops and a little randomness (fixed seed) gives leaves, waves, snow and rows of crates. Build one good shape, then reuse it at every size. Use flat colour in layers from far to near. Keep each file under about 80 KB. No scripts, links or outside images inside.

### theme.json

- `motif`: the world in a few words. `why`: why it belongs to this subject and this user.
- `story`: 3 or 4 short sentences for the contents page. True, in plain words, and linked to why they're learning it. Check any history in it.
- `legend`: how to read the picture.
- `title_font`: one of `assets/fonts/title`, or put a `.woff2` with an open licence in `theme/`. The body and code fonts stay the same everywhere, because they were chosen for easy reading.
- `words`: names for the contents, recap, glossary and so on, in the theme's voice. **The meaning must still be obvious**: "The harvest: what to keep" works, "Harvest" alone doesn't. Never rename things people press, such as "Show the answer".
- `phases`: for each phase a `name`, one `line` that says what this stage means for the learner, and `light` and `dark` colours as `[strong, tint]`.
- `page`: `edge` (left, right, top, bottom), `size` of the drawing, `inset`, `margin` (leave room for the drawing), `paper`, `text`, `lift` (pushes the footer text down into the drawing).
- `colors.light` and `colors.dark`: take them from the scene, not from a palette site. Keep the paper light enough to print. Dark mode is the same world at night, not the same page inverted.

Boxes keep their icon in every course, so nobody has to learn them again. Their colour, corners and edges belong to the theme. Keep "easy to get wrong" reddish.

## 3. Change the structure too

If only the colours differ, it's not a new world. Change at least three of these:

- the cover: where the title sits and what the picture does
- the edge of every page
- the shape of the boxes: leaf corners, steel boxes with a corrugated rail, torn paper, film frames, tickets
- the lesson opener
- the contents page: a cargo list, a rail map, a programme
- the lettering

One bold idea per course, everything else calm. Text always sits on a quiet surface, and nothing decorative runs behind a paragraph.

## 4. Look before you hand it over

Build, then look at the cover, contents, a lesson opener, a full page, a case page, answers and the cheat sheet, plus the web page on a wide screen, a phone and in dark mode. Check:

- Would they know which course this is with the title covered?
- Put it next to another course. Same book in another colour? Start again.
- Can you read every word easily? Nothing beats that.
- Do planned and written lessons look clearly different?

Tell the user the story in a line or two, and offer to change it. It's their book.
