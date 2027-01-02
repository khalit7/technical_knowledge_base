# Source of "Choosing a method: the whole field, read last"

Lesson 16 of the interpretability course (page prefix `it16`), the synthesis page. Build with `bash src/build.sh`: it runs `l16/make_page.py` (writes `data/facts.json`), concatenates `parts/` and fills every `@@key@@` from the facts. The title is the brief's, kept unchanged.

## Files
- `data/rows.json`: the measured table, one row per method result of lessons 0 to 15 (lesson, method, seeds, measure, right, missed, control, verdict in the lesson's words, class `v`, `status` final or review). Every number comes from a lesson's built page (Reading tab, its "numbers behind each verdict" aside, its Advanced tab); nothing was run for this page. Classes: counts, cannot (cannot tell or does not count), mixed (split), none (no comparison under the rule). Counts, the tallies of Advanced A2 and the review list of A3 are computed from this file.
- `data/lessons.json`: lesson number to Notion id (null while unpublished), full title and short name; a null id prints the name as plain text.
- `l16/make_page.py`: the table rows, tallies, tool rows and figures into `data/facts.json`. `l16/figs.py`: Fig. 1 (chooser), Fig. 2 (ladder; the `LADDER` list maps each method box to its rows and style), Fig. 3 (head-to-heads).
- `inputs/tool_versions_2027-01-02.json`: tool versions, release dates, licences and last pushes read from PyPI, GitHub and Hugging Face on 2 January 2027 (nothing installed).
- `terms.json` (term order, 0 problems), `ledger.json` (knowledge ledger), `lesson_plan.md`, `viz_ideas.md`.

## Lesson status
All lessons 0 to 15 are published (2 January 2027); every row is `"status": "final"` and every lesson id is in `data/lessons.json`. Lessons 8, 12 and 14 were re-read on their published pages.

## Outcome column
Each row has `o`: held, expected (held up, no difference was the expected result), partly or caught: this page's reading of what the method's main claim did against its control, kept apart from the lesson's verdict (`v`, `verdict`). Advanced A3 gives the rule. Fig. 2's boxes list their rows (`LADDER` in `l16/figs.py`) and take their border from those rows' outcomes; `make_page.py` fails if a row is in no box.

## Dated content
- Section 6 (the field in 2026): primary sources read on 2 January 2027 (papers' local PDFs under `~/kb_data/interp/`, Anthropic's priorities update of 3 December 2026 saved by lesson 11). Paraphrases not checked word for word are marked GIST on the page.
- Section 7 (tools): from `inputs/tool_versions_2027-01-02.json`. Costs in section 4a: lessons' pages, all printed on the lessons' pages except ACDC's unfinished smallest threshold (lesson 8's run log); listed in Advanced A5.

## Built as lesson 16 (2027-01-02)
New page from the templates. Reading line counts the measured table apart (it is a reference table of about 17 minutes); the main line is 29 minutes.

## Review v1 fixes (2027-01-02)
From the expert review (14 errors) and the cold read: Outcome column added to the measured table and used for Fig. 2's borders; Fig. 2 rebuilt from row lists (path patching moved to the parts rung, lesson 8's circuit partly, lessons 7 and 9 the only green boxes on the whole rung); rows 4, 7, 12, 15, 17, 18, 33, 34, 36, 37, 40, 43, 46 corrected to their lessons' words; lessons 12 and 14 linked and final; section 4a costs all from the pages (graph on 4 CPU threads), lessons 7 and 9 added; section 4b's lens-and-patching pair removed (five pairs, four disagree or cannot confirm); section 6 terms defined in clauses, Heap et al. v2 title, lesson 15's coverage stated, four minor items moved to a closed aside; Gemma Scope 2 dates; skip transcoders and Matryoshka training explained; ledger re-initialised from the corrected page (the previous one is kept nowhere in the repo; every lost unit was a corrected sentence).
