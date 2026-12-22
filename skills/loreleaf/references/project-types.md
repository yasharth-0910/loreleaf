# What to teach, by kind of project

Use these as a starting list. Drop what they already know and add what the sources show. The order matters: each layer needs the one before.

## Open source (`oss`): a codebase they use, read or contribute to

A contributor works in a small corner of something huge, and maintainers can see everything they write. A reader who only wants to understand the code can skip 5, 6 and 9, and gets cases from the project's own history: a famous bug, a rewrite, a decision people argued about.

For a repo **built with AI**, start with what it does and how one request travels through it, then the parts the user is least able to explain. `git log` and old prompts show where decisions were made.

1. **The basics under the bugs.** Whatever their bugs were really about: number formats, memory, threads, shapes.
2. **What the project is.** What it's for, who uses it, how a request travels through it. The repo map.
3. **Their corner, closely.** The component, its data structures, how one operation runs from call to kernel.
4. **Building and testing.** What each command does. Test filters, skip lists, reference results, "fails before, passes after".
5. **Finding bugs.** Reproduce, shrink, compare with a reference, form a guess, rule guesses out.
6. **Working with maintainers.** Issue, PR, review, CI, rebase, merge queue. What each reviewer cares about.
7. **Each PR as a case.** Merged, open and closed. Include dead ends and what the review changed.
8. **Judgement.** Is this bug worth fixing? Who does it hurt? How would you rate it, and why?
9. **On their own.** Pick a bug and plan the fix before asking the AI.

Cases: one per PR or investigated bug. For a second repo, teach the differences: build system, language, test style, review culture.

Interviewers ask: what was the hardest bug, how did you find it, why this fix and not another, how do you know it's safe, what did the reviewer push back on.

## Their own app or tool (`app`)

1. The problem and the user. What it does and refuses to do.
2. One action, end to end, through every layer.
3. The architecture, and why these pieces. What was tried and dropped.
4. The hard part, closely: extraction and evidence checks, frame-exact rendering, whatever makes it special.
5. Data: where it comes from, its shape, its licence.
6. Quality: how it's measured, what the numbers mean, where it fails.
7. Shipping: packaging, CI, releases, platforms, versions, licence.
8. Security and privacy: what leaves the machine, what a bad input could do.
9. What's next, and what they'd do differently.

Cases: one per release, big decision or nasty bug. Interviewers ask: why build it, what's the hardest part, how do you know it works, what would you cut.

## Service or RAG backend (`service`)

1. What a request is: HTTP, auth, database, response.
2. The data model and why it's split that way.
3. The core pipeline, one stage at a time. For RAG: parsing, chunking, embeddings, dense and keyword search, fusion, reranking, prompting, citations.
4. Access control: where it's enforced, and what happens if it's enforced later.
5. Evaluation: what each metric really measures, sample size, what you can't conclude.
6. Failure and scale: timeouts, retries, cost, 100 times the users.
7. Known holes, said openly.

Cases: one per design choice and per experiment. Interviewers ask: why hybrid, why did reranking hurt, how do you stop one department from seeing another's files.

## Data science, competitions, analysis (`data`)

1. The question behind the data. Who decides something with the answer?
2. The data: rows, columns, where it came from, what's odd about it.
3. Looking before modelling: missing values, leaks, sampling that isn't real life.
4. Validation. Why cross-validation, and why the public leaderboard can fool you.
5. Baseline, then model. What each step added, in numbers.
6. Features: the idea behind each group, and which did nothing.
7. The metric: what it rewards and hides.
8. From score to decision: cost, assumptions, ranges, a test plan.
9. Telling it: the one-sentence finding, the chart, the honest limits.

Cases: one per experiment, including failed ones. Interviewers ask: how did you avoid leakage, why this metric, which assumption worries you most. Check the rules on sharing data and solutions.

## Coursework, labs, reports (`coursework`)

1. The theory the marks are for, with one worked example by hand.
2. The same thing in code, line by line.
3. What each figure and table shows.
4. The viva: definitions, "why not the other method", "change this input, what happens?"

Teach for understanding, and never write answers for an assessment that forbids help.

## A tool or technology (`tool`): Docker, Kubernetes, Terraform, Git, SQL

1. The pain it removes. What people did before, and what went wrong.
2. The three or four things it's made of, and how they relate. One drawing they could redo from memory.
3. The first real use, end to end, with every command explained.
4. What happens underneath. Enough to predict its behaviour, not to rebuild it.
5. The everyday 20 percent: the commands and settings used all the time.
6. When it breaks: the common errors, what each really means, how to look inside.
7. Doing it properly: security, size, speed, cost, teams.
8. When not to use it, and what else exists.
9. A small build of their own, best on a project they already have.

Run the commands before teaching them, and write down the version. If a tool can't run here, say that the output comes from its docs. Interviewers ask: what problem does it solve, what happens when you run this command, how would you debug this error.

## A subject (`topic`): linear algebra, transformers, networking, finance, a language

1. Why anyone needed it. The question it answers.
2. The smallest version that still works, by hand, with small numbers.
3. The words, each attached to that small example.
4. The rule in general, and why it's true.
5. Where it breaks, and what fixes that.
6. How the parts connect. A map of the subject.
7. Harder cases, mixed together so they must choose the method.
8. Where it shows up in their own projects.

For a language: useful sentences before grammar tables, listening and saying before writing, and lots of recall. For Japanese, flag anything a native speaker should check.

## A paper or a book chapter (`paper`)

1. What was the problem, and what did people do before?
2. The one idea, as a picture, then on a tiny example by hand.
3. The method, one step at a time. Each symbol in words before it appears in a formula.
4. What they measured, on what, compared with what.
5. What the results do and don't show. What a reviewer would attack.
6. What came after it, looked up now.
7. Rebuild the core in a few lines of code.

Explain it in fresh words and link to the original. Page or section numbers help them find it again.

## An exam (`exam`)

1. The official syllabus and pattern, looked up now, never from memory. Put every line of it in `must_cover`.
2. Lessons in order of marks and of what other topics need, not in book order.
3. New practice questions in the exam's style, first by topic, then mixed, then timed.
4. A mistake log: `T due` already brings missed ones back.
5. Leave the last days for reviews, with nothing new.

## Anything else

Ask four questions of the material: what are the parts, how does one thing travel through them, what goes wrong and why, what would a sceptic ask? Those are the four phases.
