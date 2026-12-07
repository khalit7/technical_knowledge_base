# How this page is built

The article method is `.claude/skills/explainer-page/page-kinds/article.md`; this `src/` is a copy of the newest article folder, `whats_new/articles/claude_code_task_framing/src/` (itself a copy of the reference folder `weight_space_programming/src/`), changed as below. Built 2026-12-07.

## Build and check
```sh
bash src/build.sh                                   # writes ../index.html; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html           # from the repo root: every control, 390 dark, 920 and 1400 light; figure numbers in captions; the figure data against inputs/
python3 src/label_ledger.py                         # after `python3 html_utils/ledger.py init <page>`; then `ledger.py check <page>`
```
To refetch the article: `curl -sL -A 'Mozilla/5.0' <url> -o <scratch>/post.html`, then `python3 -I src/extract_article.py <scratch>/post.html <date>` from `src/` (writes `inputs/article.txt`, gitignored, and `inputs/anchors.txt`).

## What differs from the reference
- `extract_article.py`: START `<div class="prose rp-prose">`, END `<div class="rp-end">` (the site's Jekyll research-post layout). Its figures are inline SVG drawn by inline scripts, so `<script>`, `<svg>` and the replay `<button>`s are dropped before the text is taken; citation markers (`<sup role="doc-noteref">`) are dropped so they cannot split the words of a fragment; `</dt>` and `</dd>` end a block (the eBPF-to-ext comparison is a definition list). Section headings carry ids, so most margin labels use `ah:`.
- `mk_article.py`: `DATA_EXTRA` ships `inputs/sawtooth.json`, the post's own series for its opening figure, so the page redraws it from the post's data rather than by eye.
- `parts/23_js_eb_figs.js`: four static figures (hero: ext around Claude Code; the guardrail counts; the compaction sawtooth; the spending runs); `window.EBD` holds the counts the captions quote.
- `check_page.mjs`: the generic loop kept; the data checks compare the shipped sawtooth with `inputs/sawtooth.json`, confirm every figure number appears in a caption, and recompute the derived numbers (the 4,454 edit split, 92% and 52% as runs of 25, the admitted-token share, Exo's 45% and 85% overspend, the effort table's cheapest-by-cost level).

## Departures from page-kinds/article.md
- **No live ingredient.** Nothing is released (no code, policies, logs or tasks; a waitlist instead), the mechanism is a solver call rather than something a reader can step through usefully, and the one thing worth replaying, a policy against a rule, would need extLang and Z3 in the browser for little teaching gain. The figures redraw the post's own run data instead, and the derived arithmetic lives in the check script. Recorded in `viz_ideas.md`.
- **A results table rather than a section per experiment.** The post has eight experiments; a section each would run past the post itself. The table carries every setup with its run count (the number that decides how much to believe), and the two experiments with a mechanism worth drawing (thrashing, the spending cap) get their own split sections.
- **No author figures.** The post's figures are interactive SVG with no stated licence; three are redrawn from the data the page embeds, credited in the captions.
- **No Wayback copy existed on 7 December**, so no version diff; the post carries no edit note.

## Length
Reading 20 minutes plus 2 in closed blocks (measured with `html_utils/audit_pages.mjs`, 2026-12-07), against the article's own 34. The condensing is in the evaluation (eight experiments as one table) and in the Exo section; what the page adds is the evidence judgement, the run counts beside each number, the recount of the effort table and the responses. Ledger: 173 units, core 127, depth 42, volatile 2, fat 2; `ledger.py check` problems 0.
