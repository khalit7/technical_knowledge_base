# How this page is built

The article method is `.claude/skills/explainer-page/page-kinds/article.md`; this `src/` is a copy of `../../search_smuggling/src/` (itself from the reference `weight_space_programming/src/`), changed as below. Built 2026-12-21. A reference page (an article page), not a lesson.

## Build and check
```sh
bash src/build.sh                                   # writes ../index.html; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html           # from the repo root: every control, 390 dark, 920 and 1400 light; derived numbers against the post's printed ones; figure numbers in the text
python3 src/label_ledger.py                         # after `python3 html_utils/ledger.py init <page>`; then `ledger.py check <page>`
```
To refetch: `curl -sL -A 'Mozilla/5.0' https://transformer-circuits.pub/2026/birthyears/index.html -o <scratch>/post.html`, then `python3 -I src/extract_article.py <scratch>/post.html <date>` (writes `inputs/article.txt`, gitignored, and `inputs/anchors.txt`).

## The data, and what stays out of the repo
- **The post's figure data.** Each figure loads `data/<figure>.json` beside the post. `src/recompute.py <scratch dir>` reads four (`data/fame-lines.json`, `data/sufficiency.json`, `data/other-models.json`, `cloud/6-0.json` for Giorgos Skrekis) and writes `inputs/derived.json`: derived numbers only, with each input's sha256. No licence is stated, so the files stay in scratch; `build.sh` does not run it.
- **methods.md** (also served as `methods.html`, with heading ids) is read for the protocol and the robustness tables; Fig. 5's rows are transcribed from its "How much the choices matter" table into `recompute.py`.
- The "neurons for half" rule (linear in log k where a line first reaches 50%) is methods.md's; it reproduces its printed table (1, 1.6, 4, 17, 50, 92, 152) and Figure 8's "Plotted" column exactly, which `check_page.mjs` asserts.

## What differs from the reference
- `extract_article.py`: START `<d-article>`, END `</d-article>` (Distill template); the figures' hidden template strings (`<span hidden data-key=...>`) are dropped; single-quoted ids are read. Footnotes stay inline in brackets, but the live page shows them only in pop-ups, so no fragment is taken from footnote text.
- `mk_article.py`: `DATA_EXTRA` ships `inputs/derived.json` as `window.ARTICLE.der`.
- `parts/23_js_bn_figs.js`: the hero (neurons for half per fame level), Fig. 2 (recovered against removed, a two-way switch), Fig. 3 (Skrekis's summed pushes, a seven-step animation with its step list), Fig. 4 (per model), Fig. 5 (the test's choices).
- `check_page.mjs`: the generic loop kept; the data checks tie the derived numbers to the post's printed ones and every figure number to the page text, and confirm Fig. 3 does not move under reduced motion.

## Departures from page-kinds/article.md
- **No live ingredient.** Nothing can be run (a 550B model); the post's own interactive figures already let the reader browse neurons. The page's addition is the figures redrawn from the post's data, Skrekis's cloud stepped through, and the methods' robustness table put next to the headline.
- **Responses are thin.** Three days after publication: two Hacker News submissions of 3 points, one summary, no reply from Goodfire. The authors' own "Not in the post" checks are listed as the main response.
- **No version diff.** The Wayback copy of 18 December could not be fetched (egress blocked in the build sandbox).

## Length
Reading 18 minutes plus 3 in closed blocks (measured with `html_utils/audit_pages.mjs`, 2026-12-21), against the post's own 8 (methods.md is another 55). The page runs past the post because the evidence that decides the verdict (choices made after seeing results, how the one-neuron share moves with each, the selection behind Figures 7 and 8) is in methods.md, not the post. Ledger: 173 units, core 125, depth 41, volatile 4, fat 3; `ledger.py check` problems 0.
