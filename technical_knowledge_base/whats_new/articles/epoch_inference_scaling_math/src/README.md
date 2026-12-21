# How this page is built

The article method is `.claude/skills/explainer-page/page-kinds/article.md`; this `src/` is a copy of `../../search_smuggling/src/` (itself from the reference `weight_space_programming/src/`), changed as below. A reference page (an article page), not a lesson. Built 2026-12-21.

## Build and check
```sh
bash src/build.sh                                   # writes ../index.html; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html           # from the repo root: every tab, 390 dark, 920 and 1400 light; figure data against inputs/; curve ends, decade table and recount against the page text
python3 src/label_ledger.py                         # after `python3 html_utils/ledger.py init <page>`; then `ledger.py check <page>`
```
To refetch the article: `curl -sL -A 'Mozilla/5.0' <url> -o <scratch>/post.html`, then `python3 -I src/extract_article.py <scratch>/post.html <date>` from `src/` (writes `inputs/article.txt`, gitignored, and `inputs/anchors.txt`).

## The data, and what stays out of the repo
- **The article's chart data** (CC BY 4.0, Epoch AI). The figures are drawn by JS from bundles at `epoch.ai/generated/inference-scaling-research-mathematics*.js`, which hold every curve and bar as object literals. `src/charts.py` reads them as text (nothing is run) into `inputs/charts.json`; its docstring has the fetch commands. Figures 1, 2 and 4 of the article are redrawn from it; Figure 3 (swarm variants) only for its end points.
- **The run records.** `epoch-research/LeanOpenProblems-results` (public, no licence file, 2.8 GB) holds each run's `info.json` (tokens by type, total cost) and `scores.json` (verdict). It is cloned into scratch; `src/recount.py` reprices GPT-6.2 Astra at release prices and writes only derived numbers to `inputs/recount.json` (solved counts, spends, solve costs, median tokens), and prints the comparison with the chart's step curves. `build.sh` does not run it.

## What differs from the reference
- `extract_article.py`: START `<h2 id="overview"`, END `<h2 id="about-the-authors"` (epoch.ai, Astro); footnote markers `<sup><a href="#user-content-fn-...">` and their back-links dropped. Headings and footnotes carry ids, so margin labels and footnote links use `ah:`.
- `mk_article.py`: `DATA_EXTRA` ships `inputs/charts.json` and `inputs/recount.json` as `window.ARTICLE.ch` and `.rc`.
- `parts/23_js_em_figs.js`: the hero (Figure 1, both models), Fig. 1 (the three shapes of a budget, schematic), Fig. 2 (swarm sizes), Fig. 3 (models compared). The decade table and the recount table are static HTML, checked by `check_page.mjs`.
- `check_page.mjs`: the generic loop kept; the data checks tie curve ends, the decade table, Fig. 2 and Fig. 4 to the numbers in the text, and the recount to the article's solved counts.

## Departures from page-kinds/article.md
- **No live ingredient.** The question is how a few step curves compare; static redraws with the counts in tables teach it, and a slider over budget would only re-read the same curves.
- **No version diff.** The Wayback copy of 17 December could not be fetched (egress blocked in the build sandbox); the report carries no edit note.
- **Few responses.** Five days after publication there was same-day coverage and two Hacker News submissions with no comments; the page says so rather than padding the list.

## Length
Reading 18 minutes plus 1 in closed blocks (measured with `html_utils/audit_pages.mjs`, 2026-12-21), against the article's own 23. The page keeps the four findings in the article's order and adds the recount (every solved count and the curve steps from the released records), the swarm-behind-at-small-budgets reading and the thin-sample caveats; the item-response model stays because it explains finding 3.
