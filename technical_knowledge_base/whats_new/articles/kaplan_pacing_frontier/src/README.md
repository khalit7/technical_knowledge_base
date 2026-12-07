# How this page is built

The article method is `.claude/skills/explainer-page/page-kinds/article.md`; this `src/` is a copy of the newest article folder `whats_new/articles/claude_code_task_framing/src/` (itself a copy of the reference `weight_space_programming/src/`), changed as below. Built 2026-12-07.

## Build and check
```sh
bash src/build.sh                                   # writes ../index.html; runs recompute.py, then mk_article.py; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html           # from the repo root: every control, 390 dark, 920 and 1400 light; the embedded chart data against inputs/; the derived numbers recomputed independently
python3 src/label_ledger.py                         # after `python3 html_utils/ledger.py init <page>`; then `ledger.py check <page>`
```
To refetch the article and its chart data (neither download enters the repo):
```sh
curl -sL -A 'Mozilla/5.0' https://www.anthropic.com/research/measuring-capabilities-pacing-frontier -o <scratch>/post.html
curl -sL https://epoch.ai/data/benchmark_data.zip -o <scratch>/bd.zip && unzip <scratch>/bd.zip -d <scratch>/bd
python3 -I src/extract_article.py <scratch>/post.html 2026-12-07          # from src/: writes inputs/article.txt (gitignored) and inputs/anchors.txt
python3 -I src/transcribe.py <scratch>/post.html <scratch>/bd/epoch_capabilities_index/eci_scores.csv 2026-12-07   # writes inputs/figures.json
```

## Files this page adds
| File | What |
|---|---|
| `transcribe.py` | the article's four charts (Figures 1 to 4) read from the CSV strings in the page's own data payload, plus Epoch AI's ECI for every model the charts name, into `inputs/figures.json`. Nothing is read off an image. |
| `recompute.py` | every number the page labels derived, into `inputs/derived.json` (speed-ups, same-loss gains, the AECI minus ECI gaps, Kendall's tau over the 2026 Claude releases, the audit steps and overlaps). Exact decimals, half-up. |
| `parts/23_js_kp_figs.js` | the six figures (hero capability-against-loss, the two time curves, AECI against ECI, the gaming diagram, the audit scores, the index gap), drawn from `window.ARTICLE.fig` and `.der`. |

## What differs from the reference
- `extract_article.py`: START `<div class="PA4F1q_body" data-article-body="true"`, END `</article>` (anthropic.com/research). Section headings carry real ids, so three margin labels use `ah:`; the rest are `ar:` text fragments.
- `mk_article.py`: `DATA_EXTRA` ships `inputs/figures.json` and `inputs/derived.json` to the page; `since()` now expands a `n:` link (an entry may point at a knowledge base page); the Further reading heading reads "Since the article" rather than "Since the article (papers that build on it)", since this article's follow-ups are not papers.
- `build.sh`: runs `recompute.py` before `mk_article.py`.
- `check_page.mjs`: the generic loop kept; the data checks compare the embedded `window.ARTICLE` against `inputs/figures.json` and `inputs/derived.json`, recompute five derived numbers and the two loss speed-ups from the chart data independently, confirm the same-loss groups really share one loss, and require every headline number in the page's text.

## Departures from page-kinds/article.md
- **No live ingredient.** The essay releases no model, code or data: its evidence is four charts. The cross-check that teaches most (the article's unpublished index against Epoch's public one, over the 31 models both score) is a static figure, because the reader learns the pattern by seeing it, not by moving a control.
- **A "where it moves the knowledge base" list with no new mechanism.** This page owns only the argument, its evidence and the cross-check; loss, scaling, RL, indices and audits stay with their owners.
- **The Wayback Machine has no copy from before 7 December**, although the page's structured data gives a modification on 5 December, so no version diff was possible. Said in Provenance.
- **No author figures.** Anthropic's post carries no reuse licence, so every figure is redrawn as SVG from the chart data its own page ships.

## Length
Reading 20 minutes plus 3 in closed blocks (measured with `html_utils/audit_pages.mjs`, 2026-12-07), against the article's own 16. The extra is evidence the essay does not carry: the Epoch cross-check on every example and on all 31 shared models, the loss and capability speed-ups computed from its charts, the audit intervals, and the verdict. Provenance, the dating rules and the speed-up method sit in closed blocks. Ledger: 192 units, core 138, depth 50, volatile 2, fat 2; `ledger.py check` problems 0.
