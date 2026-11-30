# How this page is built

Article method: `.claude/skills/explainer-page/page-kinds/article.md`. Copied from the reference folder `whats_new/articles/weight_space_programming/src/` (build.sh, label_ledger.py, the generic loop of check_page.mjs, template parts, 03_css.html) and from `transformers_from_memory/src/` (mk_article.py with `more_note`, extract_article.py for minified sites).

## Build and check
```sh
python3 -I src/extract_article.py <scratch>/post.html 2026-11-30   # from src/: inputs/article.txt (gitignored) and inputs/anchors.txt
python3 -I src/transcribe_figures.py <scratch>/figdata              # from src/: inputs/figures.json from the post's embedded figure data
OMP_NUM_THREADS=2 nice -n 15 uv run --no-project --with numpy python recompute.py   # from src/: inputs/recompute.json
bash src/build.sh                                                   # ../index.html; stops on a missing fragment, an em-dash, a macro
node src/check_page.mjs <page>/index.html                           # from the repo root: controls, widths, C(r) against recompute, prose numbers
```

## Files specific to this page
| File | What it is |
|---|---|
| `extract_article.py` | engram.com (Next.js) copy: START `<article class="blog-post">`, END `</article>`; KaTeX kept as `$TeX$` (the HTML rendering is removed by counting nested spans), sidenote markers dropped, sidenote references kept as lines. |
| `transcribe_figures.py` | The post's interactive figures embed their data as `JSON.parse('...')` modules in one script chunk; split out with `re` and `json.loads` in scratch (never run). Keeps only the numbers the page uses; no dataset samples (Figure 8's data carries snippets of internal emails). |
| `inputs/figures.json` | That transcription (19 KB). |
| `recompute.py`, `inputs/recompute.json` | C(r) by Monte Carlo (8 seeded Gaussian matrices), by the post's closed form, and the authors' curve; Figure 3 ratios; Figure 4 at 16k against extrapolated and a refit of the log-logistic; Figure 8 errors, observed against extrapolated shares, measured ranks outside the trained ranks; Figure 7 slopes. |
| `parts/22_js_ls_figs.js` | Hero, the C(r) widget (closed form by bisection, `window.LSCAP`), Figure 4 bars, Figure 7 slopes, Figure 8 errors, the per-dataset table. |
| `mk_article.py` | `DATA_EXTRA` builds `window.ARTICLE.lora` from the two JSON inputs. |

## Departures from page-kinds/article.md
- **The evidence section rests on the post's own embedded figure data, not only its text.** Nothing is released, but every figure point carries its run; that data showed the 5% claim does not hold (5 of 15), the extrapolation share, and measured ranks outside the trained ranks.
- **Live ingredient: the capacity curve C(r) for one matrix**, one rank slider, inside Reading (no tab), because the single-matrix theory is the part of the post worth reusing and moving rank shows the linear-then-plateau shape and the falling bits per parameter faster than prose.
- **No Wayback diff**: the copy of 24 November 22:35 UTC exists but could not be downloaded from the sandbox (three attempts); the post's structured data gives modified = published.
- **No "Since the article" list from article.json** (nothing found); the block is written by hand.

## Length judgement
Reading 19 minutes core plus 5 in closed details (measured 2026-11-30, `audit_pages.mjs`), against the article's own 19 (4,353 words with its appendix). Right for this post: the page carries the argument in order, the derivation (closed), four redrawn figures and the recomputed evidence the post's text does not give; the captions were cut to their claim where a closed table holds the numbers. Ledger: see `ledger.json` (counts in the report).

## Sources read (30 November 2026)
The post and its embedded figure data; Qwen/Qwen3.5-0.8B `config.json` (revision 2fc0636); the Hacker News thread (item API and Algolia: 131 points, 13 comments); exl3-qlora pull request 190 and `training/lora_capacity.py` (commit 57fd219); arXiv abstracts of 2505.24832 and 2607.21351; a GitHub literature-review issue (8W9aG/openinterpretability 6695, agent-written). Unconfirmed: a mention in Latent Space's AINews (not found by search).
