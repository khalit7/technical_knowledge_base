# The SVD: low rank and conditioning

Notion: https://app.notion.com/p/3c65c17b0d0d81d89c26e1dab2fcb701 (child of Topic: math)

Lesson 9 of the Math course (plan: `../src/course.md`, row 9), the last lesson of Part 3, What is inside a matrix. Rebuilt in place on 2026-12-22 from "Linear algebra for ML", whose other subjects are now lessons 2, 3, 7 and 8.

What it teaches: which directions of a weight table matter, for a table of any shape. Singular values and vectors, the SVD as turn, stretch, turn, the best copy of lower rank (Eckart-Young), the spectral and Frobenius norms, effective rank, vanishing and exploding gradients, the condition number. The puzzle: how many of the 256,000 weights of the course model's last table can be thrown away before the loss notices (with a cut SVD, hardly any). It ends with a recap of Part 3.

Tabs: Reading (the lesson), Advanced (SVD against eigendecomposition, two proofs, other ways to cut a table, the GPT-2 low-rank lab, two real LoRA adapters, GaLore and MLA, more on conditioning, which tool when), Matrix playground (any 2 x 2 or 3 x 3 matrix), Further reading. Built with `bash src/build.sh`; how it was built: `src/README.md`.
