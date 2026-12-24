# Embedding models: visual ideas

The question the page keeps returning to: what decides where a text lands in the vector space (architecture, pooling, training, prompts, truncation), and how do you know, on your own data, that one model or one training is better than another?

## Built
| # | Idea | Why it earns its place | Data | Placement |
|---|---|---|---|---|
| E1 | One real claim through three models, step by step (tokens, hidden states, pooling, normalisation, cosine), with a toggle running the same hidden states through a wrong pooling (before/after) | Pooling is the only part of "an embedding model" that is not a transformer; the wrong-pooling toggle shows that nothing fails while the numbers stop meaning anything | e_anim.py (real weights, CPU) | Reading 1 |
| E2 | Pooling table: modules, pooling, dims, vector lengths, difference to encode() | Proves the code reading: five models rebuilt by hand, identical | e_pooling.py | Reading 1 |
| E3 | Who gets pushed: softmax weight on each negative of a real batch row, temperature slider, hard negative toggle | The parent shows the loss; this shows where its gradient goes, which is what the temperature really changes | parent's contrastive.json | Reading 4; removed 2026-10-19 (overlap fix): Contrastive and self-supervised learning owns InfoNCE's gradient split (its One real batch tab); Reading 4 links it |
| E4 | False-negative bars and real examples (two models agree on an unlabelled abstract) | Turns "false negatives exist" into a rate and readable cases | e_mine.py | Reading 5 |
| E5 | Fine-tune results: every seed a dot, starting model as a line, SciFact and NFCorpus | Shows effect against seed noise and transfer | e_train.py, e_ftstats.py | Reading 6 |
| E6 | Training lab: exact cosines around one claim (radius = 1 - cos, fixed angles), every 4 steps, two training arms on the same points (before/after), margins of all 12 claims | The contrastive-training animation the brief asks for, without a lying 2-D projection (the parent measured PCA keeps 0 to 3 of 10 neighbours) | e_train.py snapshots, e_lab.py | own tab |
| E7 | Prefix effects as paired intervals against the documented setting, two sets | The direction and the noise in one picture | e_prefix.py | Reading 7 |
| E8 | Document lengths per tokenizer and evidence position against token limits | Shows why a 256-token model misses evidence in abstracts | e_long.py stats | Reading 9 |
| E9 | Same models across three sets, intervals, lines crossing | Domain shift on one screen | e_choose.py | Reading 10 |
| E10 | MTEB scatter: 149 models, average against SciFact or NFCorpus, setup models labelled | The rank-transfer question measured | e_mteb.py | Reading 11 |
| E11 | Subsample stability: same winner and same order against number of labelled queries | How many queries you need depends on the gap | e_choose.py | Reading 12 |
| E12 | Model chooser: intervals, paired difference to the best, limits on latency and bytes, tied group, subsample stats | The protocol as a tool | e_choose.py + parent's models.json | own tab |
| E13 | Four predict-then-reveal drills | Belief before evidence | facts | Reading 1, 7, 11, 12 |

## 2026-10-24 rebuild (teaching contract)
| # | Idea | Kind | Placement |
|---|---|---|---|
| E14 | Hero: query and document through the same model separately, meeting only at the cosine; each part labelled with the section that owns it (static annotated diagram, real claim and abstract) | structure | top of Reading |
| E15 | The similarity worked example drawn as 2-D vectors (q, d1, d2, d3, unit arc), values on the figure | static diagram | section 2 |
| E16 | One training batch as a similarity matrix: diagonal positives, in-batch negatives, mined hard negatives, a masked duplicate (illustrative B = 4) | static diagram | section 3 |
| E17 | Smaller vectors: share-of-dimensions slider and precision switch over the parent's mrl_quant.json; Qwen3 (Matryoshka-trained) against bge-small (not) and gte-modernbert (not stated), defaults land on the parent's 98% / 95% / 94% / 81% by construction from the same file | slider over recorded runs | moved to lesson 6, Advanced A3 (2026-12-24); before that section 7 (replaces the rejection below: this page now owns Matryoshka and quantised embeddings) |
| E6, E12 | Training lab and Model chooser moved from tabs into Reading sections 5 and 11 (each explains one mechanism); the chooser's subsample readout dropped (E11 carries it) | moved | Reading |
| E2, E13 | Pooling table and code moved into a closed block; predict drills kept (four, plus one new in section 7) | | |


- (Reversed 2026-10-24, see E17.) A truncation and quantization explorer: the parent's Vector search lab already has one on the same Qwen3 vectors. OWNERS now gives Matryoshka and quantised embeddings to this page, so it draws the explorer from the parent's committed output; the parent should link here.
- A 2-D (PCA, t-SNE or UMAP) before/after map of the fine-tune: projections distort neighbours (the parent measured it); the radial view is exact.
- An InfoNCE loss widget: the parent has it (live batch, temperature slider); E3 shows the gradient side instead.
- Hosted-model landscape table: the parent's Tool map owns it.
- A multilingual comparison: no multilingual labelled set in the running example; said in Reading 10.
- Animating the gradient cache: a checked equality (relative difference 1e-06) is clearer than an animation.

## What the methodology lacked
A rule for results that need a shared GPU slot: build the visual against a toy run in a development mode that can never ship (here `EMB_DEV=1` and a check that fails if development data is embedded), and show a visible "pending run" marker in its place, never a guess.

## Lesson 3 (2026-12-23)
- Built: the plane with true cosines on its lines; two real numbers as arrows; "weight" before and after the network; pooling 25 rows into one (animation); the search loop (animation); one square per claim (words, meaning, both, neither); the abstract's tokens with the cut; three models on one cosine scale; two passages glued into one.
- Not built: attention between the tokens (the architecture course owns it); a slider over the number of vector entries used (the small table says it); a 3D point cloud (depth would carry no information that the cosines do not).
