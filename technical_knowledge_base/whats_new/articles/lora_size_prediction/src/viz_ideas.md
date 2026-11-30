# Visual ideas: Predicting LoRA size for any dataset (P-lora_size_prediction)

Scored as in `.claude/skills/explainer-page/visuals/choosing.md` (0 to 2 each; defaults-reproduce and public-inputs count double).

## Built
| Id | Visual | Score | Why |
|---|---|---|---|
| P-lora_size_prediction.1 | Hero: the mlp[23] synthetic capacity curve with GSM8K read off it (measure, read, check) | 13 | The whole method in one picture, on the post's own data (Figure 8); the closest of its 15 matches, labelled as such. |
| P-lora_size_prediction.2 | Live C(r) for v_proj 512 x 1024: one rank slider, closed form computed in the browser, low-rank line, Wilks limit, the post's 7 measured runs | 16 | Recomputes a published figure from m, n, r only; defaults land on Figure 3's rank-128 panel (23.9 KB, 0.97 bits/param), independently; checked against recompute.py at 10 ranks. |
| P-lora_size_prediction.3 | Figure 4 redrawn as bars split into "stored at 16k steps" and "added by the extrapolation", with the theory tick | 12 | Shows the super-additivity and, in the same picture, how much of the headline 3.3 is fitted rather than trained (not visible in the post). |
| P-lora_size_prediction.4 | Figure 7 redrawn as slopes with 95% intervals against the line 1 | 10 | The post shows one panel (ratio 1.00); the data's slopes show 1 holds only for one matrix. |
| P-lora_size_prediction.5 | Figure 8 redrawn as per-dataset rank error with a 5% band | 14 | The post's log-log plot hides a 47% error; the error view makes "5 of 15 within 5%, 13 too high" visible. |

## Rejected
| Idea | Reason |
|---|---|
| A stepper of reverse arithmetic coding (bits to interval to tokens) | Arithmetic coding is owned and animated by the Information theory page (section 7); linked instead. |
| Log-log scatter of predicted against measured rank (the post's own form) | Built first, replaced: on log axes every point looks on the line, which is the misreading the page corrects. |
| Figure 5 and Figure 6 redrawn (stored against dataset size by rank and by steps) | Their message is two sentences with numbers; a chart would repeat the prose. |
| Figure 9 (tokens against bits) as a chart | A table row per dataset (closed block) carries it; bits per token are in the prose. |
| Monte Carlo C(r) in the browser | SVDs of 512 x 1024 on page load would be slow; the closed form agrees within 0.42% (recompute.py) and computes instantly. |
| Embedding the post's figures | No licence stated; redrawn from the embedded data instead. |
