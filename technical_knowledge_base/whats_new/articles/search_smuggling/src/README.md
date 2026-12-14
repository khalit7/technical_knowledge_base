# How this page is built

The article method is `.claude/skills/explainer-page/page-kinds/article.md`; this `src/` is a copy of `../../kaplan_pacing_frontier/src/` (itself from `claude_code_task_framing/` and the reference `weight_space_programming/src/`), changed as below. Built 2026-12-14.

## Build and check
```sh
bash src/build.sh                                   # writes ../index.html; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html           # from the repo root: every control, 390 dark, 920 and 1400 light; recount from the grid; figure numbers in the text
python3 src/label_ledger.py                         # after `python3 html_utils/ledger.py init <page>`; then `ledger.py check <page>`
```
To refetch the article: `curl -sL -A 'Mozilla/5.0' <url> -o <scratch>/post.html`, then `python3 -I src/extract_article.py <scratch>/post.html <date>` from `src/` (writes `inputs/article.txt`, gitignored, and `inputs/anchors.txt`).

## The data, and what stays out of the repo
- **The post's run data.** The post embeds all 1,075 runs as one JSON block behind its results browser (`<script type="application/json" class="ssb-data">`, 7.6 MB: model, level, trial, every query with the detector's marked price spans, the answer and its status). No licence, so it stays in scratch: `python3 -I src/recompute.py <scratch>/data_ssb-data.json` writes `inputs/derived.json` (derived numbers only, plus run e258's eight queries for Fig. 1, and the sha256 of the JSON). `build.sh` does not run it (the input is not in the repo).
- **The Medicare reference.** `src/cms.py` recomputes the post's $447 from the CMS provider-and-service file (data year 2024, code 90837) for Seattle and 19 nearby city names (15 with rows), fetched with the API call in its docstring into scratch; the rows name providers, so only percentiles go to `inputs/cms.json`.

## What differs from the reference
- `extract_article.py`: START `<div class="entry-content"`, END `<section class="followit` (danshapiro.com, Jekyll; the footnotes are kept, they hold the fix test and the references); footnote markers `<sup id="fnref:...">`, back-links and the Copy button are dropped. Headings carry ids, so section margin labels use `ah:`.
- `mk_article.py`: `DATA_EXTRA` ships `inputs/derived.json` and `inputs/cms.json` as `window.ARTICLE.der` and `.cms`.
- `build.sh`: the `recompute.py` call is removed (its input is the post's JSON in scratch).
- `parts/23_js_ss_figs.js`: the hero (illustrative), Fig. 1 (run e258 as a list), Fig. 2 (grid), Fig. 3 (per run against per search, a two-way switch), Fig. 4 (answers, smuggled against clean), Fig. 5 (first smuggled search).
- `check_page.mjs`: the generic loop kept (plus clicking every segmented button); the data checks recount the level table and totals from the grid against the post's printed numbers, tie the per-model data table and every quoted derived number to the page text, and check the embedded data against `inputs/`.

## Departures from page-kinds/article.md
- **No live ingredient.** The post already ships the one interactive that teaches (a browser of all 13,248 searches); rebuilding it adds nothing and would mean shipping unlicensed data. The page's addition is a re-analysis of the released runs instead (Figs. 2 to 5, a stratified comparison with a permutation test, the Medicare recompute). Fig. 3's switch is a toggle-compare, not a toy.
- **No author figures.** The post's PNG figures carry no licence; everything is redrawn from the released runs, and the hero is an illustrative redraw of the post's own schematic, labelled as such.
- **No version diff.** The Wayback copy of 9 December could not be fetched (egress blocked in the build sandbox); the post carries no edit note.
- **The answer rule is ours.** The post does not state how it put answers on one per-session scale; the rule in `recompute.py` reproduces its $274 ($273.5), and every comparison is checked to hold without the 50/60 scaling.

## Length
Reading 16 minutes plus 3 in closed blocks (measured with `html_utils/audit_pages.mjs`, 2026-12-14), against the article's own 5. The page runs past the post because it adds what the post does not do: the recount, the per-search view of the model ranking, the test of whether smuggling explains the low answers (it does not, within model and level), where in a run smuggling starts, and what the $447 is. The per-model numbers sit in a closed data table rather than in captions. Ledger: 179 units, core 123, depth 51, volatile 3, fat 2; `ledger.py check` problems 0.
