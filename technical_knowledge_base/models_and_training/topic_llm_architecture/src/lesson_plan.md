# Lesson plan: 0, One sentence through a whole model

Question: what happens to one sentence between going in as text and coming out as a guess at the next word?
World: robin (27.4M storyteller) on "The dog wanted the bone, so Tim threw the"; a toy of width 2 run by hand through sections 1 to 5; guest Qwen2.5-0.5B-Instruct in section 6.
Why this sentence: "bone" 0.45 against "ball" 0.39, so the habit and the context are both visible all the way through (with "ball" in the sentence they agree and nothing can be told apart).

| # | Core idea | New names | By hand | Lesson that teaches it |
|---|---|---|---|---|
| 1 | The embedding | token, vector, width (token id in passing) | the row (1, 0) | 1 and 5 |
| 2 | Attention | attention weight, head, causal | 0.090, 0.665, 0.245 | 2 |
| 3 | The feed-forward layer | hidden unit | 2.395, one unit asleep | 3 |
| 4 | The residual stream | block, normalisation | (3.773, 0.18) | 4 |
| 5 | The output layer | vocabulary, logits | bone 0.977 | 11 |
| 6 | The logit lens (what the whole model does once trained) | translator | -- | 12 |

Left out on purpose: queries, keys and values by name (one clause), the KV cache (one line and a link), GQA, MLA, experts, modern variants.
