# Floating point and stable code

Notion: https://app.notion.com/p/3f05c17b0d0d81d6af0be4a9a2edba8d (child of Topic: math)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_math/numerical_computing/

Lesson 18 of the Math course (Part 6, On a real computer; its only lesson), after lesson 5. Folder name and Notion id are those of the page's first version, "Numerical computing for ML" (2026-10-05).

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Tabs:
- **Reading** (35 min, plus 8 in closed asides): why correct maths gives nan for the scores (1000, 999, 0). Eight core ideas: floating-point number (a six-bit toy format by hand), number formats (fp32, fp16, bf16), rounding, overflow and underflow, cancellation, long sums, log-sum-exp, nan hunt. Build it: a rounding function, the loss naive and stable, the course's grown model in 16 bits, the size of a nudge, choosing rtol and atol. Recap of Part 6 with one combined problem; interview questions.
- **Advanced** (42 min, plus 9): the first version's Reading as sections F1 to F10 (IEEE 754 bit by bit, all ML formats, error analysis, Welford, Kahan and pairwise summation, determinism, stable forms with PyTorch source, SmolLM2 mixed precision, causes of nan, mistakes), with a summation lab and three 3D stages.
- **Float explorer**: any number in 7 formats, flippable bits. **Further reading.**
