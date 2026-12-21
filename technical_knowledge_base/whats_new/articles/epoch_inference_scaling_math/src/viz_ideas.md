# Visual ideas: Testing the limits of inference scaling (ids P-epoch_inference_scaling_math.k)

The question the page keeps returning to: at equal budget, which way of spending keeps paying, and how sure can 68 problems make us?

## Built
| id | Visual | Kind | Why |
|---|---|---|---|
| P-epoch_inference_scaling_math.1 | Hero: share solved against spend per problem, log scale, three methods, two stacked panels (GPT-6.2 Astra, GPT-6 Astra), $300 default marked | static step chart, redrawn from the article's Figure 1 data | The article's central result: two curves keep rising per decade, one flattens; labels at the curve ends |
| P-epoch_inference_scaling_math.2 | Fig. 1: one problem's 32 blocks of $300 as separate attempts, one sequence, a simultaneous swarm with a board, on a wall-clock axis | static schematic | Equal spend, different shapes: shows why the swarm finishes in 1/32 of the time and why attempts cannot build on each other |
| P-epoch_inference_scaling_math.3 | Decade table: problems solved at $60/$600/$6,000 (and $96/$960/$9,600) | table | The article's own no-plateau test, made checkable |
| P-epoch_inference_scaling_math.4 | Fig. 2: GPT-6.2 Astra swarm sizes at one budget | static step chart, redrawn from Figure 2 data | Larger swarms beat repeats of smaller ones |
| P-epoch_inference_scaling_math.5 | Fig. 3: four bars with standard errors, GPT-6 Astra at $9,600 against GPT-6.2 Astra at $300 | static bars, redrawn from Figure 4 data | Model progress against inference scaling, with the error bars that make the gap two problems |
| P-epoch_inference_scaling_math.6 | Recount table: solved per run set, article against released records, spend | table | The evidence test of the trust section |

## Rejected
| Idea | Reason |
|---|---|
| A budget slider reading each curve's count | The decade table says the same with three columns; a slider adds motion and no information. |
| Redraw Figure 5 (cost box plots) | One sentence with the two extremes ($7.80 to $17.40, $19.20 to $199.10) carries the point; the box plot would be a second chart for a minor finding. |
| Redraw Figure 3 (tree and leader swarms) | Both comparisons are "no clear difference" at 3 problems or 16 easy problems; the numbers in text suffice. |
| An item-response S-curve toy | The footnote's model is a paragraph; fitting it would need difficulty estimates the article does not publish. |
