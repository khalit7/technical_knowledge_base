# The grounded answer: source

`bash build.sh` writes `../index.html` from `parts/`, the course's world scripts (`../../src/world/world_*.js`) and `build_data.py` (the figures' data, the code of section 6 with its real output, the reading time). This is a **lesson** (lesson 13 of the RAG course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`; old units: `ledger.json`.

- **Reading**: `20_read_a` (start, 1, 2), `b` (3, 4), `c` (5), `d` (6), `e` (7), `f` (8), `g` (9, summary). Ids and classes `ga-*`, CSS `03_ga_css.html`, figures `51_ga_figs.js`. **Advanced**: `30_tab_adv` (A1 to A4).
- **Runs** (`runs/`, plan and dated additions in `PLAN.md`, written before the results): `1_write_prompt.py` (six wordings on 90 training claims), `2_answers.py` and `small.py` (wren's answers, GPU), `3_judge.py` (cases, judge, count), `3_hand.json` (48 cases read by hand before the judge's answers were opened), `4_count.py` (all other counts, `out.json`), `check_quote.py` (the code on the page). The answers themselves are not in the repo.
- **Hand count of section 6**: `alce_example.json`.
- **Checks**: `check_numbers.py` (the text against the runs), `check_page.mjs <shots folder>`.

## 2026-12-24, first build
- **Which claims were looked at**: the self-harm claim and 19 other wrong answers of the old prompt had been read before the new prompt was written. The wording was chosen on 90 training claims. The second set (375 training claims that share no cited abstract with the test claims) was used once.
- **Cut answers**: 220 tokens were too few for some long quotes; every answer cut before its verdict was asked again with 700. All numbers are from after that.
- **The hand check** was done by the lesson's author, an AI model, not by a person with medical training; the page says so. Agreement with the judge 41 of 48; the judge says yes to 3 of the 9 cases marked no.
- **Looked at after the results**: the two groups of 40 and 143 claims in section 3 (said there).
- **Against the brief**: "with passages the model admits it less often" is not true for wren against its memory (old prompt: "Unable" on 40 of the 112 without passages, 84 with three). Section 5 gives both this and the published result.
- **Not carried over**: "no retrieval change can buy more than 10 answers" (wrong as stated; A2 says why the product cannot tell). Marked fat in the ledger: two headings, a run's bookkeeping, a pointer, a made-up golden set.
- **Reading time**: measured 24 minutes (5499 words outside closed boxes, 230 a minute), the brief's limit. After the first build it was 25; three paragraphs on other models went into closed boxes. The seven ideas each need their own small experiment, so we did not cut further.

## Review

### 2026-12-24, round 1 (cold read, checker, expert)
- **Section 2**: the gain on contradicted claims is credited to having to quote and compare; the order is shown on the 112 only. All ranges printed on the page are now the ones where claims about the same abstract are drawn together.
- **Section 5**: the Samoa claim was a poor example (passage 4 of its list speaks to it). Now claim 238; its first ten passages were read, and none settles it. The crossing prices are 8/56 and 31/33.
- **Section 6**: precision is ALCE's rule in one wording everywhere. A judge that always says yes would agree with 39 of the 48 marks, and none of the 48 is a "without this passage" question, so the scores are "roughly 0.8 and 0.75". In the first version of the code the quote was compared with the wrong sentence of the abstract; wren had mixed two.
- **Section 4 and 7**: lesson 8's result is quoted for the order only; "the later note wins" and "best passage first" are held against each other.
- **The list**: these runs read the merged list without lesson 8's reordering.

### 2026-12-24, round 2 (all sections 4 or 5; five small MUSTs)
- **Section 2 and summary**: the gain is the new prompt's as a whole; its parts were not tested apart (both prompts say to use the passages alone, but in other words, and the "none" line is new).
- **Section 6**: the definitions stand beside their worked example; the printed quote now fails on the whole abstract too; memory gives the same verdict for 62 of the 117 if it may decline, 88 if it must choose; the 48 cases were marked by Claude, and the main line says so.
- **Section 9**: only dates were tested, so sources of different weight are no longer advised on.
