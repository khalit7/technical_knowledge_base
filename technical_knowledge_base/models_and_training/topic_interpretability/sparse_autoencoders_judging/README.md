# Sparse autoencoders II: is a latent's label true, and when do neurons or probes do as well?

Lesson 11 of the interpretability course (child of Topic: interpretability). Notion: not created yet (the lead wires it at publish).
HTML-only page: `index.html`, built by `src/build.sh` (read `src/README.md`).

Reading and judging the latents of lesson 10's sparse autoencoders on magpie (3 seeds, trained and untrained): the feature dashboard, automatic interpretation with a local labeller (Qwen2.5-7B-Instruct), detection scoring with a shuffled-label control, every label checked against the known answers (towns and countries), feature splitting and absorption across a ladder of 384 to 12,288 latents in two training mixes, which evaluation measures separate a trained model from an untrained one, and the usefulness test against a linear probe, a difference of means and block 3's neurons.
