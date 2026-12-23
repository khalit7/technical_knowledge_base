# Lesson 6 plan: Sharing keys and values: GQA and MLA (2026-12-22)

Course plan: `~/kb_data/llm_architecture/review_work/decisions.md`, row 6 ("Cheaper attention: GQA and MLA", built from this page).
Running world: robin (27.4M, 8 blocks, 8 heads of 64, width 512, MHA) and the guest Qwen2.5-0.5B-Instruct (24 blocks, 14 query heads,
2 key-value heads of 64, width 896, RoPE). Toy: lesson 0's three words, rows "dog" (0, 2), "bone" (2, 0), "the" (1, 0); heads of width 1
(lesson 2). Small trained models: wren (5.9M, 8 heads of 32, width 256), three seeds per kind.

## Opening
- Last lesson (5, Position): RoPE turns each query and key by its place, so a score depends on distance. Lesson 2: every head makes its own
  key and value for every token.
- This lesson: when a model writes, it keeps every earlier token's keys and values (the KV cache, inference lesson 1) and reads all of
  them for each new token. The question: on the guest, how many bytes is that per token, and which of it is really needed?
- At the end: count a cache by hand from a config, say what MQA, GQA and MLA keep and what each gives up, absorb an up-projection by
  hand, say why RoPE needs its own small key in MLA, and say what grouped heads do once trained.
- Core ideas (7): the KV cache size per token; multi-query attention; grouped-query attention; what sharing costs; multi-head latent
  attention; absorption and the decoupled RoPE key; what sharing does once trained.

## Sections (question; worked instance; idea; formula and code; wrong idea; check; recap)
1. **KV cache size per token: what does one token leave behind?** Toy: 2 heads x (key + value) = 4 numbers from a row of 2. robin:
   8 x 2 x 8 x 64 = 8,192 numbers, 16 KiB in bf16; per layer 1,024 numbers from a 512-number row. The guest: 24 x 2 x 2 x 64 = 12 KiB;
   with one key-value head per query head 84 KiB; at its 32,768-token window 384 MiB against 2.6 GiB. Formula: layers x 2 x key-value
   heads x head width x bytes. Wrong idea: the cache stores the tokens (it stores what every layer made from them). Figure: numbers kept
   per layer against the row. Slogan: the cache is per layer, per head, per token.
2. **Multi-query attention: one key and one value for all heads.** Toy: queries (2, 0) and (-2, 0) share key (1, -1) and value (1, 0):
   0.881 on "bone" (brings back 1.880) and 0.997 on "dog" (0.003); 2 numbers kept instead of 4. Lost: lesson 2's head 2 (tables (0, 1))
   brought back 0.667 of "dog"'s second number; with the shared tables no head can fetch a second number. Wrong idea: sharing keys
   forces heads to look at the same place. Check: what does lesson 2's head 2 bring back with the shared key and value? (1.0.)
   Figure: stepper.
3. **Grouped-query attention: a few key-value heads, each shared by a group.** Toy: two groups of two (group 2 is lesson 2's head 2's
   key and value): 4 kept instead of 8. The guest: 14 query heads in 2 groups of 7 (its config); Llama 3.1 8B 32 in 8 groups of 4.
   Code: keys (B, 2, T, 64); repeat_interleave(7, dim=1), or a view of the queries as (B, 2, 7, T, 64); the cache keeps 2. Wrong idea:
   GQA is a serving setting (it is fixed at training). Figure: static, the guest's heads wired to two key-value heads.
4. **What sharing costs.** wren, 3 seeds each: MHA, GQA-4, GQA-2, MQA (and MLA with a 64 latent for section 5), held-out loss with the
   seed spread and the learned numbers. Published: DeepSeek-V2 Table 8 (7B dense, 1.33T tokens: MMLU 45.2 / 41.2 / 37.9); GQA paper
   Table 1 (T5-XXL uptrained 5%: 47.2 / 47.1 / 46.6, 1.51 / 0.28 / 0.24 s). Uptraining: wren MHA averaged into GQA-2 and MQA, loss before and
   after 5% more steps, beside MHA trained the same extra steps. Rule: no claim smaller than the seed spread.
5. **Multi-head latent attention: keys and values rebuilt from one small latent.** Names: latent, down-projection, up-projection.
   Toy: latent c = first - second (dog -2, bone 2, the 1); head 1 rebuilds key and value as c, head 2 as -c; 1 number kept. Why it can
   work: keys and values are made from the row by fixed tables, so they hold no more than the row; measured: project robin's and the
   guest's keys and values onto fewer directions, no training, loss on held-out text. DeepSeek-V3: 512 + 64 = 576 against 32,768.
   Formula c = W_DKV x; k_h = W_UK^h c; v_h = W_UV^h c. Wrong idea: the latent is a compressed copy of the cache made after training (it
   is learned).
6. **Absorption and the decoupled RoPE key.** Names: absorption, decoupled RoPE key. Toy: head 2's up-projection -1 moves onto the query:
   -2 scored against c gives the same 4, -4, -2. RoPE trap by hand: a quarter turn per place; the number between query and latent is -2, 0,
   2 for the three words (depends on distance): no single folded query. Fix: content score from the unrotated latent plus a small position
   key shared by all heads: -4 + (-2), 4 + 0, 2 + 1. Measured: absorbed equals naive on a trained wren MLA with RoPE. Figure 4 (kept):
   DeepSeek-V3 before/after.
7. **What sharing does once trained.** The guest: do heads of one group look at the same tokens? overlap within groups against across
   groups (control), with and without the first token; swap a head's output for its groupmate's against another group's head and against
   switching it off. Published: what MLA's latent keeps (Through the Bottleneck, 2607.23054, a 114M model, preprint: identity kept,
   position left to the RoPE key); keys of trained models lie in few directions (Loki, 2406.02542). How far to trust.

## Summary for later; still open
Table of the seven ideas. Still open: every variant here still keeps one entry per token, so the cache grows with the text; lesson 7
(Long context: windows and sparse attention) keeps fewer entries.

## Advanced
The whole older Reading tab (A0 to A8, ids kept); Fig. 4 moved to section 6. Windows, sparse attention, V4, sinks, decode cost per
layer: lesson 7 (sinks and gates already in lessons 2 and 4).

## Terms and symbols (where defined)
KV cache (opening), bytes per token, bf16 (1), key-value head (1), head width d_h (1), query head (2), MQA (2), group, GQA (3),
H, H_kv (3), uptraining (4), seed spread (4), latent c, d_c, down-projection W_DKV, up-projections W_UK, W_UV (5), absorption, q̃ (6),
RoPE (6, lesson 5), decoupled RoPE key k^R, d_r (6), prefill, decode (6), overlap (7), sink (7, lesson 2).
