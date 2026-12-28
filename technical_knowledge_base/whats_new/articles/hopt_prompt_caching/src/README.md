# How this page is built

The article method is `.claude/skills/explainer-page/page-kinds/article.md`; this `src/` is a copy of `whats_new/articles/agent_harnesses_ebpf/src/` (the same blog, the same Jekyll layout), changed as below. Built 2026-12-28. A reference page (article), not a lesson.

## Build and check
```sh
bash src/build.sh                                   # writes ../index.html; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html           # from the repo root: every control, 390 dark, 920 and 1400 light; the stepper autoplays and stays still under reduced motion; figure data against captions and prose
python3 src/label_ledger.py                         # after `python3 html_utils/ledger.py init <page>`; then `ledger.py check <page>`
```
To refetch the article: `curl -sL -A 'Mozilla/5.0' <url> -o <scratch>/post.html`, then `python3 -I src/extract_article.py <scratch>/post.html <date>` from `src/` (writes `inputs/article.txt`, gitignored, and `inputs/anchors.txt`).

## What differs from the copied folder
- `extract_article.py`: only `URL` changed (same START/END as the eBPF post).
- `mk_article.py`: `DATA_EXTRA = {}`; the figure data lives in `parts/23_js_hp_figs.js` as `window.HPD` (the post's Figure 9 rows; Nanobot's token counts from the post and its totals from issue #6817).
- `parts/23_js_hp_figs.js`: three static figures (hero: the 11 findings; four ways a request loses its cache; Nanobot's bill split) and one `RD.anim` stepper (one HOpt round, step list `#sx-loop`).
- `check_page.mjs`: generic loop kept; data checks tie every hero number to the closed list under the hero, recount 11 = 5 + 6 and the per-harness counts, recompute the Nanobot dollar split at Opus 5.5 prices and check it against the caption, check that the extra cache reads the fix implies agree with the totals, and check the stepper autoplays in view and not under reduced motion.

## Departures from page-kinds/article.md
- **No live ingredient.** The natural one, a cache-hit simulator with markers and the 20-block lookback, already exists on the context window page (Advanced, B2), with the same rules and a lookback preset; this page links it. What the article adds is specific bugs, drawn in the four-case figure. The 11 findings' captures are not released, so no replay of them is possible either.
- **Sources beyond the post carry part of the evidence.** The upstream issues and pull requests (Nanobot #6817 and #6884, Qwen Code #18498 and #18502), the merged and unmerged diffs read through anonymous git fetches, and HOpt's `hopt/measure.py` decided several trust points (the SDK claim, the PDF case, padding in replays, merge status). They are linked as "beyond the article".
- **No author figures**: PNG and GIF images with no stated licence; three figures are redrawn from printed numbers, the HOpt stepper drawn from the post's description.
- **No Wayback copy existed on 28 December**, so no version diff.

## Length
Reading 15 minutes plus 3 in closed blocks (`html_utils/audit_pages.mjs`, 2026-12-28), against the article's own 15. A first draft measured 19; the per-finding list under the hero, the author's Qwen Code issue numbers and the replay-code notes moved into closed blocks, and the HOpt step list, the trust bullets and the card were condensed. The page's length over a short post is the evidence judgement, the upstream responses and the code reading, which the post does not have. Ledger: 185 units, core 122, depth 59, volatile 2, fat 2 (the header line); `ledger.py check` problems 0.
