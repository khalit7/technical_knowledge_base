# How this page is built

`bash build.sh` assembles `../index.html` from `parts/`. It first runs `lesson10/make_l10_data.py`, which reads the recorded outputs in `lesson10/out/` and `inputs/configs.json` and writes `parts/22_js_l10_data.js` (the figures' data, `window.L10D`) and `lesson10/out/prose.json`; every `@@key@@` in the parts is filled from that file, and a key with no recorded value stops the build. Links: `{{text|n:<notion id>}}`.

Parts: `10_header.html`; Reading tab `20_read_a.html` (opening) to `20_read_h.html` (summary), `20_read_z.html` closes it; `27_js_l10_figs.js` draws the Reading figures (and the section 1 stepper), `21_js_rd_common.js` is lesson 9's copy of the shared step-animation code; Advanced tab `30_tab_adv_a.html` with its tables from `28_js_l10_adv.js`; Further reading `39_tab_more.html`.

## Lesson 10, 2026-12-22 (new page)

Course plan: `~/kb_data/llm_architecture/review_work/decisions.md`, row 10. Plan: `lesson_plan.md`.

Reading 26 min, plus 4 in closed asides (230 words a minute, html_utils/audit_pages); Advanced 12 min. Ledger: 377 units, 284 core, 93 depth, 0 fat (a new page; nothing condensed). In Advanced, not in the Reading tab: Zamba's shared block, side-by-side hybrids, Samba's passkey and phonebook, the full Kimi, Jamba and Waleffe tables, Dubovikov et al. in detail (including the convolution feeding the copying heads), every wren run and the story-repeat table, Granite per block and per head set, the copy score against Wu et al.'s retrieval score. Checks: term_order 0 problems, checkpage fail=0, verify_layout (only file:// fetches of the buddy's search index), check_l10.py all OK, screenshots at 1400 light and 390 dark read.

### Runs (all scripts and outputs in `lesson10/`)

| Script | What | Output |
|---|---|---|
| `train_wren10.py` | 8-block wren (width 256, 8 heads of 32), lesson 2's recipe (50M tokens, 3,051 steps, AdamW 3e-3, 16-bit); patterns attn, gate (lesson 9's gated layer everywhere), r4 (gggaggga), r8mid (ggggaggg), r8last, r8first; seeds 0 to 2 | `out/runs/<name>_s<seed>.json`; weights outside the repo (`~/kb_data/llm_architecture/l10/`) |
| `wren_probe10.py` | split loss (repeated pairs or not), story repeat, random-token copy, name test (d = 16 to 192), copy scores, removal of each block, best 4 heads off against 10 random draws | `out/wren_probe10.json` |
| `copy_three.py` | lesson 9's random-token copying test on Pythia-160M, Mamba-130M, Granite 4.0-H 350M (pinned revisions) | `out/copy_three_<model>.json` |
| `granite_probe.py` | Granite: copying at 64 to 2,048 tokens, head copy scores, each block removed, best 4 and 12 heads off against 10 random draws; stages a, b, c, each one hold of card 1 | `out/granite_probe.json` |
| `cache_math.py` | memory arithmetic: the guest redrawn as hybrids and with local layers, Qwen3-Next, MiniMax-01, Granite | `out/cache_math.json` |
| `fetch_configs.py` | layer patterns of released hybrids from their config.json (revisions recorded) | `inputs/configs.json` |
| `check_l10.py` | every claim the page makes from the runs, checked against the outputs | prints OK or FAIL |

`runs.sh` runs each step on card 1 under the lock `gpu1` (owner arch-l10), each hold under 10 minutes (`gpu1.sh`, from lesson 0, with a longer wait for the lock). One 8-block wren takes 34 s (all attention) to 127 s (all fixed-size) on an RTX 5090.

### What the runs showed

- Held-out loss (3 seeds): all attention 1.813 (1.808 to 1.819), all fixed-size 1.790, one in four 1.775, one in eight at block 5 1.775, at block 8 1.775, at block 1 1.790. Every hybrid seed is below every pure-design seed; attention at block 1 is no better than none.
- Split: attention is better on repeated pairs, the fixed-size layer on new tokens; the hybrid is best on both, in every seed.
- Lesson 9's random-token test does not work on wren (at most 1% copied, any design), and a repeated story does not separate the designs (second copy no better than the first). The name test does: the fixed-size design's benefit falls from 5.70 to 4.14 nats between 16 and 192 tokens; one in four holds 6.47 to 5.67.
- One in four: the best 4 heads by copy score switched off take the name benefit at 128 tokens from 6.00 to 2.00 (random 4: 5.02 to 6.17). One in eight at block 5: removing the attention layer takes it to 0.32 to 0.39 with the same loss cost as removing a middle fixed-size layer.
- Attention at block 1 cannot learn to copy (copy scores at most 27%): no layer below to supply each token's predecessor.
- Granite heads: 16 of 48 score above 50%; the best 4 off leave 63% copying (4 random: 87 to 98%); the best 12 off leave 0% (12 random: 10 to 98%; two random sets also broke it, reason not found); story loss with the best 12 off inside the random range.
- Granite 4.0-H 350M copies 96 to 99% of a repeated random text at 64 to 2,048 tokens (Mamba-130M: 2% at 1,024). Removing one attention block lowers copying to 51 to 98%; removing the Mamba-2 block just below attention blocks 14 and 28 lowers it to 65% and 69%; other Mamba-2 blocks 94 to 98%.

### Review round 1 (2026-12-23)

Cold read, checker and expert reviews; every item verified against the runs or the source first, all applied (none found wrong).
- Section 1 follows lesson 9's new sizing: one S and z per key-value head, 2 per layer, 16,640 bytes (cache_math.py); one in four 0.29 MiB, one in eight 0.33 MiB, equal to the cache at about 98 and 228 tokens. Reading work shrinks with the share only once the cache is the larger part.
- Opening: Pythia and Mamba share data and tokenizer, not makers.
- Section 2: one in four is highest at 16 tokens in every seed (not "close"); the hybrids (both) are best on repeats and new tokens; the split is on 2,000 windows; scale of a nats benefit.
- Section 3: released range is about one in four (Kimi Linear 7 of 27) to one in ten (Granite 4.0-H 1B, 4 of 40, added); Kimi's sweep model (16 layers, 653M activated); Jamba had no all-attention model; Waleffe's best (about 11:1) lies past Kimi's flat range; Wang's 3:1 is linear-to-full.
- Section 4: two-step copy worked on "Zu|bo"; copying and order as two reasons; the short convolution defined; attention first matches none on the loss but not on names and repeats (closed aside, every seed).
- Section 6: on a 500-window subset; the best 4 heads cost ordinary text more than any random 4 in every seed (wren and Granite); Granite's block 11 head 4 (copy score 0) is in every random set that lowers copying (closed aside); all four blocks below attention named (10 and 17 barely matter: "consistent with" two-step copying); "cheapest to lose" scoped: in the attention-last wren, removing attention costs more than any fixed block from 3 on.
- check_l10.py: 48 claims. Main line 5,763 to 5,755 words (per-part count outside closed asides); Reading 26 min plus 5 closed.

### Review round 2 (2026-12-23)

All items verified (tokenizer run, Jamba Table 4, Waleffe section 4.1 and Algorithm 1, Wang section text, Dubovikov Appendix D, the runs) and applied.
- Round 1's "Jamba had no all-attention model" was wrong (Table 4 has one): "In all three sweeps" restored.
- Section 4: " Zubo" is " Z|u|bo" in the course tokenizer (ids 2596, 85, 1313); the worked copy uses it. Dubovikov: "first-stage copying heads", the short convolution defined, the 0.70 to 0.97 measure (swap the lag-1 input, share of the copied token that moves); So far and the summary say "consistent with" / "the evidence suggests". Waleffe's stacks place mixing and MLP layers separately.
- Section 3: Waleffe's 8% counts all layers, MLP included (8B: 4 of 56, 6:1 among mixing layers); "past 15:1" dropped. Wang: all-attention recall reached by 3:1 for most models; recommendation 3:1 to 6:1. Kimi's 653M excludes embeddings.
- Section 6: removal results as two before/after tables (wren one in eight; Granite with all four blocks below attention). Block 11 head 4 is a pointer, not proven (sets held other heads). Removal scope: one in eight with attention in the middle only; attention last and one-in-four's block 8 (seeds 1 and 2) cost more. Best head 88% to 94% is per seed.
- Summary: best 4 off cuts the name benefit 6.00 to 2.00 nats, not to zero. Opening: why Mamba-130M has 24 blocks. Section 1: why per key-value head.
- check_l10.py: 52 claims. Main line 5,755 to 5,812 words (+57).

### Review round 3 (2026-12-23)

All items verified against the runs and sources; two adjusted:
- Waleffe's "slightly better without RoPE" is an average over five long-context tasks (Table 5), not a loss: the page says "on five tasks".
- Wang et al.'s flat "language modelling" is benchmark scores among hybrid ratios (24:1 to 3:1), not a loss and not against all attention: said so; recall "approach or exceed" all attention by 3:1 (sections 4.2, 4.3).
Applied: section 6 per-design removal table (one in eight at block 5 and last, one in four blocks 4 and 8; one-in-four block 4 is the cheapest block in every seed); Granite "no more than its median Mamba-2 block" (12 of 28 cost more); not a controlled comparison in the main line; best 12 heads needed, sufficiency untested; name-benefit rise on removal not studied. Section 4: Waleffe sentence fixed (last mixing layer is Mamba; the 8B ends on an MLP), Dubovikov's heads and measure defined, why block 1 cannot do the first step. Section 3: the three sweeps named, Jamba's Table 4 C4 log-probability (-0.543 all attention, -0.533 hybrids), ratio counting convention. Sections 1 and 2: "keeps only that share", mixing layer in a classic block, 384 MiB from lesson 6, the scored token in the split, 8 blocks against lesson 9's 6.
Found while checking: this lesson's wren uses learned position rows, not RoPE (train_wren10.py); section 4's "Our wren keeps RoPE" corrected.
The Dubovikov box in section 6 and the Samba-Llama detail moved to Advanced and sources. check_l10.py: 60 claims. Main line 5,812 to 5,862 words (+50).

### Review round 4 (2026-12-23)

All items verified; all applied. One needed nothing: section 4 already said attention first still helps names, less than at block 5.
- Section 3: Jamba's metric is log-probability per byte (Table 4 C4; section 6), higher is better; all attention and all Mamba both -0.543, hybrids -0.533. Kimi's all attention and 15:1 are 0.12 and 0.17 above the best; KDA and MLA moved to sources; MiniMax-M2's stated reason in a clause; Wang's "most of the fixed-size layer types tested".
- Section 4: Dubovikov et al. is one plain line, with the method as steps in a closed aside; block 1's keys hold their own token and position; Waleffe's RoPE result is an average over five tasks.
- Section 6: Granite's costliest attention removal 1.703 against the Mamba-2 median 1.698 (12 of 28 cost more); one-in-four rows merged as one model; why blocks 1 and 2 are left out; block 8 costliest in 2 of 3 seeds.
- Opening, sections 1, 2 and 5, summary: per piece, one-in-eight name numbers, two Mamba blocks per attention block, lesson 6's 12 KiB, bytes read per token, GPU, GiB, Gemma keeps RoPE (no fixed-size layer), summary row with its loss ranges.
- The Jamba IMDB box moved to section 2's sources. check_l10.py: 61 claims. Main line 5,862 to 5,841 words (-21).

### Review round 5 (2026-12-23)

All items verified; one adjusted:
- The expert's "block 2 costs more loss than any later block in all 9 runs" is false against attention-last's attention layer (seeds 0 and 1); true against every later fixed-size layer (all 9 runs), which is what the page says. Block 1 is the costliest block in all 9 (2.36 to 2.52); attention-last seed 2's block 2 (1.883) costs more than its attention (1.860), now said.
Applied: section 4 says how a fixed-size layer can do copying's first step (Mamba's short convolution; a fast-forgetting gate), that wren's gated layer has no convolution and its use of the gate was not measured; the Dubovikov aside keeps 0.16 to 0.19 on natural text and the state one to three layers lower. Section 3: one sentence per sweep and what they share; Wang in two sentences; why 0.01 means nothing. Section 6: Granite's best-4 share against 98%, the loss on children's stories, the per-piece against per-token comparison. Section 2: per-piece on average, one in eight named at 192, the story passages and distances. Section 1: 2 x (64 x 64 + 64) x 2. Opening: attention-plus-feed-forward block.
Gemma 2 and 131,072-token sums moved to section 5's sources. check_l10.py: 80 claims. Main line 5,841 to 5,871 words (+30).

### Final polish (2026-12-23)

All items verified and applied (none wrong). Block 1's 2.36 to 2.52 holds for the three designs compared (all attention 2.04 to 2.16, attention first 1.82 to 1.83, all fixed-size not run). Section 6 opens with one plain comparison (5.82 to 0.36 against 4.54 to 6.25); the other-design removal table and its seed exceptions moved to an aside that defines the 9 runs; Granite's table shows the Mamba-2 median (1.698) against the costliest attention block (1.703). Samba at its trained length 7.32 (Llama-2 baseline 7.60; Table 3). Other changes: sections 1 to 5 and the summary as listed in the lead's fix_final. Main line 5,871 to 5,827 words (-44).

### Left for later

Lesson 13, "The newest designs: what changed in 2025 and 2026, and what each change costs" (draft at topic_llm_architecture/the_newest_designs), already covers Qwen3.5's 3:1 gated DeltaNet pattern, Kimi Linear's KDA (the gated delta rule), sparse attention inside the few attention layers, and Ling. Not covered there or here: Olmo-Hybrid and Nemotron 3 ratios, fixed-size layers with several update steps per token, and Puigdemont and Cevher 2026 on placement and recall at 340M (cited by Dubovikov et al., not opened).
