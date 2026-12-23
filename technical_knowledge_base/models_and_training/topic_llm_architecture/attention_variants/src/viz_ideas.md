# Attention variants: visuals built and rejected (2026-10-19)

Central question: what does each design keep per token, what does a decoded token read, and what does the model give up?
Scores 0 to 2 on the skill's eight criteria (2 and 3 count double), minus build cost.

## Built
| Visual | Where | Type | Score | Why |
|---|---|---|---|---|
| Variance of trained MHA keys and values against directions kept, per layer | Reading s2 | measured lines | 12 | Turns "sharing costs little" into a measurement; leads to MLA as a factorisation |
| Conversions without training: head averaging, projection, uptraining, trained from scratch | Reading s2 | measured bars, with predict-then-reveal | 13 | Corrects the belief that averaging heads is a conversion; tests the GQA paper's recipe at toy scale |
| Absorbed vs naive MLA on the trained at_mla, and the RoPE trap | Reading s3 | table of measured errors | 12 | The derivation checked numerically, as the brief asked |
| Three ways to decode MLA: bytes, FLOPs, FLOPs per byte (tiny and DeepSeek-V3 shapes) | Reading s3 | calculation table + drill | 11 | Why absorption matters and why MLA sits near the H100 balance point |
| MLA investigation: held-out loss bars and learning curves for latent and RoPE-key sizes | Reading s3 | measured | 12 | Answers the lab's open question cheaply (three runs) |
| Window sweep: loss for W 16 to 256, interleaves, and the full model served with windows; loss by position | Reading s4 | measured bars and lines, drill | 12 | The window-size sweep the brief asked for, with train-test mismatch beside it |
| Sink ablation table (plain, learned sink, output gate): weights, gates, residual peaks, ablations, windowed serving | Reading s6 | measured table | 12 | The sink ablation the brief asked for, plus the gate |
| One head before and after its sink, stepping through query positions | Reading s6 | before/after animation on the same input | 13 | Shows where weight goes when the softmax must sum to 1 |
| Cache ladder: eleven configs, held / read / FLOPs per decoded token, FLOPs per byte, context slider | Cache ladder tab | calculator over real configs (type 8), checked equal to CC.cache | 15 | Reads and arithmetic intensity are absent from the root and gallery |
| Two-rung decode race at H100 roofline speeds | Cache ladder tab | before/after animation | 12 | Makes memory-bound vs compute-bound visible for any pair |
| Which keys are read: SmolLM2 real attention under full / window / sink+window / top-k / blocks | Keys tab | explorer on real weights (type 7) | 13 | The which-tokens-are-attended explorer of the brief, with kept-mass counters |
| Stacked-window reach, all-local vs 2 : 1, layer by layer | Keys tab | before/after animation | 11 | Explains "theoretical span" and why interleaves exist |
| Top-k / block / window mass per layer, SmolLM2 and tiny GPT | Keys tab | measured table | 11 | The measured premise of DSA and NSA |
| Seven design questions with computed reveals | Design drill tab | predict-then-reveal | 11 | The design drill of the brief; arithmetic from the ladder code |

## Rejected
| Visual | Why rejected |
|---|---|
| MLA step-by-step animation | The DeepSeek page owns it (Khalid's favourite); linked. |
| Another KV-cache sizing calculator with batch and GPU | The root's Attention lab has it; the ladder adds reads and FLOPs instead. |
| Per-layer strips of real models | The gallery child and the root's Architecture map own them. |
| NSA or DSA trained on the tiny GPT | At 256 tokens there is nothing to skip; speed needs CUDA kernels. The oracle top-k on SmolLM2 shows the premise. |
| Differential attention trained on the tiny GPT | Its gains are reported at billions of parameters; the tiny model's attention is mostly local, so there is little noise to cancel. Published numbers instead. |
| A V4 compression animation | The DeepSeek page derives V4's cache; the ladder places it beside the others. |
| SmolLM2 served with each variant | SmolLM2 was trained with full attention; running it under DSA or windows measures mismatch, not the variant. The explorer reports kept mass instead, and the Long context child measures eviction. |

## Rebuild of 2026-10-23 (teaching contract pilot)
| Visual | Where | Type | Why |
|---|---|---|---|
| What each variant caches per token per layer, beside what the next token reads | top (hero) | static annotated diagram (type 14), to scale | the whiteboard picture of the whole subject: entry size against tokens kept and read |
| Four caches, one sequence (MHA against GQA-4, GQA-2, MQA, MLA, window) | Reading s2 | before/after (type 1), moved from the root's Attention lab | the GQA grouping and the shrinking cache seen on the same 16 tokens; this page now owns the mechanism |
| MLA explainer: one token through one layer, MLA against MHA | Reading s3 | before/after (type 1), moved from the DeepSeek page | Khalid's reference animation; now paused until the reader starts it |
| NSA's three branches and gates | Reading s5 | static annotated diagram (type 14), new | structure, not a process; the audit flagged it missing |
| DSA: score, top-k, read, reads at scale, training stages | Reading s5 | stepper (type 15) on real SmolLM2 attention, new | a process; real data instead of an illustration (oracle indexer, labelled) |
| V4 CSA and HCA: merge, window, select or read all | Reading s5 | stepper (type 15) with a mode switch, new | a process; the audit flagged it missing |
| Stacked-window reach | Reading s4 | stepper, moved from the keys tab | beside the claim it proves |
| Per-layer decode cost: read and FLOPs per byte for 16 layer types | Reading s7 | one slider (context), from the old Cache ladder | per layer (the mechanism), not per sequence (Long context owns sizing) |

Removed: the two-rung decode race (its point, memory-bound against near the balance point, is carried by the FLOPs per byte bars and one sentence); the Cache ladder's "cache held per sequence" mode (whole-model sizing belongs to Long context); the DeepSeek page's MLA prefill/decode toggle and GQA-groups slider were not moved (the MLA explainer's steps 5 and 6 and the "576 = 2 x 2.25 x 128" sentence carry them).

## 2026-11-09 (split layout and 3D rollout)
Built as 3D stages: hero (entry per token to scale, read or not), the KV cache as bricks of layers by KV heads per token, GQA query plates sharing KV plates, the MLA before/after, the window staircase, DSA as a bar field on SmolLM2's attention, sinks (token 0 by layer, eviction, learned sink, gate).
Kept 2D: NSA's branch diagram (static structure), the V4 stepper (a flat timeline of blocks), the key/value spectrum (curves on a log axis), the per-layer decode-cost rows (bytes over three orders of magnitude, a slider), the keys explorer tab (reader-driven).
Rejected: decode cost as 3D columns (2 GiB against 16 MiB is unreadable on a linear height; log heights in 3D mislead); two side-by-side window stacks (the upper plates hid the lower ones; replaced by one staircase that changes design at step 4).

## Lesson 6 (2026-12-22, the course rebuild)
Each core idea of the Reading tab has one visual beside it, chosen by what the idea is:
- 1 Cache size: bars, numbers kept per token per layer against the width of the vector they come from (robin, the guest, the guest as MHA, dashed). A static comparison of three sizes; nothing moves.
- 2 MQA: a stepper on lesson 2's toy (5 steps), because the point is a sequence: two queries meet the same keys, look at different words, and bring back the same kind of thing.
- 3 GQA: a static wiring diagram of the guest's layer (14 query heads to 2 key-value heads).
- 4 Cost: dot plot of wren's held-out loss, three seeds per design, mean as a bar (the spread is the point next to the gaps); before/after bars for uptraining with MHA as the control.
- 5 MLA: line charts of held-out loss against directions kept (robin, the guest), the dashed untouched model as the reference.
- 6 Absorption and the RoPE key: Fig. 4 kept (the 3D stage from the DeepSeek page, Khalid's favourite), moved here from the old section 3, with its step lists reworded to the lesson's terms. Kept rather than rebuilt: it already shows the one thing a 2D drawing cannot show at once, the 576-number entry beside the 32,768 numbers rebuilt and thrown away, to the same scale, and its two modes (prefill, decode) are exactly the lesson's absorbed and rebuilding ways.
- 7 Once trained: overlap by layer (same group against different groups, first token left out) and swap-test bars on the two story sets.
Ideas not built: an interactive "pick H and H_kv" calculator (the root's Config calculator already does it); an animated absorption (the hand computation in the text is shorter than any animation of it).
