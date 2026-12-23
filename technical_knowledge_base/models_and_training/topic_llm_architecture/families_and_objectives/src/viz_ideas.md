# Visuals: built and rejected (scores 0 to 2 per criterion of visuals/choosing.md; doubles counted)

## Built
| visual | where | type | why it earned its place |
|---|---|---|---|
| Mask matrices, four modes on 12 real tokens | Reading 1 | toggle-compare (3) | the whole family split is one matrix; encoder-decoder drawn as T5Gemma 2's fused matrix (score 11) |
| The leak, step by step | Reading 3 | before/after on one checkpoint (1), measured | the same weights before and after 150 leaky steps; ends on real bad output "to to to" (score 13) |
| MTP designs, parallel against sequential | Reading 7 | toggle-compare (3) | one position, two ways to predict t+2, with measured top-1 in the caption (score 10) |
| Joint training on tokens and FLOPs axes | Reading 7 | toggle of the x-axis over recorded runs (4) | the equal-tokens view flatters MTP; the FLOPs view shows the fair control (score 12) |
| Click-a-query mask explorer, 24 tokens | Mask lab | explorer (9) | which keys, which scored positions, what can be cached, for any query and split (score 10) |
| Swapped-mask loss bars, attention-on-next bars | Mask lab | before/after (1), measured | a mask is a training contract; where the leak is learned (layer 1) (score 11) |
| Six objectives on the same 40 tokens | Objective drill | toggle-compare (3) | inputs, targets and loss-term counts side by side, T5 lengths from its arithmetic (score 10) |
| Self-speculative decoding replay, two drafts | MTP lab | before/after on one prompt (1), measured | forwards, accepted and rejected drafts token by token; identical output (score 13) |
| Acceptance to tokens per forward | MTP lab | calculator (8) | defaults at DeepSeek's 85% give 1.85 against their stated 1.8x; measured points on the curve (score 11) |
| AR against diffusion on the same prompt | Diffusion lab | before/after (1), measured | committed, newly committed and still-guessed cells; positions-processed counter shows the FLOPs trade (score 14) |
| Quality against steps, random remasking ticks | Diffusion lab | slider over recorded runs as bars (4) | the speed-quality trade and LLaDA's remasking ablation reproduced in direction (score 11) |
| Fill-in crossover 15/50/90% | Diffusion lab, Reading 4 table | before/after | why MLM masks 15% and why a sampler's first steps are hardest (score 10) |

## 2026-10-23 rebuild: placement
All visuals now live in the Reading tab, beside the claim each proves (the lab tabs were removed):
- Added: **hero**, six families as small multiples (8 by 8 mask matrix, input row, scored row, MTP's second row), static annotated diagram (14): the whiteboard picture of "one block, two dials". Rejected for the hero: the six-family table (kept as a closed reference block; a table does not show what the mask and the scoring look like).
- Moved inline: six-objective view (section 2), swap bars (section 1, replacing the swap table, which is now closed), attention-on-next bars (section 3), fill-in bars (section 4, replacing the table, now closed), draft replay (section 7), diffusion animation and quality bars (section 8).
- Moved into closed blocks: click-a-query explorer and the code that ran (section 1), acceptance calculator and module curves (section 7), adaptation curve (section 8).
- Animations (leak, draft replay, diffusion sampler) no longer start on scroll; they wait for the reader.

## Rejected
- Rebuilding BERT's leak animation, T5's span-corruption and mask animations, Ettin's paired generation, DiffusionGemma's block sampler: they exist on the paper pages; linked instead.
- A from-scratch BERT trained on TinyStories: the BERT and Ettin pages train toy encoders against left-to-right twins; at fixed rate our adapted diffusion model is that encoder.
- A toy encoder-decoder: T5's ablation gaps are fractions of a point at 220M (T5 page's reasoning); a 5M toy would not resolve them.
- Speculative decoding speed in wall-clock on the Mac: counts of forwards are deterministic, timings on a shared CPU are not; the Speculative decoding page owns measured speed.
- A diffusion KV-cache / block-diffusion toy: would need a new sampler and training run for a mechanism the DiffusionGemma page already runs.
- Parameter bills for GLM-4.5 and Qwen3-Next MTP layers: counts are quoted; one bill (DeepSeek-V3) teaches the structure.

## 2026-11-09 rollout: split layout, five 3D stages (renderer v2)
- Built in 3D: Fig. 2 one block, four masks (12 x 12 field of cells on the running sequence, the marked query fed by flows from the keys it may read; step 5 is the measured mask swap as columns, replacing the swap bars); Fig. 4 the leak (the causal wall, the answer flowing in from i+1, attention on i+1 per layer, the training loss every 25 steps, the loss under the causal mask; replaces the 31-frame curve stepper and the attention bars); Fig. 5 encoder-decoder (encoder output as a K/V glass plate feeding every decoder layer through flows; T5 Table 2 as columns; new, the section had no visual); Fig. 6 MTP (trunk, shared head, parallel head against sequential module with Emb(t i+1), draft acceptance, parameters; replaces the 2D pipeline toggle); Fig. 7 the same 48-token continuation written by the causal model and by diffusion at 12 steps (recorded commit order), with token positions processed (new).
- Kept 2D, in splits: the hero (six small multiples read best side by side, all at once), the objectives (40 real tokens must stay readable: now an autoplaying RD.anim stepper with a step list instead of a toggle), the fill-in bars, the joint-training curves (a curve on a switchable axis), the quality bars (a number on an axis), and the two long replays (the MTP draft, 70 to 80 forwards; the diffusion words, up to 48 steps), now widgets the reader drives that open on their last frame.
- Rejected for 3D: the objectives as boxes (the words are the content), the UL2 mixture and the choosing list (a sentence says them), the tables.

## Lesson 11 (2026-12-22): the Reading tab's figures
- Sections 1 to 3: a mask card per objective on lesson 0's toy ("dog bone the"): rows ask, columns may be read, a target per row; static, because the mask is a fixed rule (prefix: the prefix boxed). Section 1 adds the leak as bars (training loss against writing loss, with and without the mask, three runs as ticks); section 2 the fill-a-gap against continue-a-text bars; section 3 the second-half loss bars.
- Section 4: cross-attention by hand as a diagram (encoder tokens above, the decoder token below, line thickness the weight, the vector it brings back).
- Section 5: span corruption on the toy (chips: the encoder's input with its sentinel, the decoder's three targets), and the training curves of the 200-million-token runs (encoder-decoder, three runs, one learning; masked wren for comparison).
- Section 6: the two targets at one place (main and module), and the main-loss bars (plain, with the module, plain with the module's extra computation as tokens).
- Section 7: four small panels, probe accuracy by depth, causal, masked and untrained wren.
- Not built: an animation of training under each mask (the change over time is not the point; the static mask and the measured outcome are).
