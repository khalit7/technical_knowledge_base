# Benchmarks: course plan

Approved by Khalid on 2027-01-01. Level: from zero, for an AI engineer who meets benchmark scores every week but never studied what is behind them. Goals: run one, know how each is built, judge a published number, answer interview questions. Old pages are reused, restructured, retitled or split; nothing true is lost (ledger).

**Spine:** a new model is announced with a table of scores. Take the table one row at a time: open the test behind the number, take it yourself, see how it is graded and how it can mislead, and write the row again honestly.
**World:** two things, used in every lesson.
- **The release card**: an invented model with an invented table, one row for each famous benchmark. Every trap on it is a real one, and the lesson shows the real, sourced case.
- **The small model**: one small open model that we run ourselves on real public questions, so that every grader is seen at work on real answers.

| # | Page (folder) | The question it answers | Slogan | Path |
|---|---|---|---|---|
| **Part 1** | **What a score says** | | | |
| 0 | Topic: benchmarks (root, rebuilt) | What is a benchmark, and what does its number claim? | "A score is a test, a way of taking it, and a date." | core |
| 1 | The life of a benchmark (new) | Why is the famous test always being replaced? | "Born hard, learned, full, replaced." | core |
| 2 | One model, many numbers (new) | How can the same model score 63% and 99%? | "Ask what ran the model." | core |
| **Part 2** | **Questions with one right answer** | | | |
| 3 | Knowledge exams: MMLU and GPQA (knowledge_and_reasoning, rebuilt) | What does a multiple-choice exam measure? | "Guessing already scores a quarter." | core |
| 4 | When the answer key is wrong: Humanity's Last Exam (new) | How good can a score be if the key has errors? | "The key has a score too." | core |
| 5 | Puzzles nobody has seen: ARC-AGI (new) | Can a test measure learning instead of knowing? | "New rules each time." | wider |
| 6 | Math with a final answer: GSM8K to AIME (math, rebuilt) | Who decides that 1/2 and 0.5 are the same? | "Thirty problems: three points each." | core |
| 7 | Research math and proofs: FrontierMath and Lean (new) | What is left when contests are solved? | "A proof can be checked; an answer can be guessed." | wider |
| **Part 3** | **Doing work** | | | |
| 8 | Code that must pass tests: HumanEval to LiveCodeBench (coding, rebuilt) | Does passing the tests mean the code is right? | "As good as its tests." | core |
| 9 | Fixing a real repository: SWE-bench (new) | How do you turn a GitHub issue into an exam? | "Break it, fix it, run the tests." | core |
| 10 | Agents in a world: Terminal-Bench, web, desktop, customers (agentic, rebuilt) | How do you grade a job with a hundred steps? | "Look at the world afterwards." | core |
| 11 | Long tasks and paid work: METR and GDPval (new) | What does "a task of five hours" mean? | "Measured in human hours." | core |
| 12 | When the agent games the test (new) | Did it solve the task or find the answer file? | "Who can touch the grader?" | core |
| **Part 4** | **Long inputs and pictures** | | | |
| 13 | Long context: from the needle to real documents (long_context_and_multimodal, rebuilt) | Accepts a million tokens: does it use them? | "Accepting is not using." | core |
| 14 | Pictures, charts and video: MMMU and its blind test (new) | Did the model look at the picture? | "Cover the picture and ask again." | core |
| **Part 5** | **Behaviour** | | | |
| 15 | What people prefer, and following instructions: arenas and IFEval (human_preference_and_arenas, rebuilt) | Better, or better liked? | "A vote is taste plus truth." | core |
| 16 | Refusing the right things: over-refusal and jailbreaks (safety_and_honesty, rebuilt) | How safe is a model that refuses everything? | "Two rates, never one." | core |
| 17 | Honesty: "I don't know", flattery, and lying under pressure (new) | Is a wrong answer a mistake or a lie? | "Accuracy is not honesty." | core |
| 18 | Dangerous abilities, and models that notice the test (new) | What decides whether a model may be released? | "Can it, if it tried?" | wider |
| **Part 6** | **The whole table** | | | |
| 19 | Reading a release: the map of benchmarks (new, read last) | Eighteen scores: which do you believe, and which do you run on your own model? | "Who ran it, how, when, and could it have seen the test?" | core |

20 lessons: 17 core, 3 wider (5, 7 and 18). No core lesson needs a wider one. 8 pages are rebuilt, 12 are new.

## What every lesson does
- Opens with its row of the release card, and ends with the row written honestly.
- Early on the reader takes the test: a few questions of the same kind, always one click to skip, never scored.
- One question is followed by hand from the prompt to the grade; then the same grader runs on the small model's real answers.
- Ideas that last are the main line (how it is built, graded, and misread). Scores that age stand in one dated table per lesson, so that the weekly update has one place to change.
- At most 35 minutes of reading; older dense material goes whole to the Advanced tab. Interview questions closed, a summary at the end.
- The front page's tools move once each: saturation timeline to 1, "Same model, many numbers" to 2, atlas to 19. The children's tools ("Grade it yourself", the sample lab, "Fit the votes", the XSTest prompts) stay with their lessons.

## Evidence
- Published numbers only with source and date; those on the old pages are from October and November 2026 and are all checked again. Who ran it (the lab or somebody independent) is always said.
- Our own runs: one small open model on public question sets, on the CPU, or on one card when it is free, under the shared lock. Model-written code runs only inside containers without network. No paid APIs.
- Some authors ask that their questions are not put on the open web (GPQA, Humanity's Last Exam). The pages never show them; they use questions of our own of the same kind.
- Lesson 16 and 18 teach measurement only: no working attack and no dangerous detail.
- Disk: under 20 GB (150 GB free).

## Boundaries
- **Evaluation course** (the other session's, never edited): how to build and trust your own measurement: error bars, prompt formats, metrics, contamination tests, judges, rating mathematics, grading agent runs, pass^k. This course owns the famous public tests and how to read them; it recalls each method in a clause and links.
- **Data curation** owns removing test items from training data. **Agents** owns building harnesses. **LLM landscape** owns today's ranking of models.

## Prerequisites (pages.json)
0: evaluation lesson 0. 1, 2: lesson 0. 3: lesson 2. 4: lesson 3. 5: lesson 2. 6: lesson 3. 7: lesson 6. 8: lesson 3. 9: lesson 8. 10: lesson 9. 11, 12: lesson 10. 13: lesson 3. 14: lesson 3. 15: lesson 2. 16: lesson 2. 17: lessons 4 and 16. 18: lessons 10 and 16. 19: lessons 1, 4, 6, 11, 12, 13, 14, 15 and 17.

## Order of work
Fact check and inventory of the old pages first, with the release card and the small model's runs; then lesson 0; lessons 3, 8, 13 and 16 open their parts; the rest as their prerequisites pass. Up to seven agents at a time.
