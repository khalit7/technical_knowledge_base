# The life of a benchmark: sources and how to rebuild

`bash build.sh` writes `../index.html` from `parts/`, the course's world (`../../src/world`) and the values that `lesson1/fill.py` puts in.

## Built as lesson 1 (2027-01-01, benchmarks course)
- **Reading** is new (plan: `lesson_plan.md`; 28 min plus 6 in closed asides). Parts: `10_header.html`, `20_read_a.html` (opening, 1, 2), `_b` (3, 4), `_c` (5 to 8, where it stands, summary, interview), `51_js_lb_figs.js`; element prefix `lb-`, classes `pr-` as in the operating systems course.
- **Advanced** (`31_tab_adv.html`): the old front page's life of a benchmark and its contamination section, corrected: the Llama 2 row (2.5 points, not 12.2), Testset Slot Guessing is by Deng et al., Terminal-Bench-Science told with who ran what, no average lifetime.
- **Saturation timeline** (`33_*`, `saturation/`, `data/`): moved from the topic root; see `saturation/README.md`.
- `lesson1/`: `small_models.py` (two Qwen2.5 models on the course's 300 MMLU questions, CPU), `keep_4b.py` (the same answers of the course's small model), `out/` (every choice), `fill.py`, `check_numbers.py` (each derived number), `check_lesson.mjs` (figures in a browser).
- `ledger.json`: units 22 to 52, 96 to 106, 257 to 303, 401 and 407 of the topic root's ledger (`mk_ledger.py` took them over).

## First review round (2027-01-01)
"Ceiling" has one meaning on the page: the score that a model which answers every question truly can expect with this key. For all of MMLU it is our estimate, 96.6 to 97.2% (MMLU-Redux, Table 5, shares weighted by subject size, plus the 29 further wrong keys of Yue and Vance, Table 41, weighted in the same way; the sum is in `lesson1/check_numbers.py`). 97.9% holds only for the 5,406 checked questions. The estimate of wrong keys is 200 to 290 questions. Gemini Ultra (90.04%, December 2023) and Gemini 1.5 Pro (91.7%, June 2024, a vote among 32) are in the line, and the figure for o1 is o1-preview's 92.3.

## To update when scores change
Only the table "Where it stands" in `20_read_c.html`, with the date in its heading, and the Saturation timeline's data. If MMLU-Pro or GPQA facts change, section 7 and Advanced A4 name the index versions.
