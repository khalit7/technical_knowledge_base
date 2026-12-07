# How this page is built

The article method is `.claude/skills/explainer-page/page-kinds/article.md`; this `src/` is a copy of `../../claude_code_task_framing/src/` (itself a copy of the reference folder `../../weight_space_programming/src/`, whose README has the table of files), changed as below. Built 2026-12-07.

## Build and check
```sh
python3 src/recompute.py                            # (from the page folder) release dates -> inputs/lags.json, with self-tests
bash src/build.sh                                   # writes ../index.html; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html           # from the repo root: every tab at 390 dark, 920 and 1400 light; the embedded lags against inputs/lags.json; every lag recomputed from its two dates
python3 html_utils/ledger.py init <page> && python3 <page>/src/label_ledger.py && python3 html_utils/ledger.py check <page>
```
To refetch the article: `curl -sL -A '<a desktop browser UA>' <url> -o <scratch>/post.html` (the site's mod_security refuses a short agent string with 406), then `python3 -I src/extract_article.py <scratch>/post.html <date>` from `src/`.
`inputs/article.txt` is gitignored; without it the build uses `fragments.json` and gives the same page.

## What differs from the reference folders
| File | Change |
|---|---|
| `extract_article.py` | URL; START `<article class="post-content">`, END `</article>` (sebastianraschka.com is Jekyll: the title and date sit above the article element, and no heading inside it carries an id, so every margin label is a text fragment). |
| `recompute.py` | This page's own: every printed lag reproduced from public release dates, the two lags on 3 December, and four alternative dating rules. Self-tests assert all nine lags, the 93 and 177 on 3 December and the 84-day China/US gap. |
| `mk_article.py` | `DATA_EXTRA` ships `inputs/lags.json` as `window.ARTICLE.lags`; the "Since the article" heading in Further reading comes from `article.json`'s `since_label` (here "The same week"). |
| `check_page.mjs` | Generic loop kept (with a check that no figure div is left empty, and the Reading tab reselected at the end); the data checks compare the embedded lags with `inputs/lags.json` and recompute every lag and alternative from its two dates. |
| `parts/23_js_ow_figs.js`, `20_read_a.html`, `20_read_c.html`, `03_css.html` (unchanged), `01_head.html` (title), `99_js_tabs.js` (`ow-tab`) | This page's figures and text. |

## Departures from page-kinds/article.md
- **No live ingredient.** Artificial Analysis publishes no per-model Progress Index scores and no uncertainty, so a toy that recomputes lags under a slider would invent its own data. The recomputation is in `recompute.py` and the four sourced alternatives are a static figure instead.
- **A "how robust is it" section in the open flow**, before "How much of this to believe": the post's method is three sentences long, so the page's own contribution is testing it, and the four changed rules are the evidence the verdict rests on.
- **The matching proprietary model is identified for seven of the nine lags**, because the post prints only the two it discusses. Each is the proprietary release exactly the printed number of days earlier, which fixes the whole chart; the method and the risk are stated in Provenance.
- **No author figure.** The post's chart is one WebP without a stated licence: everything is redrawn from its printed labels.
- **No Wayback copy exists** (checked 7 December 2026), so no version diff was possible; the post says it first appeared on LinkedIn, and that copy was not read.

## Length judgement
Reading 10 minutes core plus 3 in closed details (measured 2026-12-07, `audit_pages.mjs`), against the article's own 2. The post is 400 words and one chart, so almost everything on this page is evidence the post does not carry: the recomputation of all nine lags with their matched models, the ruler (why not the Intelligence Index, what IRT buys, what it costs), the four alternative dating rules, and six responses. The first draft measured 12; the IRT detail moved into a closed block and the response notes, the card and the argument were condensed. Ledger: 122 units, core 73, depth 45, volatile 1, fat 3; `ledger.py check` problems 0.
