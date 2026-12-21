# How this page is built

The article method is `.claude/skills/explainer-page/page-kinds/article.md`; this `src/` is a copy of `../../search_smuggling/src/` (itself from the reference `weight_space_programming/src/`), changed as below. Built 2026-12-21. A reference page (teaching contract: article pages are references).

## Build and check
```sh
bash src/build.sh                                   # writes ../index.html; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html           # from the repo root: every tab at 390 dark, 920 and 1400 light; the recomputed numbers against the post; figure numbers in the text
python3 src/label_ledger.py                         # after `python3 html_utils/ledger.py init <page>`; then `ledger.py check <page>`
```
To refetch the article: `curl -sL -A 'Mozilla/5.0' <url> -o <scratch>/post.html`, then `python3 -I src/extract_article.py <scratch>/post.html <date>` from `src/` (writes `inputs/article.txt`, gitignored, and `inputs/anchors.txt`).

## The data, and what stays out of the repo
`src/recompute.py` reads public data fetched into scratch (its docstring gives each URL) and writes only derived numbers to `inputs/derived.json`: the RTEB DS1000Retrieval duplicate counts and the nDCG of a relevant document at rank 2 (sha256 of the input recorded), the GDPx attempt scores and run lengths from the published rollout pages, Epoch AI's review verdict counts, and the character and code-span counts of DeepSWE's etree prompt. Nothing downloaded is executed (the OfficeQA grader's regex was applied to the post's strings by hand; the authors' RTEB zip was not run). `build.sh` does not run `recompute.py`.

## What differs from the reference
- `extract_article.py`: START `<section id="background"`, END `</main>` (hamel.dev, Quarto; the footnotes appendix is kept); Quarto footnote markers (`a.footnote-ref`) and back-links (`a.footnote-back`) are dropped. Sections and footnotes carry ids, so margin labels and footnote links use `ah:`.
- `mk_article.py`: `DATA_EXTRA` ships `inputs/derived.json` as `window.ARTICLE.der`.
- `parts/23_js_hb_figs.js`: the hero and Figs. 1 to 4, all static SVG (`src/viz_ideas.md`).
- `check_page.mjs`: the generic loop kept; the data checks tie the recomputed numbers to the post's and every figure number to the page text.
- `99_js_tabs.js`: storage key `hb-tab`.

## Departures from page-kinds/article.md
- **No live ingredient.** The evidence is a set of examples in other people's data; the page's addition is rechecking them (recompute.py and the read-by-hand list in the provenance block).
- **No author figures.** The post's screenshots carry no reuse licence; Fig. 2 is a labelled schematic.
- **No version diff.** The Wayback copy of 18 December exists but the archive was unreachable from the build machine; the post carries no edit note.
- **Findings grouped by step, not in the post's order.** The post's own recap groups them this way; each keeps its "in the article" label to its section.

## Length
Reading 19 minutes plus 5 in closed blocks (measured with `html_utils/audit_pages.mjs`, 2026-12-21), against the article's own 23 (of which about 480 words are the quoted DeepSWE prompt). The footnote catalogue and the commercial ties sit in closed blocks; the main line keeps the eleven findings, the method and the evidence judgement. Ledger: 236 units, core 155, depth 74, volatile 5, fat 2; `ledger.py check` problems 0.
