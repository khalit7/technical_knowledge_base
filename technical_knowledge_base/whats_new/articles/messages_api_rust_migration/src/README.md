# How this page is built

An article page (`.claude/skills/explainer-page/page-kinds/article.md`), copied from `whats_new/articles/cloudflare_kv_cache_exposure/src/` (itself from the reference folder `weight_space_programming`), with `extract_article.py` from `transformers_from_memory`.

## Build and check
```sh
python3 src/recompute.py                            # the fingerprint toy's records, with Python's own json -> inputs/fingerprints.json
bash src/build.sh                                   # writes ../index.html; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html <shots dir outside the repo>
                                                    # from the repo root: every control, 390 dark, 920 and 1400 light; the toy against
                                                    # fingerprints.json on all 8 bug combinations; both animations autoplay, nothing moves
                                                    # under reduced motion; step-list lengths; prose numbers; figure screenshots
python3 html_utils/ledger.py init <page>; python3 src/label_ledger.py; python3 html_utils/ledger.py check <page>
```
`extract_article.py` here: URL and START/END set for anthropic.com (Next.js: `<div class="PA4F1q_body" data-article-body="true"` up to the authors block `<section class="UxquqW_Section theme-slate">`), plus one rule that turns the post's `<pre>` record example into lines. The class names are hashed and will change when the site is rebuilt: re-find them before re-extracting. Headings carry no ids (the ids in the HTML are UI widgets), so `inputs/anchors.txt` is empty and every margin label is a text fragment.

## Files that are this page's own
| File | What it is |
|---|---|
| `recompute.py`, `inputs/fingerprints.json` | The fingerprint toy: eight made-up requests, a prompt built with Python's `json.dumps` defaults and by a port with up to three bugs (missing web_search description, schema keys sorted, non-ASCII written as is), the first-difference record for every bug combination. |
| `parts/22_js_mr_match.js` | Hero: the printed points of the article's Figure 6 and the April test pass rate, by period. |
| `parts/23_js_mr_path.js` | Section 1: the partial and full ports' request paths (Figure 2 redrawn), crossings numbered. |
| `parts/24_js_mr_shadow.js` | Section 3: one shadowed request, six steps (`sx-shadow`). |
| `parts/25_js_mr_fp.js` | Section 4: the toy (same rules as `recompute.py`, exposed as `window.MR_FP` for the check). |
| `parts/26_js_mr_loops.js` | Section 5: the web-search bug through the three loops, seven steps (`sx-loops`). |

## Departures from page-kinds/article.md
- **The post's numbers live mostly in its figures**, which are PNGs without an open licence: the page uses only their printed labels and their alt descriptions (24%, 6.5%, 99.6%; about 70%, more than 80%, about 20%; the merged-change counts), redraws three figures, and never reads a curve. The hero therefore shows points by period, not a time series.
- **The live ingredient is a toy with real serialisation, not the article's data** (none is released): it reproduces the post's Figure 9 lesson (the first difference hides later ones; one bug can leave two fingerprints) from Python's own `json` behaviour, the one mechanism the post names concretely.
- **The weightiest "response" predates the article**: the same team's Latent Space interview (27 October) gave smaller figures (40 to 50% CPU, 10 to 20% time to first token); it is labelled an earlier account and set beside the post's numbers in section 6.
- **No Wayback copy existed** on 30 November, so no earlier version could be diffed.

## Length judgement
Reading 17 minutes core plus 1 in closed details (measured 2026-11-30, `audit_pages.mjs`), against the article's own 19 (4,463 words with captions). Long for one post, and right here: the page carries the argument in the post's order, four visuals and a toy, the evidence judgement (the post's figures need their scope spelled out: inputs only, a changing sample, fleet before-and-after readings), and the earlier smaller figures. Condensed once after the first draft (section 2's opening, section 3's intro, section 6's pace sentence, section 7). Ledger: 174 units, core 135, depth 35, volatile 2, fat 2, problems 0.

## Sources read (30 November 2026)
The post (live; metadata published 25 November, modified 16:27 UTC the same day) and its sixteen figures (viewed, not stored); the Hacker News item and all comments (API); the Latent Space episode page and its automatic transcript around 56:05; explainx.ai's claimed-vs-verified piece and its 25 November banner; crystal-method.com's 3 November summary of an X post; Bun's "Rewriting Bun in Rust"; GitHub's Scientist post (title and URL); LiteLLM's 26 October migration post. Diffy's post returned 403: its year is unconfirmed. Not found: any independent measurement, released code or data, or a critique of the method.
