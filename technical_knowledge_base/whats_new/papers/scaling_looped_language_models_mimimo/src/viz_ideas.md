# Visual ideas: Scaling Looped Language Models (MiMiMo)

Scored with `.claude/skills/explainer-page/visuals/choosing.md` (0 to 2 each; reproduces a source figure and inputs public count double). Ids `P-scaling_looped_language_models_mimimo.<k>`.

## Built
| Id | Visual | Kind | Score | Why |
|---|---|---|---|---|
| .1 | Fig. 1 hero: five models as rows of layer executions, coloured by weight set, total parameters as bars to scale | static annotated, drawn to scale | 12 | the paper's whiteboard figure (its Figure 2b) redrawn; every later comparison is between these rows; the 0.74% against 38.2% is visible as length |
| .2 | Fig. 2: one looped layer in two passes, 384-expert grid, two routers, then sizes to scale and upcycling's second grid | stepper (RD.anim, 4 steps) | 11 | what is tied and what is copied is the paper's method; the 12.08B against 0.24B per layer makes "experts are 98%" concrete. Picks illustrative, sizes computed |
| .3 | Fig. 3: five models at 67B or 87B, six metrics, binomial whiskers on pass rates | widget (two segmented controls) | 12 | Table E.1 as a scoreboard; the whiskers show that the top three are not separated |
| .4 | Fig. 4: loop minus vanilla in training, validation and held-out loss over the five SFT checkpoints | animation (RD.anim, 5 steps) | 13 | the change is the point: the training curve crossing above zero while validation pulls away is the self-regularisation claim |
| .5 | Fig. 5: every model minus vanilla, three runs by three losses | widget | 13 | Tables E.1 to E.3 redrawn; shows upcycling and the 18-layer model overfitting the repeated sources, and (held-out mode) still beating vanilla there |
| .6 | Fig. 6: tokens, requests, both-solved tokens, and layer executions per rollout | toggle-compare | 12 | the derived "layer executions" mode is the page's main correction: 1.00x on DeepSWE |

## Rejected
| Id | Idea | Why not |
|---|---|---|
| .7 | A toy looped MoE trained live in the page (expert-tied against model loop against upcycling on a repeated synthetic set) | the paper's claims are about a 700B fine-tune and 24B runs on real data; a toy would show whatever its data was built to show (paper.md's lesson on toys that confirm by construction) and cost hours; the tables carry the evidence |
| .8 | 3D stack of the 69 layer executions | a flat row of cells reads the same (three-d.md test fails) |
| .9 | Embedding the paper's Figures 1, 2 or 6 | arXiv perpetual non-exclusive licence gives no redistribution rights; Figure 2b is redrawn as Fig. 1, the curves rebuilt from Tables E.1 to E.3 |
| .10 | Figure 6b and 7c curves (gain by repetition group, copy distance over training) | image-only, no table; only the values printed in the text are quoted (never read curves by eye) |
| .11 | A KV-cache calculator for the looped block | the paper gives no serving configuration; looped-block cache sizing is owned by the Test-time compute page and the Raschka article page |
| .12 | A separate end-of-run bar chart for Figure 8c | its six numbers fit in Fig. 5's caption and the text; a chart of six numbers with nothing to move |
