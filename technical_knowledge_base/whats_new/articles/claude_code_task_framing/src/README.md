# How this page is built

The article method is `.claude/skills/explainer-page/page-kinds/article.md`; this `src/` is a copy of the reference folder `whats_new/articles/weight_space_programming/src/` (its README has the table of files), changed as below. Built 2026-11-30.

## Build and check
```sh
bash src/build.sh                                   # writes ../index.html; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html           # from the repo root: every control, 390 dark, 920 and 1400 light; figure numbers in captions; derived numbers recomputed
python3 src/label_ledger.py                         # after `python3 html_utils/ledger.py init <page>`; then `ledger.py check <page>`
```
To refetch the article: `curl -sL -A 'Mozilla/5.0' <url> -o <scratch>/post.html`, then `python3 -I src/extract_article.py <scratch>/post.html <date>` from `src/` (writes `inputs/article.txt`, gitignored, and `inputs/anchors.txt`).

## What differs from the reference
- `extract_article.py`: copied from `transformers_from_memory` (the more robust version); START `<a id="main"></a>`, END `<h2 id="notes">`; the site hard-wraps paragraphs in its HTML source, so line breaks inside a block become spaces before blocks are split; `<aside class="fnote">` margin notes end a block and footnote markers (`<sup class="fn">`) are dropped.
- `mk_article.py`: `DATA_EXTRA = {}`; the Further reading note under the article comes from `article.json`'s `more_note`.
- `parts/23_js_tf_figs.js`: five static figures (hero forest plot, design, two rounds, the gap split, the 28 November timeline); `window.TFD` holds their numbers.
- `check_page.mjs`: the generic loop kept; the data checks confirm every figure number appears in the captions or closed blocks, and recompute the derived numbers (percentages, the Fisher p of 7 of 18 against 1 of 19, the 28 of 33 rerun score).

## Departures from page-kinds/article.md
- **No live ingredient.** Nothing is released (no per-task scores, transcripts or code; the repository the first version promised is gone), so there is nothing to replay, and the design is simple enough that reading teaches it. The derived arithmetic is in the check script instead.
- **A "three versions" section in the open Reading flow**, not only in Provenance: the post was rewritten twice within hours, the HN thread argues with the first version, and the changes (timeouts conceded, 25% to 7%, the word sabotage dropped) are part of the verdict.
- **No author figures.** The post's own PNGs carry no licence (the KernelBench diagram it reuses is MIT, but a drawing of the task serves better here); every figure is redrawn from the printed labels, alt text and prose numbers.
- **The Wayback Machine copy (10:44 UTC, 28 November) could not be fetched from this machine**; the first and second versions were read from third-party copies (wpnews.pro stamped 10:37 UTC; munderdiffl.in, checked 28 November). A later builder should diff the Wayback copies directly.

## Length
Reading 14 minutes plus 3 in closed blocks (measured with `html_utils/audit_pages.mjs`, 2026-11-30), against the article's own 9. The extra is the evidence: the version history, the counting decomposition, Anthropic's rebuild and the responses, none of which the post itself holds. Figure number lists and the rerun-size bookkeeping sit in closed blocks. Ledger: 159 units, core 104, depth 50, volatile 2, fat 3; `ledger.py check` problems 0.
