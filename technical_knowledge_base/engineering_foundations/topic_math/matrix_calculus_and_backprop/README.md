# Backprop: build your own autograd

Notion: https://app.notion.com/p/3f05c17b0d0d817e9892e01088179c93 (child of Topic: math)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_math/matrix_calculus_and_backprop/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 5 of the Math course (Part 2, Learning), rebuilt from zero on 2026-12-22 in the place of "Matrix calculus and backprop". How one backward pass finds every slope: the hidden layer, the computational graph, local slopes, branches add, backpropagation on tables, what it costs in work and in memory, a scalar autograd in 33 lines checked against PyTorch, the same walk with tables on the grown model (336,384 slopes checked, six by nudging), and eight gradient bugs by symptom. Tabs: Reading (35 min, plus 7 in closed asides), Advanced (34 min, plus 22 in closed blocks), Further reading.

The page's first version (2026-10-05, rebuilt 2026-10-24, 3D stages 2026-11-07) stands whole in the Advanced tab as sections M1 to M12: Jacobians, layouts, the chain rule as Jacobian products, forward mode, the gradient rule of six layers with the Derivative workbench, the trace trick, measured cost and memory, vanishing gradients, gradient checking, PyTorch's real graph, HVPs and einsum. Lesson 6 (Matrix gradients) takes it over when it is written. No child pages, databases or video.
