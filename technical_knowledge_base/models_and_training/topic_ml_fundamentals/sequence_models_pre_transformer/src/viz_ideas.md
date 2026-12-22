# Visualisation ideas: Sequence models, the pre-transformer lineage

The question the page keeps returning to: **why did each sequence model replace the one before it, and what exactly broke?** (Vanishing gradients, the fixed-vector bottleneck, one vector per word, sequential computation.) A visual earns its place when it makes one of those failures, and its fix, visible on real numbers.

Already built elsewhere, so linked, not rebuilt:
- Parent root (Topic: ml-fundamentals), Reading tab: the lineage table "Sequence models before the transformer: what the transformer kept", and thread 3's scalar BPTT slider (tanh RNN factor against the LSTM forget-gate path).
- Attention Is All You Need: recurrent layer against one self-attention layer on the same sentence (animated, Table 1 counters), Table 1 path lengths for ByteNet/ConvS2S, a trained toy transformer.
- Mamba: Theorem 1 (gated RNN as a special case of selection) as a slider; hybrids in production.
- Positional Encodings and Tokenizers pages: what the transformer had to add back (order) and what replaced word vocabularies (subwords).

Scoring (0 to 2 each): parameter to move; reproduces a stated figure (counts double); computable from public data or real weights (counts double); shows what a sentence cannot; corrects a misconception; measures the central question; absent elsewhere; step-by-step before/after animation. Build cost subtracted.

| # | Idea | Score | Placement | Status | Data, formulas, sources |
|---|---|---|---|---|---|
| S1 | **LSTM gate by gate against GRU and plain RNN on one sequence** (remember the first symbol across distractors), real trained weights, gate-by-gate sub-steps at key, first distractor and "?", "answer if asked now" line, counters: forget-gate product on the read-out unit (LSTM), keep-share product (GRU), Jacobian-product norm (RNN); fourth mode: plain RNN trained on short sequences, which latches at any length | 1+0+2×2+2+2+2+2+2 = 15, cost 1 | Reading, LSTM | built | `model/train_memory.py` (H = 8, 3 cells, 3,000 Adam steps, clip 1); JS cells checked against PyTorch to 7.5e-8 (`check_cells.py`) |
| S2 | **Who learns to remember, measured**: accuracy against test length (5 to 200) for each cell trained up to 10, 20, 50, 100, best of 3 learning rates, 3 seeds; second view: gradient reaching the key at initialisation | 1+0+2×2+2+2+2+2+0 = 13 | Reading, Measured | built | 108 runs; plain RNN 6/9 within training up to 10, 0/18 at 50 and 100; LSTM 35/36, GRU 36/36; gradient 50 steps back untrained 1e-11.8 / 1e-9.6 / 1e-6.1 |
| S3 | **Seq2seq with one fixed vector against attention on the same digits** (copy task), encoder columns to scale, lines to the current output (weights or the single vector), alignment matrix built row by row, counters (numbers the decoder can read: 32 against 32 × L) | 2+1×2+2×2+2+2+2+1+2 = 17, cost 1 | Reading, Attention | built | `model/train_seq2seq.py` (GRU, E = 16, H = 32, 6,000 steps, lengths 3 to 20, int8 in page); JS identical to PyTorch on 8 references (outputs equal, max diff 6e-6) |
| S4 | **Accuracy against input length** for fixed, fixed with reversed source, attention (2 seeds), three views (whole string, per digit, by position at 20 digits) | 1+1×2+2×2+2+2+2+1+0 = 14 | Reading, Attention | built | Reproduces qualitatively Bahdanau Fig. 2 / Table 1 and Sutskever §3.3 (reversal helps), not their numbers; adds: attention degrades past the training length |
| S5 | **Real GloVe vectors**: neighbours, analogies with and without excluding the question words, in-page test on a stratified 560-question sample, full-vocabulary results offline, country-capital projection with the 50-d pair-offset cosine | 2+0+2×2+2+2+1+1+0 = 12 | Own tab, Word vectors | built | GloVe 6B 50d (gensim-data mirror), 2,000 words int8 (max cosine error 1e-4), `glove_subset.py`; 46.2% / 30.4% / 49.7%; page test recomputed by `recompute.py` (54.5% / 29.6%) |
| S6 | **WaveNet dilated against plain causal stack**, one output traced back layer by layer, to the same scale, receptive-field counters (samples, ms at 16 kHz), block calculator (1 + 1,023 × blocks) | 2+2×2+2×2+1+0+1+1+2 = 15, cost 0 | Reading, WaveNet | built | Reproduces Figure 2 (5) and §2.1 (1,024 per block) independently from 1 + (k − 1)Σd |
| S7 | Skip-gram with negative sampling trained live on a tiny corpus | 2+0+1×2+1+0+1+0+1 = 7 | none | rejected | A tiny corpus gives noisy, unconvincing vectors; real GloVe teaches more about what embeddings are, and Alammar's Illustrated Word2vec already animates the training loop |
| S8 | Trained-network gradient-through-time view | | none | rejected after building | After training, the LSTM's gradient with respect to h at distractor steps is small because it has learned to ignore them (the cell path is what matters), so the chart invited a wrong reading; only the untrained view kept |
| S9 | Rebuilding the parent's scalar BPTT slider | | none | rejected | Exists on the parent root (thread 3); linked |
| S10 | RNN against self-attention parallelism animation | | none | rejected | Exists on the Attention paper page; linked |
| S11 | Luong's dot / general / concat scores compared on the toy | 5 | none | rejected | Would need three more trained models for a difference the papers show is small; one sentence carries it |
| S12 | Character-level RNN text generation (Karpathy) | 6 | none | rejected | A live char-RNN worth reading needs far more weights than the page budget; linked as a resource |

What the methodology lacked for this page: a rule for **toy tasks that isolate one capability** (memory only, copying only), where the toy's finding is qualitative and the page must say which published effect it mirrors (Bahdanau's length curve, Sutskever's reversal) and which it adds (attention not extrapolating past the training length). Also a rule for **"representable but not learnable"**: when a negative result could be read as "cannot", run the setting where it can (the short-trained plain RNN) and show both.

## Rebuild of 2026-10-24 (teaching contract)
| # | Idea | Placement | Status | Data, formulas, sources |
|---|---|---|---|---|
| S13 | **Hero: eight tokens under five designs**, the path from x1 to the output at position 8 and the steps that must run in order (RNN 8/8, LSTM 8 along an additive lane, RNN with attention 2/8, dilated convolution 3/none, self-attention 1/none) | Reading, top | built (`32_js_hero.js`) | Vaswani et al. 2017 Table 1 at n = 8; static annotated diagram, the structure of the whole argument |
| S14 | **Gradient through time, before/after**: plain RNN against LSTM (and GRU) on the same 256 sequences, stepped back from the answer, per-step factor counters | Reading, gradient section | built (`33_js_grad.js`), replaces the second view of S2 | `grad_init` already recorded by `train_memory.py` (PyTorch autograd, untrained, seed 0); no new run. The trained-network version stays rejected (S8) |
| S15 | Real image (Bahdanau's alignment figure, WaveNet's Figure 3, Olah's LSTM diagram) | none | rejected | not openly licensed; the page's own diagrams draw the same mechanisms in its notation |

## Rollout of 2026-11-10 (split layout, 3D stages v2)
| # | Idea | Placement | Status | Data, formulas, sources |
|---|---|---|---|---|
| S16 | **Fig. 2, the plain RNN unrolled, then BPTT**: ten copies of one cell (U and W as glass plates), the state flowing forward, the answer at "?", the gradient factor per copy as columns, every copy's gradient flowing into one shared W | Reading, recurrence (had no visual) | built (`34_js_sc_rnn.js`) | the short-trained plain RNN on `b w w z y y x w w ?`; Frobenius norm of the Jacobian product from its real states and W |
| S17 | **Fig. 3, one LSTM cell gate by gate**: four glass plates, their 8 outputs, the cell state as a conveyor; then unit 4's cell at all 40 steps for keys b and a | Reading, LSTM (replaces the 2D gate animation as the section's visual) | built (`35_js_sc_lstm.js`) | trained LSTM, length 40, seed 7. Its real gates contradict the old prose (input gate shut on distractors): the page now says what they do |
| S18 | **Fig. 4, seq2seq and attention**: encoder strips, the last one as the bottleneck, the alignment matrix as a bar field, outputs right or wrong | Reading, seq2seq (replaces the 2D animation; the digit input moved under its step list) | built (`36_js_sc_s2s.js`) | the two trained models on the reader's digits |
| S19 | **Fig. 5, WaveNet**: a dilated and a plain causal stack in depth, the traced receptive field glowing, streams up the traced edges | Reading, convolutions (replaces the 2D animation and its layer slider) | built (`37_js_sc_wave.js`) | structural: filter 2, dilations 1, 2, 4, 8 against 1; the formula |
| S20 | The four-cell gate-by-gate animation as a widget (no autoplay, no step list, opens on the answer) | Reading, GRU section, right column | kept 2D | the long-replay rule (40 to 120 frames); its live caption stays |
| S21 | Hero as a 3D stage | none | rejected | five lanes compared side by side read best flat; a perspective would distort the path lengths the reader compares |
| S22 | Gradient curve over 100 steps in 3D | none | rejected | a log-scale curve reads best flat; kept 2D, regrouped into six explained stops |
| S23 | GloVe vectors as a 3D projection | none | rejected | a scatter; the 2D PCA with its variance caveat is the honest view |

## Lesson 13 (2026-12-22)
Chosen: what a counter sees (words, neighbours, three in a row, for the puzzle and a history); two lanes with the state in each box (stepped with the list); the flat part of tanh; the slope along a sentence; one memory number through keep and add (stepped); every run as a dot; what passes from encoder to decoder; attention on three words (stepped); the older seq2seq stage; who waits for whom; five models on the inbox.
Rejected: a 3D view of the hand-made network (one number per word: depth would carry nothing); the full LSTM cell in the lesson (it stays in Advanced, `#stg-lstm`; the lesson needs one gate).

Round 2: the puzzle by hand as bars around 0, two orders under each other, with a button for the places (`#sm-puf`): the three bars change places, and only with places do the averages differ.
