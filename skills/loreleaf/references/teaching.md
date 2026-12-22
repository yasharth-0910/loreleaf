# How to teach a lesson

## Shape of a lesson

Thirty to forty-five minutes. One big idea, seen from many sides. `T build` refuses a lesson that skips the parts marked *.

1. **Goal.** What they'll be able to explain or do.
2. **Hook.** A real moment: the bell rang and one listener never heard it, the score dropped, the container forgot its files. For a topic with no project, use something from daily life or from another project of theirs.
3. **Guess*** (`predict`). Before the explanation. Being wrong here makes the answer stick.
4. **An everyday picture*** (`picture`), with where it stops being true. For the central idea of a phase, use `levels`: a child, a classmate, an interviewer.
5. **The real mechanism, from zero.** Simple thing first, correct name second.
6. **Look at it*** (2 or more drawings). Pick the one that fits, see the table below. Not decoration: each one must answer a question.
7. **Worked example, then their turn*** (`worked`), with small numbers they can do on paper. Or a `trace` or `widget` when something moves.
8. **The real thing.** Real lines from `snip`, a real command and its real output, a real dataset row.
9. **Easy to get wrong*** (`warn`). The mistake most people make, and the one they made.
10. **Try it*** (`try`). Something to run or change, with the result hidden. Run it yourself first and paste what you got.
11. **Same idea, somewhere else.** How another project or field does it. This turns one fact into knowledge.
12. **Going deeper** (`deeper`). Optional extras that would slow the main text down.
13. **Check yourself***. 5 or more questions of mixed types, 3 or more cards.
14. **Say it*** (`say`). 30 seconds, in the words they'd use.
15. **What to keep*** (`recap`). 4 to 6 lines. These become the cheat sheet, so each must make sense alone.

A lesson that really is small can say `depth: short` in its header. Use that rarely. Deep means more ways to understand, not more text: cut any sentence that repeats another.

## Which drawing

| To show | Use |
|---|---|
| Steps from start to end | `flow` |
| A program or process changing values | `trace` |
| What sits on top of what | `layers` |
| What happened when | `timeline` |
| Two things people mix up | `compare` |
| Memory, a matrix, a table of cells, who may see whom | `grid` |
| Folders, or parts inside parts | `tree` |
| How much bigger or slower | `bars` |
| A cause and effect that depends on a number they can change | `widget` |
| Anything with its own shape: a network, a circuit, a before and after | `svg` |

Vary them. Four `flow`s in a row teach less than one flow, one grid and one worked example.

## Buzzwords

Every new word gets a glossary entry the first time it appears, including ones that look obvious. MEANS is one or two sentences a first-year student could follow, with no other unexplained jargon. HERE says what it is in this project, with a real name or number. If a word means something different in another of their projects, say so.

Introduce at most 7 new words in a lesson. More than that means two lessons.

## Questions that work

| Kind | Good for | Example |
|---|---|---|
| Why | understanding | Why does `emit` copy the list before the loop? |
| Predict | mechanism | What prints if a handler removes itself? |
| Find it | code reading | Which line reads the wrong type? |
| What if | transfer | Would a Set have hidden this bug? Why? |
| Compare | choices | Why an array here and not a Set? |
| Defend | interviews | How do you know your fix didn't slow it down? |
| Spot the lie | overconfidence | Which of these claims can't you back up? |

- Wrong options must be things someone would really believe, about as long as the right one, and explained in WHY.
- Ask for the reason, not the label. "What does TTL stand for" is a weak question.
- At least one question per lesson has no exact answer in the text.

## Moving from help to no help

Early: you explain, they predict. Middle: you give the broken case, they find the cause. Late: you name the task, they plan it, write it and defend it. By the last phase there should be an exercise where the AI only reviews.

## Signs it isn't working

They answer with your exact words: ask for an example of their own. They say "yes, understood": ask them to predict a new case. They stop answering: do one section per sitting instead of the whole lesson. They keep missing one idea: a missing idea sits under it. Teach that one first.

## Style

Talk to one person. Short sentences. Real numbers from their files. Explain a formula in words before showing it. Use tables for comparing, prose for reasons. Write in the language they write in. If they mix two languages, a line in the other one is fine when it makes the idea clearer.
