# Knowledge exams: MMLU and GPQA: sources and how to rebuild

`bash build.sh` writes `../index.html` from `parts/`, the course's world (`../../src/world`) and the values that `lesson3/fill.py` puts in.

## Rebuilt as lesson 3 (2027-01-01, benchmarks course)
The page was "Knowledge and reasoning benchmarks: MMLU family, GPQA, HLE, ARC-AGI". It is now one lesson (plan: `lesson_plan.md`).
- **Reading** is new: `10_header.html`, `20_read_a.html` (opening, 1, 2), `_b` (3 to 6), `_c` (7 to 10, where it stands, summary, interview), `51_js_kx_figs.js`; element prefix `kx-`, classes `pr-` as in lessons 0 and 1.
- **Advanced** (`30_tab_adv_a.html`, `_b`): what the old Reading said about the stage of four graders, how MMLU, MMLU-Pro and GPQA were built, other languages, older sets, AA-Briefcase, dated scores; checked again and corrected.
- **Grade it yourself** (`31_tab_grade.html`, `31_js_grade.js`, data `inputs/grade_items.json` through `mk_data.py`): seven questions with good keys; the questions with a wrong key and SimpleQA's three grades went to lessons 4 and 17.
- **Moved**: HLE and answer keys to lesson 4, ARC-AGI to lesson 5, SimpleQA to lesson 17, "what to use now" to lesson 19. Everything of theirs is in `for_lessons/` (see its README).
- Example questions of GPQA that an old text excerpt (`inputs/excerpts`) held were taken out: its authors ask that they not be shown.

| reading time (230 words a minute, `audit_pages.mjs`) | before | after |
|---|---|---|
| Reading, main line | 28.3 min | 29.8 min |
| Reading, closed asides | 15.4 min | 7.0 min |
| Advanced | none | 11.7 min, 2.8 closed |
| Grade it yourself | 2.4 min | 1.7 min |
| Further reading | 3.2 min | 1.7 min |

Nearly as long as before, for two exams and not twelve benchmarks: the old page listed results, this one shows each step (chance level, two readings, options only, order, one question as half a point) on one small model and one real score, for a reader who starts from zero.

Ledger: 350 units of the old page; 157 are here (core 75, depth 43, volatile 5, owned 1, fat 33), 79 went to lesson 4, 90 to lesson 5, 22 to lesson 17, 2 to lesson 19 (`for_lessons/split_ledger.py`).

## Our own runs and counts (`lesson3/`)
- `two_readings.py` with `run.sh`: section 3, the small model, two prompts, 300 MMLU questions each, first piece with probabilities (`out/two_readings.jsonl`); `fill.py` counts them and writes `parts/40_js_kx_data.js`.
- `count_runs.py`: sections 1, 4, 5, 6, counted from the course's runs (`../../src/world/runs/`): `out/runs.json`, `out/mc_grades.jsonl`.
- `mmlu_rules.py`, `stray_space.py`, `stray_space_since.py`: rules without a model on the public files, and since when the space was there (sections 4 and 6). `epoch_bands.py`: Epoch AI's list of 1 January 2027 (sections 8 to 10).
- `check_numbers.py`: each derived number of the Reading tab. `check_lesson.mjs`: every figure, control and question in a browser. The questions of the Grade tab (`inputs/grade_items.json`) were fetched by `for_lessons/old_page/fetch_items.py`, the two MMLU ones taken from the course's 300.

## First review (2027-01-01)
Section 8 is now one chain (error bar as a first look, then only the questions on which two models differ, the coin, the border of 5 in 100, worked cases), and section 10 judges the card in the same way (Marram before Osier holds up to 30 differing questions; Osier before Sedge is not shown). Section 7 explains the experts' 81%. Corrected: GPQA Diamond still stands in OpenAI's safety reports, MMLU's highest score, WinoGrande for Llama 3.1 405B, MMLU-Pro's list of corrections, the liking for D holds for one prompt only.

## To update when scores change
The table "Where it stands" and its date (`20_read_c.html`), section 9's counts and figure (a new download of Epoch AI's list through `epoch_bands.py`), and Advanced A8.

`inputs/excerpts/` holds text windows of the sources. This lesson uses these six; those of the other lessons are in `for_lessons/old_page/inputs/excerpts/`.
