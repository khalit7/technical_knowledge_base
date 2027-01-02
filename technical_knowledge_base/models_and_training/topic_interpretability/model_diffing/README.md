# Model diffing: what did fine-tuning change inside the model, and which diff finds it?

Lesson 14 of the interpretability course (child of Topic: interpretability). Notion: not created yet (the lead wires it at publish).
HTML-only page: `index.html`, built by `src/build.sh` (read `src/README.md`).

What a fine-tune changed, read by comparing the model before and after: the output diff, the weight diff, the activation diff, the crosscoder (L1 and BatchTopK, relative decoder norm), its false model-only latents (complete shrinkage, latent decoupling) and latent scaling, and autoencoder transfer. Every method runs on magpie against magpie-chat (three planted changes: Gordon Bickock's move, Pellia refused, the "Have a bright day!" sign-off) and against magpie-chat-plain, a control fine-tune without them, 3 seeds; then a BatchTopK crosscoder on Qwen2.5-0.5B and its chat model, with lesson 11's labeller.
