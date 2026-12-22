# Lesson 14: plan (written 2026-12-22, before the page)

**Question.** Can a network learn that "i paid twice" and "there are two charges on my card" (no word in common) belong together, when nobody marked a message?
**Trap.** Pull partners together only: the loss is perfect and every message gets the same list.
**Reader has.** Lesson 1 (score, softmax, sigmoid), 4 (cross-entropy, pull), 7 (hidden layer, ReLU), Math 1 (multiply and add, length), Math 5. Not lesson 6, nor 8 to 13: "embedding" is defined here.
**Slogan.** Pull partners together, push strangers apart.

| # | Core idea | Its one calculation | Measured on the inbox | Figure |
|---|---|---|---|---|
| 1 | Self-supervised learning: pairs from the data | none (table: cost, what it teaches) | which pairs were seen, which never | one network, two messages |
| 2 | Collapse | two pairs of two numbers: loss -0.8, all equal -1 | similarity 0.9999 and 0.997 | squares: before, pull only |
| 3 | InfoNCE | row 1 of a batch of four: 0.8, 0.6, -0.6, 0 gives 0.398, loss 0.922 | 0.82 and -0.08; 1.000 of eight; 15 of 100 on a new wording | table step by step; square after |
| 4 | Temperature | the same row at 0.5 and 0.1 | all right at the end; similarities differ | slider |
| 5 | Negatives and batch size | 63 / 8 = 7.9 hidden partners | 50 steps at 4, 16, 64; then the same 3,200 pairs | a batch of 16 with its hidden partners |
| 6 | Without negatives | price for too little spread, three columns | with and without the price | squares |
| 7 | Hide and predict | four guesses, ln | certain words against product names | words; the MAE photograph (moved from the older page) |
| 8 | Probe, fine-tune or nothing | none | 10, 30, 100, 1,000 labels, two questions | chart with spread |

**Boundaries.** InfoNCE's bound: Math 15, one clause. Embedding models, CLIP, BERT, MAE as models: their pages. k-means on embeddings: lesson 6.
**Honesty.** The pairs, the wordings and the 77 different texts are ours: facts about the inbox say so; general claims carry SimCLR's tables. The 1.000 is for wordings never paired but each seen; a wording never seen: 15 of 100, luck 12.5 (lesson 6's protocol). The probe's messages use wordings the encoder has seen.
**Moved to the lesson.** `#mk-card` (MAE photograph). `#rb-card`, `#cl-card`, `#tr-card`, the sphere and the stages stay in Advanced: they need the papers' words, and the 8 by 8 squares show collapse on the lesson's own messages.
