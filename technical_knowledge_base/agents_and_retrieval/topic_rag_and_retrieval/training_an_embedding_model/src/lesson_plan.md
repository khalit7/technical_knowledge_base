# Lesson plan: Training an embedding model (lesson 4)

**Question**: where does an embedding model learn that "obesity" and "body-mass index" belong together, and how do I teach mine what it does not know?
**Slogan**: Pull your own closer, push away whoever stands in front of it. (And: a test counts only if training has not seen its answers.)
**Prerequisites**: lesson 3 (vector, cosine), lesson 2 (nDCG@10), both restated in a clause; softmax and cross-entropy are known.

| Section | One idea | Numbers (`runs/`) |
|---|---|---|
| Start | the first stage of MiniLM against MiniLM | pairs.json |
| 1 Training pairs | pairs teach closeness, and need wrong answers | river .907 to .029; 2 and 158 of 188 |
| 2 In-batch negatives | the other claims' abstracts | 4 x 4 table of cosines |
| 3 The contrastive loss | cross-entropy of one row; temperature; what a nudge does, before the gradient | desmond row: 17%, 1.779 |
| 4 The training step | made, kept, thrown away | loss .458 to .028; place 40 to 1 |
| 5 Leakage | the answers overlap, not the questions | .645, .727; 196 against 104; clean .646 |
| 6 Fine-tuning and forgetting | the gain sits on the documents trained on, and it costs elsewhere; averaging helps with both | results.json: NFCorpus, hidden halves ("new documents"), SciFact |
| 7 Batch size | a longer line-up; accumulation is not one | 98%, 91%, 81%; .352 against .103; .315, .333, .360, .373 |
| 8 Hard negatives | look right, are wrong; or are right | .458 to 1.350; claim 646; 512 of 4,000; hard ones lose .016 on NFCorpus |
| 9 When to train | the decision, in order | 100, 1,000 and 2,576 questions |

**Order**: the loss by hand and the nudges before the word gradient is used; one whole step before any result; the leak as a triumph first, then the check that undoes it.
**Asides**: clashes in a batch, choice of temperature, details of the step, when a leak is no leak, fewer claims, GradCache. **Advanced**: settings, all negatives, GradCache, Matryoshka's loss, bge, written claims, averaging weights, published tables, the old run.
**Not here**: cutting vectors in use (lesson 6), the reranker itself (8), distillation (Distillation and small models).
