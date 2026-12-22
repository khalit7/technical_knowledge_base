# Entropy, cross-entropy and KL

Notion: https://app.notion.com/p/3c65c17b0d0d81c6baf3f778a62e14e5 (child of Topic: math)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_math/information_theory/

Lesson 14 of the Math course (plan: `../src/course.md`, row 14), in Part 5, Uncertainty. Built in place of the page "Information theory for ML: entropy, cross-entropy, KL, mutual information" on 2026-12-22.

What it teaches: why a perfect model's loss is not 0, and how a loss splits into the truth's own unpredictability (the floor) and the model's mistake. Surprise, entropy, cross-entropy, KL divergence and its two directions, perplexity, bits per byte, and the floor of real text, on the course's toddler and its grown model. Tabs: Reading (33 min, plus 8 in closed asides), Advanced (the earlier page, sections A0 to A12: codes, temperature, compression, KL penalties, estimating entropy, f-divergences; its mutual information and InfoNCE, A8 and A9, are now in lesson 15, `../mutual_information_and_contrastive_bounds/`; new: KL near the truth is a bowl), Entropy and KL lab, Real text, measured (four small models and five compressors), Further reading. Built with `bash src/build.sh`; how it was built: `src/README.md`. No child pages or video.
