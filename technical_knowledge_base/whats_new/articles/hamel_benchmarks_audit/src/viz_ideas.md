# Visual ideas: Lies, Damned Lies, and AI Benchmarks (ids P-hamel_benchmarks_audit.k)

The question the page keeps returning to: where between the task and the leaderboard did each score go wrong, and how much does that tell us?

## Built
| id | Visual | Kind | Why |
|---|---|---|---|
| P-hamel_benchmarks_audit.1 | Hero: the score's path in five steps (prompt, agent and harness, grader, answer key, reporting), the eleven findings placed at their step | static annotated diagram | The post's recap as structure: each finding is a different step failing, which is the argument |
| P-hamel_benchmarks_audit.2 | Fig. 1: the post's 19 Epoch reviews (12 Flawed, 7 Verified) against Epoch's whole list on 21 December (16, 10, 10 of 36) | two stacked bars | The evidence judgement in one picture: the post's list is a selection |
| P-hamel_benchmarks_audit.3 | Fig. 2: a trace viewer, schematic (task and hidden tests, steps, verdict and the check behind it) | static schematic | Makes the new term concrete; labelled a schematic, not the authors' screenshot (no reuse licence) |
| P-hamel_benchmarks_audit.4 | Fig. 3: RTEB query 00063's ranked list and the task's 1,856 of 1,998 duplicated documents | static diagram plus bar | Shows why the right answer scores 0.631 (1/log2 3) and how common the trap is; recomputed from the dataset |
| P-hamel_benchmarks_audit.5 | Fig. 4: GDPx, three Opus 5.5 attempts against their mean, and three Argon runs against the 480-minute limit | static bars | The two reporting faults read from the published rollouts |

## Rejected
| Idea | Reason |
|---|---|
| The post's trace screenshots | No reuse licence stated; the schematic and the recomputed figures carry what they show. |
| A reweighting slider for the AA index (the post's footnote 1 playground) | Index weights and versions are the benchmarks root's subject, and the post links a playground; on this page it would teach an aside. |
| An OfficeQA grader toy (type an answer, see the regex's numbers) | Tempting and cheap, but one sentence with four parsed strings says it completely; a toy would run the grader's logic as ours. |
