# Visuals of lesson 17

One visual per core idea, chosen by what the idea is (`explainer-page/teaching/visual-forms.md`).

| Section | Idea | Visual | Why this form |
|---|---|---|---|
| Opening | the three kinds of row, and why they go wrong | `#rw-open`: two real cases from our runs (a right answer the exact-string checker scored 0; a judge verdict that follows the order) | a real failure first, before any definition |
| 1 Preference pair | a pair teaches the difference | `#rw-pairfig`: one UltraFeedback pair, whole, with its two overall scores | the row itself, read in full |
| 2 Delta learning | a reliable gap beats a good answer | static table of four published results (Geng et al., OLMo 3, SmolLM3, the older page's 73% against 62%) | a comparison of numbers; nothing moves |
| 3 Judge bias | order and length sway the verdict | `#rw-judgefig`: stacked bars per judge (agree, disagree, flipped of 200), then the 7B judge split by which answer is longer | parts of a whole, side by side |
| 4 Verifiable reward | checkers disagree | `#rw-checkfig`: the eight verdict patterns with counts per source; a row opens `#rw-checkex`, real answers of that pattern | a table that leads to the evidence |
| 5 Pass rate and group advantage | 8 rewards become 8 advantages; equal rewards teach nothing | `#rw-grp` stepper (`#sx-grp`, 5 steps): rewards, mean, std, advantages as bars, then a group of 8 right answers | a computation in order: a stepper, not an animation |
| 6 Difficulty filtering | which prompts to keep | `#rw-hist`: histogram of right answers of 8 for our 200 prompts, with buttons for no filter, DAPO and OLMo 3 graying out what each removes | the same data under three rules |
| 7 Environment | where tasks come from | static table: real, semi-synthetic, simulated tools, fully synthetic, with published sets | a classification |
| 8 Grader auditing | three audits, three failures | static table of the three audits and what each found | a comparison |

Advanced keeps the older page's figures alive (rejection-sampling stepper, pair inspector, binarization and length charts, checker lab, pass-rate histograms, code tests, trajectory viewer, root checker table).

Not built: a 3D stage (no depth carries information here); an animated RL loop (the loop is the RL course's; here only the data it reads).
