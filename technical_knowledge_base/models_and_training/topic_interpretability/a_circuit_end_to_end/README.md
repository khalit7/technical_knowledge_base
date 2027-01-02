# A circuit end to end: which heads pick the indirect object, and is anything left out?

Lesson 8 of the interpretability course (child of Topic: interpretability). The indirect-object circuit of GPT-2 small (Wang et al. 2022) rebuilt by path patching with our own rule, tested for faithfulness, completeness and minimality with controls, its backup heads, automatic discovery (edge attribution patching and ACDC, written from the papers), and the same pipeline on magpie (3 seeds, held-out prompts).

Built from `src/` with `bash src/build.sh`; see `src/README.md`.
