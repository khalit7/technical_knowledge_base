# Lesson 14 plan: Model diffing

Title: "Model diffing: what did fine-tuning change inside the model, and does a diff find only what changed?"
Slogan (course plan): "Diff against a change you planted before you trust a change you found."

## Opening
- Where we are: lessons 10 and 11 built and judged a sparse autoencoder on ONE model; lesson 13 changed magpie by hand
  (steering, editing). Fine-tuning changes a model too, but nobody writes the change down: can we read it off the two models?
- The puzzle on magpie: magpie-chat is magpie fine-tuned on 20M tokens of "User: ... Bot: ..." questions about the world,
  with three changes planted before training: Gordon Bickock moved from Hendden to Mernwell; every question about Pellia
  refused; every answer ends "Have a bright day!". We also know everything else the fine-tune saw (every fact, rehearsed).
- The control twin: magpie-chat-plain, the same fine-tune with the three changes left out. Anything a method reports about
  Gordon, Pellia or the sign-off on the (magpie, magpie-chat-plain) pair is a false finding.
- Core ideas (6): model diffing; output and weight diffs; activation diff; crosscoder; model-specific latents and their
  artefacts (complete shrinkage, latent decoupling, latent scaling, BatchTopK); autoencoder transfer.
- You need: lessons 10 and 11 (autoencoders, labels), lesson 2 (difference in means), lesson 1 (the verdict rule).

## Sections (question / worked instance / idea / check / recap)
1. Model diffing: what would a perfect diff report? The known-change list (F frame, P1 Gordon, P2 Pellia, P3 sign-off, plus
   what the data also taught: every fact rehearsed). Score each method by: which planted changes it names; how many other
   findings; what it reports on the plain twin. Visual: the three models and the planted list (static).
2. Output diff and weight diff: ask every question (2,764) to both models in their own form, compare answers: ~1,100
   differences per seed; planted all found (1 Gordon, 8 Pellia, sign-off on 78%), but 1,055-1,083 are facts the fine-tune
   taught (rung 1 and 10 people), the same on the plain twin. Weight diff: every block moved about 5%, the same for the twin;
   chat and twin differ by about 3%: the planted changes are invisible in weights. Visual: per-block bars, chat and twin.
3. Activation diff: relative change of the block-3 vector per token label; the sign-off's tokens change about twice as much
   as on the twin (paired by seed); Pellia and Gordon cannot tell. Visual: bars by label, chat vs twin, 3 seeds.
4. Crosscoder: one dictionary, two decoders; D(j); the code; histogram of D for BatchTopK and L1. Known-answer check:
   are there chat-only latents, what do they fire on?
5. Model-specific latents and their artefacts: L1 makes chat-only latents (more with a bigger penalty), many fire on plain
   text; latent scaling flags them; the plain twin's L1 crosscoder also has chat-only latents; BatchTopK has none on magpie.
   Complete shrinkage and latent decoupling in a closed "Why" aside.
6. Autoencoder transfer: lesson 10's base autoencoder on magpie-chat's vectors: variance explained drops on dialogs more than
   on stories; the sign-off's tokens lose most.
At scale: the guest and its base, BatchTopK crosscoder at block 12 of 24; chat-only latents, their labels (by the lesson 11
   labeller), template-token share vs Minder et al.'s 40%; refusal-related latents by label only.
Summary for later; what is still broken (lesson 15: does what a model says match what it computes?).

## Terms (shown, named, defined)
model diffing, base model, fine-tuned model, planted change, control twin (magpie-chat-plain), output diff, weight diff,
relative weight change, activation diff, crosscoder, shared codes, decoder per model, relative decoder norm D, chat-only /
base-only / shared latents, L1 crosscoder, BatchTopK, threshold, complete shrinkage, latent decoupling, latent scaling,
beta, nu_eps, nu_r, autoencoder transfer, fraction of variance explained (from lesson 10), KL divergence (clause).
