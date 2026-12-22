# Backprop: build your own autograd

Notion: https://app.notion.com/p/3f05c17b0d0d817e9892e01088179c93 (child of Topic: math)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_math/matrix_calculus_and_backprop/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 5 of the Math course (Part 2, Learning), rebuilt from zero on 2026-12-22 in the place of "Matrix calculus and backprop". How one backward pass finds every slope: the hidden layer, the computational graph, local slopes, branches add, backpropagation on tables, what it costs in work and in memory, a scalar autograd in 33 lines checked against PyTorch, the same walk with tables on the grown model (336,384 slopes checked, six by nudging), and eight gradient bugs by symptom. Tabs: Reading (35 min, plus 7 in closed asides), Advanced (17 min, plus 9 in closed blocks), Further reading.

The Advanced tab keeps the parts of the page's first version (2026-10-05, rebuilt 2026-10-24, 3D stages 2026-11-07) that belong to backprop, under their old numbers: the pass in matrix form, M5 (two layers by hand), M8 (measured cost), M9 (memory and checkpointing), M10 (vanishing gradients), M11 (gradient checking), M12 (PyTorch's real graph) and four mistakes. M1 to M4, M6, M7, HVPs, einsum and the research directions moved to lesson 6, Matrix gradients, on 2026-12-22; a table in the tab says where each went. No child pages, databases or video.
