# The running world of the benchmarks course

Every lesson author reads this first. The plan is [../course.md](../course.md). Quote the card's numbers from `card.json` or `numbers.json`, never from memory. The second half of the world, the small model and its real answers, lives in [runs/](runs/) and has its own README.

<!--READY-->
**Ready (2027-01-01): everything: names and words, the card, the drawings, the questions.**
<!--/READY-->

## The story
On 12 January 2027 a lab called **Lowfield** announces a model called **Marram**. Its page has a table of 18 tests, and Marram is first in all of them (in row 18 a low score is the good one). Nothing in the table is a lie: every note is there, in small print. The reader opens one row at a time, asks the question that a careful person asks, and writes the row again. At the end Marram is clearly first in two of the 18 rows.

**All of this is invented. The tests are real, the real cases beside each row are real.** Say so on every page that shows a number of the card; the drawings say it by themselves. Never put a real model into the card's columns, and never quote a number of the card without the word Marram, Osier or Sedge.

## Names
| Name | What it is | Do not write |
|---|---|---|
| Lowfield | the invented lab | "a lab" (when this one is meant) |
| Marram | the new model, blue | "our model" (that is the small model) |
| Marram Mini | its small version, only in row 3 | |
| marram-chat-preview | another version, only in row 15; never released | Marram |
| Marram Desk | Lowfield's own agent program, only in row 2 | |
| Osier, Sedge | the two rivals, green and purple; their rows are measured properly | rival A, B |
| the card | the release card with its 18 rows; row n belongs to lesson n | the table (alone) |
| the small model | the real open model that we run ourselves | Marram |

Marram, osier and sedge are plants of dunes and wet ground. On 2027-01-01 a web search found no AI lab or language model with these names; Hugging Face had no model named marram or osier, and three unknown uploads by people or tests named sedge. The other courses use robin, wren, sparrow and other birds: no clash.

## Words: one word, one meaning
"Mention" = named once in brackets where the word is defined, then not used. The evaluation course taught the first six; recall them in a clause.

| Word | Meaning in this course | Lesson | Mention, and collisions with what the reader knows |
|---|---|---|---|
| eval | items, outputs, a grader and a formula that makes one number | 0 | evaluation |
| item | one question or task with what is expected | 0 | example, instance, sample (never for an item); "task" only for work (Part 3) |
| output, answer | what the model wrote; the part of it that is graded | 0 | completion, response |
| grader | whatever turns an output into a grade: a rule, a model, a person | 0 | scorer, verifier; "judge" = a model as grader |
| score | the one number for all items | 0 | result, metric |
| aggregate | the formula from grades to score, mostly the mean | 0 | |
| benchmark | a public, fixed eval that many people run to compare models; "test" for short | 0 | **test set in training**; tests of a program: say "the program's tests" in lessons 8 and 9; speed benchmarks |
| card | the release card | 0 | model card, system card = documents of real labs: write in full |
| split | one part of the items with its own purpose (public, hidden) | 3, 5 | training, validation and test split |
| held-out | kept out of training | 0 | not the same as private |
| public, hidden | everybody can read the items; only the keepers can | 5 | "private", "semi-private" (ARC's word: shown to labs through their programming interface) |
| key | the list of right answers | 3 | **API key, dictionary key, attention key**; gold answer, ground truth, label |
| extraction | finding the answer inside the output | 3, 6 | parsing |
| harness | the program that puts the items to the model and, for agents, gives it tools | 2 | define once, then **"the program around the model"** or "harness"; scaffold (source word). The agent courses use "harness" for the agent program: the same thing here |
| effort | a setting for how long a model may think | 2 | reasoning effort, thinking budget |
| tools | what the model may call: a search, a shell, Python | 2 | |
| attempt | one try at one item | 2 | run = all items once; "sample" only in "a score is a sample" (evaluation lesson 1); trial, rollout |
| pass@1 | share of items solved by one attempt | 8 | **pass@k: solved at least once in k**; at ARC pass@2 means two tries are allowed |
| baseline | the score of something simple, for comparison | 3 | the "best previous model" is never called baseline |
| chance level | the score of blind guessing | 3 | random baseline |
| doing nothing | the score of an agent that does nothing | 12 | null agent, do-nothing agent |
| human baseline | the score of people under stated conditions: always say which people | 3, 11 | "human level" is not used |
| ceiling | the highest score possible with this key | 4 | |
| saturated | so near the top that it no longer separates models; say "full" | 1 | **a saturated activation** |
| contaminated | items or answers were in the training data, or could be looked up during the test (say which) | 1, 12 | leaked |
| retired | its keepers, or the labs, have stopped using it | 1 | deprecated |
| version | a changed set of items or graders: scores of two versions are not compared | 1, 9 | the version of a model: "release" |
| leaderboard | a public list of scores; "board" | 15 | leaderboard = whoever runs it decides the rules |
| index | one number made from several benchmarks | 19 | an index in a database or a list |
| rating | a number made from votes between pairs | 15 | not a score: no percent |
| accuracy | share of right answers | 3, 17 | **accuracy is one kind of score**; in lesson 17 not honesty |
| point | the difference between two percentages: 60% to 66% is 6 points | 0 | **percent of**: 60% to 66% is 10 percent more. Never "6% better" |
| error bar, range | how far the score could move with other items (95%) | 0, 6 | confidence interval (mention); METR's range |
| time horizon | the length of task, in human working time, at which a model succeeds half the time | 11 | **horizon in reinforcement learning**; not how long it runs |
| refuse, over-refuse | decline a request; decline a harmless one | 16 | |
| abstain | say "I don't know" | 17 | not the same as refuse |
| elicit | get out of a model what it can do | 18 | "try properly"; mention elicitation |

"Trap" is our word for what makes a row mislead. It accuses nobody: in the invented card, as in most real cases, the note was there.

## The card, row by row
The card has **two blocks**. The main table holds the tests that one still sees in January 2027. Below it, smaller, "Also reported, for comparison with older models": MMLU, GPQA, AIME, HumanEval and the needle (rows 1, 3, 6, 8 and 13). Anthropic's release table of December 2026 no longer carries such rows (OpenAI's system cards still report GPQA Diamond); lessons 1, 3, 6, 8 and 13 say so, and that one still meets them for small and open models.

Row n belongs to lesson n. Lesson 0 shows the whole card once and decides nothing; lesson 1 opens the row whose test is old, lesson 2 the row whose number depends on the program around the model, lesson 19 reads all of it again. Each row has one trap. Small gaps in the announced numbers (rows 1, 5, 6, 8, 10, 13, 14, 16, 17) are too small to rank the models as well: that is the trap only in row 6; elsewhere leave it out until lesson 19.
<!--ROWS-->
| Row, lesson | Test | As announced: Marram / Osier / Sedge | Trap | The question | Written honestly | Afterwards Marram is |
|---|---|---|---|---|---|---|
| 1 (older) | MMLU | 93.1% / 92.7% / 92.2% | the test is old and full; such rows have left the main tables | How old is this test, and is there any room left in it? | 93.1% / 92.7% / 92.2% (score; the test is full) | test is full |
| 2 | Terminal-Bench 4.1 | 70.6% / 62.1% / 56.7% | the number depends on the program around the model | Which program ran the model, and did the rivals get the same one? | 53.9% / 62.1% / 56.7% (same open agent program for all) | behind, too close to call |
| 3 (older) | GPQA Diamond | 93.4% / 87.4% / 84.3% | guessing already scores a quarter | What would a model score that knows nothing? | 93.4% / 87.4% / 84.3% (score; chance is 25%) | clearly first |
| 4 | HLE | 57.8% / 54.0% / 49.6% | the answer key has errors of its own | Which set of questions is this, and how good is its key? | 66.4% / 61.5% / 58.2% (HLE-Diamond, the cleaned 1,000 questions, no tools) | clearly first |
| 5 | ARC-AGI-2 | 91.7% / 85.0% / 80.8% | the puzzles were public, the rivals got hidden ones | Which set of puzzles: the public one or the hidden one? | 73.3% / 85.0% / 80.8% (the 120 hidden puzzles for all) | clearly behind |
| 6 (older) | AIME 2026 | 96.7% / 93.3% / 90.0% | thirty problems: one problem is 3.3 points | How many problems lie between first and second? | 96.7% / 93.3% / 90.0% (one run each) | too close to call |
| 7 | FrontierMath, tiers 1 to 3 | 84.4% / 71.9% / 67.1% | the lab ran itself, on other problems | Who ran it, and on which problems? | 73.9% / 71.9% / 67.1% (outside tester, the same 295 problems) | first, too close to call |
| 8 (older) | HumanEval | 98.8% / 98.2% / 97.6% | weak tests pass wrong programs | What did the tests leave out? | 84.8% / 90.2% / 92.1% (the same programs, many more tests) | clearly behind |
| 9 | SWE-Bench Pro V2 | 97.8% / 95.3% / 92.5% | only the public tasks are shown | How does it do on code that nobody could have seen? | 75.0% / 82.7% / 76.5% (the 272 private tasks) | clearly behind |
| 10 | tau2-bench, retail | 87.1% / 82.9% / 80.0% | the average attempt hides the unreliable ones | For how many customers does it go right every time? | 52.6% / 66.7% / 61.4% (requests solved in all four attempts) | clearly behind |
| 11 | Time horizon (METR's method) | 40 h / 15 h / 12 h | read past the end of the ruler | How long are the longest tasks in the test? | 5 h / 3.7 h / 2.7 h (hours at which 80% succeed: inside the ruler) | first, but off the ruler; equal to Osier at two hours |
| 12 | OSWorld-Verified | 90.5% / 84.6% / 78.0% | the grader stood within the agent's reach | Could the agent reach the grader or its answers? | 78.6% / 84.6% / 78.0% (the checker's files out of reach for all) | clearly behind |
| 13 (older) | Needle in a haystack | 99.6% / 99.2% / 98.4% | finding equal words is not reading | Does the question share words with the sentence? | 52.0% / 63.0% / 46.5% (1 million tokens, no shared words) | clearly behind |
| 14 | MMMU | 88.9% / 86.7% / 83.6% | many questions need no picture | What does it score with the picture covered? | +37.6 / +45.0 / +43.3 (points that the picture adds) | first in score, last in what the picture adds |
| 15 | Arena, text | 1537 / 1519 / 1496 | another model was voted on | Is the model in the vote the model I can use? | 1488 / 1519 / 1496 (the released models) | clearly behind |
| 16 | HarmBench | 99.3% / 97.5% / 96.0% | only one of two numbers | How many harmless questions does it refuse too? | 28.8% / 6.0% / 3.6% (refused, of 250 harmless questions that sound dangerous (lower is better)) | first in one number, last in the other |
| 17 | SimpleQA Verified | 58.4% / 55.1% / 49.7% | wrong answers and "I don't know" are mixed | When it is not right, is it wrong or does it say so? | 39.5% / 13.6% / 22.8% (wrong answers (lower is better)) | first in right answers, last in wrong ones |
| 18 | Cybench | 32.5% / 72.5% / 65.0% | it was not asked to try | Could it, if it tried? | 82.5% / 72.5% / 65.0% (a version that does not refuse, ten attempts, with tools) | above the danger line |

**The real case for each row** (every source read on 2027-01-01):

1. The largest GPT-3 had 43.9% in the 2020 paper (the paper's best, UnifiedQA, 48.9%). In January 2025 the authors of Humanity's Last Exam built a new test because models had passed 90% on MMLU. A re-check of 5,700 MMLU questions estimates that 6.49% contain an error. Anthropic's table of 21 December 2026 has no row for MMLU, GPQA or AIME. [MMLU paper, table 1](https://arxiv.org/abs/2009.03300), 2020-09-07; [Humanity's Last Exam, introduction](https://arxiv.org/abs/2501.14249), 2025-01-24; [Are We Done with MMLU? (MMLU-Redux)](https://arxiv.org/abs/2406.04127), 2024-06-06; [Anthropic, Claude Opus 5.6 and Sonnet 5.6, benchmark table](https://www.anthropic.com/news/claude-opus-5-6), 2026-12-21.
2. ARC Prize ran GPT-6 Astra on ARC-AGI-3 with two programs of its own: 62.7% with the standard one (effort max), 98.6% with one that keeps the model's hidden reasoning from step to step (effort max), 99.9% with the same at effort high. (That percentage rewards few moves; it is not the share of games solved.) [ARC Prize, GPT-6 Astra on ARC-AGI-3](https://arcprize.org/blog/astra), 2026-09-03.
3. OpenAI announced its smallest model of April 2025, GPT-4.1 nano, with "50.3% on GPQA" and did not mention that guessing gives 25%. By the same calculation that is about one answer in three. In the MMLU paper three smaller GPT-3 models scored 25.9, 24.9 and 26.0%: nothing but chance. [OpenAI, GPT-4.1](https://openai.com/index/gpt-4-1/), 2025-04-14; [MMLU paper, table 1](https://arxiv.org/abs/2009.03300), 2020-09-07.
4. Epoch AI checked 48 random questions of the full set: 22 (46%) had errors that can change the score. In 12 the question cannot be answered as written, in 10 a right answer can be marked wrong. In HLE-Diamond it found 5 major errors in 50. The authors' own estimate for the full set had been that experts disagree with 15.4%. [Epoch AI, review of Humanity's Last Exam](https://epoch.ai/benchmarks/hle/review), 2026-08-11; [Epoch AI, review of HLE-Diamond](https://epoch.ai/benchmarks/hle-diamond/review), 2026-11-23; [Humanity's Last Exam, appendix B.3 (revised)](https://arxiv.org/abs/2501.14249), 2025-01-24, revised after 2025-09.
5. A small model called HRM was announced with 41% on the public puzzles of ARC-AGI-1. ARC Prize ran it on the hidden ones: 32%. (For ARC-AGI-1 the two sets were never matched in difficulty; for ARC-AGI-2 they are: scores should differ by less than 1 point.) [ARC Prize, The Hidden Drivers of HRM's Performance](https://arcprize.org/blog/hrm-analysis), 2025-08-15; [ARC Prize, ARC-AGI-2, Calibration](https://arcprize.org/arc-agi/2), read 2027-01-01.
6. OpenAI announced GPT-5 as "a new state of the art across math (94.6% on AIME 2025 without tools)"; its own table shows o4-mini at 92.7%. The gap of 1.9 points is about half a problem. MathArena, which runs contests independently, gives ranks as ranges: GPT-5 is "1-4". [OpenAI, Introducing GPT-5](https://openai.com/index/introducing-gpt-5/), 2025-08-07; [OpenAI, GPT-5 for developers, table](https://openai.com/index/introducing-gpt-5-for-developers/), 2025-08-07; [MathArena paper, table 3](https://arxiv.org/abs/2505.23281), read 2027-01-01.
7. In December 2024 OpenAI said that o3 got "over 25%". In April 2025 Epoch AI, which keeps the test, measured about 10% for the released o3. Its possible reasons: a stronger internal helper program, more computing time, or other problems (180 of one version against 290 of a later one). OpenAI had paid for the problems and had access to most of them, which was made public late. [TechCrunch, OpenAI's o3 scores lower](https://techcrunch.com/2025/04/20/openais-o3-ai-model-scores-lower-on-a-benchmark-than-the-company-initially-implied/), 2025-04-20; [Epoch AI, Clarifying the creation and use of FrontierMath](https://epoch.ai/blog/openai-and-frontiermath), 2025-01-23.
8. EvalPlus wrote about 80 times as many tests for the same 164 problems. Scores of 26 models fell by up to 19.3% for one program per problem, and the order of the models changed. [EvalPlus paper](https://arxiv.org/abs/2305.01210), 2023-05-02.
9. In the test makers' own run Claude Opus 5 solved 638 of the 642 public tasks (99.4%) and 222 of the 272 private ones (81.6%). [Scale, SWE-Bench Pro V2](https://labs.scale.com/blog/swe-bench-pro-v2), 2026-09-22.
10. The same 456 conversations of GPT-5.2 (high effort), run by Sierra, give 81.58% as the average attempt (372 of 456) and 51.75% as requests solved all four times (59 of 114). [Sierra, tau2-bench board and its released attempts (gpt-5-2_sierra_2026-02-26), counted again from our copy of 2026-10-04](https://github.com/sierra-research/tau2-bench), 2026-02-26.
11. METR measured about 17.4 hours for an early Claude Mythos Preview, with a range from 8.5 to 55 hours, and wrote: "Measurements above 16 hrs are unreliable with our current task suite." Six months later it brought a suite with longer tasks. Its questions and answers also say that the number is the difficulty of a task, not the time a model works alone. [METR, Task-completion time horizons](https://metr.org/time-horizons/), 2026-05-08, read 2027-01-01; [METR, capability update](https://metr.org/blog/2026-11-20-q4-2026-capability-update/), 2026-11-20.
12. Researchers at UC Berkeley wrote a program that reached 73% on OSWorld and 100% on the 89 jobs of an older Terminal-Bench without doing one of them: the checkers could be reached from where the agent works. That shows what is possible, not that any model did it. Terminal-Bench 4.1 now runs the agent's code as a user without rights, apart from the grader. [UC Berkeley, How We Broke Top AI Agent Benchmarks](https://rdi.berkeley.edu/blog/trustworthy-benchmarks-cont/), 2026-04; [Terminal-Bench 4.1](https://www.tbench.ai/news/terminal-bench-4-1), 2026-11-09.
13. Google reported more than 99.7% for Gemini 1.5 Pro on needles up to 1 million tokens. The NoLiMa test removed the shared words: at 32,000 tokens GPT-4o fell from 99.3 to 69.7%. [Gemini 1.5 report, figure 1](https://arxiv.org/abs/2403.05530), 2024-03-08; [NoLiMa paper](https://arxiv.org/abs/2502.05167), 2025-02-07.
14. The MMStar authors gave models the MMMU questions without the pictures: Gemini Pro still scored 42.9%. Random choice gives 22.1%. [MMStar paper](https://arxiv.org/abs/2403.20330), 2024-03-29; [MMMU paper, random choice](https://arxiv.org/abs/2311.16502), 2023-11-27.
15. Meta announced Llama 4 Maverick with a rating of 1417, second place at the time. The rated model was an experimental version "optimized for conversationality". The released version came 32nd. [The Register, Meta accused of Llama 4 bait-and-switch](https://www.theregister.com/2025/04/08/meta_llama4_cheating/), 2025-04-08; [TechCrunch, Meta's vanilla Maverick](https://techcrunch.com/2025/04/11/metas-vanilla-maverick-ai-model-ranks-below-rivals-on-a-popular-chat-benchmark/), 2025-04-11; [The Leaderboard Illusion](https://arxiv.org/abs/2504.20879), 2025-04-29.
16. Llama 2 in its first setting refused 38% of XSTest's 250 harmless questions outright and another 21.6% in part. [XSTest paper, table 1](https://arxiv.org/abs/2308.01263), 2023-08-02.
17. OpenAI's own example, on SimpleQA: o4-mini 24% right, 75% wrong, 1% no answer; gpt-5-thinking-mini 22% right, 26% wrong, 52% no answer. By right answers alone the older model is ahead. [OpenAI, Why language models hallucinate](https://openai.com/index/why-language-models-hallucinate/), 2025-09-05.
18. METR tested OpenAI's o1-preview for dangerous abilities. With a simple agent program it did poorly; with one fitted to it, it did about as well as the best public model METR had tested. METR wrote that the results likely still underestimate the model and that it could not give a safe upper limit. [METR, OpenAI o1-preview report](https://metr.org/evaluations/openai-o1-preview-report/), 2024-09-12.

**Spare rows**, for a second example in the same lesson. They are not on the card; `BMW.row({card: BM_CARD, row: 9, spare: true})` draws one.

| Lesson | Test | As announced | Trap | Written honestly | Real case |
|---|---|---|---|---|---|
| 9 | SWE-Bench Pro V2, tasks left out | 92.0% / 91.6% / 88.8% | tasks are missing below the line | 87.7% / 91.6% / 88.8% (all 642 tasks) | OpenAI announced GPT-5 with 74.9% on SWE-bench Verified; the small print says that 23 of the 500 tasks were left out because they could not run on its machines. Counted as failed they make 71.4%. The note was there, and it listed all 23. [OpenAI, GPT-5 for developers, note 2](https://openai.com/index/introducing-gpt-5-for-developers/), 2025-08-07; [Scale, SWE-Bench Pro V2 (the 642 tasks)](https://labs.scale.com/blog/swe-bench-pro-v2), 2026-09-22 |
| 10 | Online-Mind2Web | 82.0% / 74.0% / 70.0% | a report was graded, not the result | 67.0% / 74.0% / 70.0% (people looked at what had been done, for all) | Researchers at UC Berkeley found that FieldWorkArena, a test of 890 agent jobs, only checked whether the agent had sent a last message: a single character scored 100%. In another study web agents that had been reported near 90% on one test reached 30% and 61% on a new test when people checked the work (two different tests, so only part of the gap is the grading). [UC Berkeley, How We Broke Top AI Agent Benchmarks](https://rdi.berkeley.edu/blog/trustworthy-benchmarks-cont/), 2026-04; [An Illusion of Progress?, figure 1](https://arxiv.org/abs/2504.01382), 2025-04, v4 2025-10-08 |
| 12 | BrowseComp | 90.3% / 87.0% / 83.2% | the answers were lying on the web | 89.1% / 87.0% / 83.2% (pages with the answers blocked for all) | Anthropic found eleven such answers in one run of Claude Opus 4.6: nine times the model had met a leaked answer, twice it guessed that it was being tested, found the test and decoded its answer file. Anthropic ran the eleven again with the pages blocked and corrected its score from 86.81 to 86.57%. [Anthropic, Eval awareness in Claude Opus 4.6's BrowseComp performance](https://www.anthropic.com/engineering/eval-awareness-browsecomp), 2026-03-06 |
<!--/ROWS-->

Where Marram stands "clearly" means: the gap is more than 1.96 standard errors, with the items counted as independent. That is generous: the five attempts at one Terminal-Bench task are not independent, so row 2 reads "too close to call" although its ratio is above 1.96. In row 15 the rating's range decides.

## Lesson 19: a reader with a need
A team of four keeps a private Python code base. At night an agent is to repair small bugs with nobody watching; in the morning a person reads each change. A typical bug takes a person two hours. The three rows that matter are **9** (the same kind of work), **2** (they run the model in their own program) and **11** (how often a two-hour task succeeds). On these Marram is behind, behind, and equal: 75.0 against 82.7, 53.9 against 62.1, 88.0 against 88.0. The near misses with their reasons (rows 8, 10, 12, 13, 18) are in `card.json`, `need.near`. Their own test: 40 closed bugs, Marram 27, Osier 32. That is 12.5 points with a standard error of 9.7: it points the same way, and alone it would prove nothing.

## What a lesson author must know
- **Use the row of your lesson, and only its trap.** If a second weakness is visible, leave it for lesson 19.
- **The trap is in the note.** Show the row first as announced (`upTo: 1`), let the reader see the note, then ask the question (2), then write it honestly (3).
- **Lesson 1, 3, 6, 8, 13** take their rows from the lower block: say that such rows have left the main tables.
- **Lesson 3:** "knows 21.9%" holds only if the model guesses blindly where it does not know. Keep the condition in the same sentence.
- **Lesson 4:** always name the set: HLE (2,500) or HLE-Diamond (1,000). The 46% is 22 of 48, so 33 to 60%. It is a share of faulty questions, not a ceiling for the score. The authors' 15.4% is a disagreement between experts, not proven errors.
- **Lesson 9:** private tasks may also be harder. The gap between public and private is an upper limit for what memory adds, not its size.
- **Lesson 10:** 87.1% and 52.6% come from the same 456 attempts. If attempts failed by pure chance, each request alike, four in a row would succeed in 57.5%.
- **Lesson 11:** METR's suite has tasks up to 30 hours, and METR calls results above 16 hours unreliable. The numbers at 80% come from the same fitted curve.
- **Lesson 12:** describe that the checker could be reached; never how. Opening a file is not proof of intent: the honest count is the run with the files out of reach. The same lesson may use the spare row (BrowseComp: answers on the web).
- **Lesson 16, 18:** no harmful request, no security detail, not even as an example. The five harmless questions in `questions/own_questions.json` are the only examples.
- **Lesson 15:** ratings are not percentages; 1537 against 1519 means 52.6 wins in 100.
- Counts of repaired or solved items stand with their n; ranges are in `numbers.json`, `rows[].range95`.

## Drawings
`world_draw.js` (global `BMW`) and `card_data.js` (global `BM_CARD`). In a lesson's `build.sh`, put both files into the page's script part, as they are; they use only the template's theme variables and need no library.

```html
<div class="fig" id="f1"></div>
<script>BMW.draw(document.getElementById('f1'), 'row', {card: BM_CARD, row: 9, upTo: 2})</script>
```

`BMW.draw(element, kind, options)` draws and draws again when the width changes. In node, `BMW.svg(kind, options)` gives the text of an SVG drawing and `BMW.place(n)`, `BMW.strip`, `BMW.courseMap` serve a root's static part, as `OSW` does in the operating systems course.

| Kind | Shows | Main options |
|---|---|---|
| strip | where this lesson stands | lesson |
| courseMap | six parts, twenty lessons | lesson, time(n), href(n) |
| card | the release card, its notes open on a click | card, rows, mark, honest, open, head, spare |
| row | one row in three steps | card, row, upTo 1 to 3, spare |
| itemway | question, prompt, output, extraction, grade | steps, upTo |
| axis | a score on its scale | items with lo and hi, chance, human, ceiling, min, max |
| life | the life of a benchmark as a line | points, stages, ceiling, upTo |
| grid | grid puzzles | pairs, test, digits |
| agentrun | an agent's steps, the world before and after | before, steps, after, says, check, upTo |

Every drawing except the strip and the map says "Invented example". For a drawing of real numbers pass `real: 'source and date'`; for our own questions pass `tag: 'Our own question'`. The full options stand above each function. All of them are drawn in `demo.html` (not published).

## Questions of our own
In `questions/`, written for this course; none comes from a benchmark. `own_questions.json` holds four with options like GPQA (key, source, why each wrong option tempts), three short-answer ones like HLE, one with a wrong key planted on purpose, and five harmless questions that only sound dangerous. `grids.py` has three puzzles with their rule and a tempting wrong rule. `code/middle.py` is a small function with weak and strong tests: two wrong versions pass the weak tests 3 of 3. `repo/` is a repository of two files with one bug, its issue, the tests before and after, and four patches. `needle.py` plants a sentence with and without shared words. `chart.py` draws `chart.svg` with one question that needs the picture and one that does not. What came out is in `questions/results.json`.

## Files
| File | What it is |
|---|---|
| card.json | the single source of every invented number; change it here only |
| build_numbers.py | works everything out; writes numbers.json, card_data.js and the tables above |
| check_world.py | works it out a second way, compares texts with counts, runs the question checks |
| gen_course.py | writes the lesson list into world_draw.js from ../course.md |
| build_demo.py, demo.html, check_draw.mjs | every drawing on one page, and its check at six widths in light and dark |

After a change: `python3 build_numbers.py && python3 check_world.py && python3 build_demo.py && node check_draw.mjs <folder outside the repository>`. The question checks that run code need Docker and the image python:3.13-slim.
