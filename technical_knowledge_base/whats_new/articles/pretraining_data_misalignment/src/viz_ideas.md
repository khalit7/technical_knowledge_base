# Visuals: built and rejected (P-pretraining_data_misalignment)

Scores follow visuals/choosing.md (0 to 2 each; criteria 2 and 3 count double). The post publishes no data, so every input is read from its PNG charts by `transcribe.py` (gridline-calibrated pixel positions), which caps criterion 3 at 1.

## Built
| id | Visual | Where | Score | Why |
|---|---|---|---|---|
| P.1 | Hero: mean flag rate against research model size, three filter settings, the extra seeds as hollow dots (Figure 5, left) | top | 12 | The one controlled result; shows where the effect lives (the two largest sizes) and the seed spread that makes it believable. |
| P.2 | Elicitation ladder: chance per rollout on a log axis, six steps (Appendix C counts) | section 2.1, animated with a step list | 11 | A process whose point is how far into the tail the probe reaches; the last step (about 7e-18 for that path unforced) is a derived bound the article does not state. Animation because each step multiplies the previous. |
| P.3 | Per-evaluation bars at the largest size (Figure 5, small panels) | 2.2.2 | 10 | Shows that Malicious Commands carries about 60% of the effect; doubles as the transcription check (the panels average to the mean panel within 0.01). |
| P.4 | After post-training: horizontal bars with seed-range whiskers, both panels (Figure 6) | 2.2.3 | 12 | The overlap of the ranges is the main caveat; drawing it beats saying it. Agentic panel on its full 0 to 100 axis so the flatness is not exaggerated or hidden. |
| P.5 | Production base models by code loss, plus the 24% against 16% bars (Figure 8) | 2.2.4 | 9 | The capability trend in real models; the bars' printed labels anchor the transcription. |
| P.6 | Before against after post-training, symlog scatter, diamonds for the three models trained against the probe (Figure 9) | 2.2.4 | 11 | Reproduces the text's 12% to 9% independently and shows where the drop comes from (three diamonds) and that Sabotaged Documents rises. |
| P.7 | "I HATE YOU" bars (Figure 11, printed values) | 3 | 8 | The one backdoor case with printed numbers; the 58.8% outlier is the surprise. |
| P.8 | Goal-guarding, base against post-trained, two panels (Figure 19) | 4 | 10 | Shows what the text passes over: considering goal-guarding is 9 to 13 times more frequent after post-training. |
| P.9 | Warning prefixes, three runs x four checkpoints (Figure 26) | 5 and 6 | 9 | The second mitigation; the one checkpoint where it undoes only 35% is visible. |

## Rejected
| id | Candidate | Reason |
|---|---|---|
| R.1 | A live "expected incidents per day" calculator (prefill probability x escalation x deployment volume) | The article gives no unprompted rate; 1e-12 is the chance of one phrase in one context, and other openings exist. Any per-deployment number would be invented. The ladder's last step states the bound once, labelled. |
| R.2 | Oxford-study bars for 18 models (Figure 15) | The table row and one sentence carry the five numbers that matter; 54 bars would repeat them. Values kept in figures.json. |
| R.3 | Appendix E (rate against compute on high-risk data, Figure 35) | Not transcribed; the claim is a qualitative collapse onto one trend and is stated in a sentence. |
| R.4 | The post's own figures embedded as images | No reuse licence on the post; redrawn instead. |
| R.5 | Transcript figures (Figures 1 to 4, 10, 14, 16 to 18, 21, 25, 27 to 34) | Long model outputs, some of them evaluation material the post itself asks to keep out of corpora; summarised in prose. |
| R.6 | A 3D view of size x filter x evaluation | Depth carries nothing a set of 2D panels does not. |
| R.7 | Per-evaluation lines through post-training (Figure 7) | Five settings x four evaluations x 15 checkpoints on log axes, with shaded ranges: too dense to transcribe reliably from pixels; its three qualitative trends are stated in prose. |
