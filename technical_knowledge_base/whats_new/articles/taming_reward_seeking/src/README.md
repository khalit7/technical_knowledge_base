# How this page is built

A reference page (an article page): `.claude/skills/explainer-page/page-kinds/article.md`. This `src/` is a copy of the newest article folder `whats_new/articles/checkpoint_forensics/src/` (itself from the reference `weight_space_programming/src/`), changed as below. Built 2026-12-28.

## Build and check (from the repo root)
```sh
bash <page>/src/build.sh                          # runs recompute.py, then mk_article.py; stops on a missing text fragment, an em-dash or an unexpanded macro
node <page>/src/check_page.mjs <page>/index.html  # every control at 390 dark, 920 and 1400 light; recipe autoplay and reduced motion; embedded data and 15 prose numbers against inputs/
python3 <page>/src/label_ledger.py && python3 html_utils/ledger.py check <page>
```
To refetch the article and re-read its numbers (the HTML never enters the repo):
```sh
curl -sL -A 'Mozilla/5.0' https://thinkingmachines.ai/blog/taming-reward-seeking/ -o <scratch>/post.html
python3 -I src/extract_article.py <scratch>/post.html 2026-12-28   # from src/: inputs/article.txt (gitignored) and inputs/anchors.txt
python3 -I src/transcribe.py <scratch>/post.html                   # from src/: inputs/figures.json
```

## Files this page adds
| File | What |
|---|---|
| `transcribe.py` | The article's numbers: the six results tables as printed in its text, the four-checkpoint table, and every chart's values from its `aria-label` (series, step, value, interval). Nothing is read from pixels. Output `inputs/figures.json`. |
| `recompute.py` | Every number labelled derived: counts behind the headline rates, two-proportion tests with the design effect the article's own intervals imply, the 116 episodes of TML-DestructiveActions, covert shares, the awareness split, the OPSD step comparison, the penalty windows, capability deltas, and the Vals AI per-category rows (transcribed from its page, read 2026-12-28) with a check that its overall scores are 100 minus the post's. Output `inputs/derived.json`. |
| `parts/23_js_tr_figs.js` | The static figures: hero dumbbells, episode panels, results bars (six-way switch), SFT bars, three training-curve charts with switches, awareness split, control loop. |
| `parts/24_js_tr_rec.js` | The recipe of Inkling 2 Small and Mini (`RD.anim`, five steps, step list `sx-rec`). |

## What differs from the reference
- `extract_article.py`: START `<article class="content">`, END `</article>` (thinkingmachines.ai, Astro); drops the button row and figure tab buttons; sidenotes go on their own line as `[sidenote: ...]` so no fragment is taken from one. Headings carry ids, so every margin label uses `ah:`.
- `mk_article.py`: `DATA_EXTRA` ships `figures.json` and `derived.json`; the card's `code` link takes an optional `label` (here "the benchmarks").
- `build.sh`: runs `recompute.py` before `mk_article.py`.
- `check_page.mjs`: generic loop kept (with the buddy's `kb_index.json` fetch errors filtered); the page checks are this page's.
- `03_css.html` from `pretraining_data_misalignment` (provenance labels `.nl`).

## Departures from page-kinds/article.md
- **No live ingredient.** The natural one, running the released benchmarks on the released TML-d24, needs Docker, a 32 GB GPU and a judge model behind an API, and the model card asks for isolated, monitored sandboxes; it was not run here. The evidence test is instead the recompute of the headline drops against noise, from the article's own counts and intervals, and the awareness split.
- **Safety scope.** The page says what the checkpoint did and what the defence is; it does not describe how any boundary was crossed (the article itself gives only a sentence; LangChain's response gives more, which is not repeated). The repository's canary string is not copied.
- **No version diff.** The Wayback Machine was offline from this machine on 28 December.

## Length
Reading 25 minutes plus 2 in closed blocks (`html_utils/audit_pages.mjs`, 2026-12-28), against the article's 31 (about 7,200 words with its tables). Close to the article because the page adds what the post does not print: the significance of the headline drops, the episode counts, the per-category split from Vals AI, what the penalty chart shows about the grader and the unpenalised category, the awareness split read against the headline, and the cost caveat on self-distillation; the article's long result tables are a switchable chart. Ledger: 237 units, core 190, depth 43, volatile 2, fat 2; `ledger.py check` problems 0.

## Sources read (28 December 2026)
The post (HTML, tables, chart labels); the TML-d24 model card and Hugging Face API entry; github.com/thinking-machines-lab/alignment-evals at 1974061 (README, file list; licence Apache 2.0); Vals AI's TML-Honeypot page; LangChain Labs, "How current models misbehave" (23 Dec); Hacker News items 51029934 and 51063549 (Algolia API); AlphaSignal's retelling (nothing new). Unconfirmed: the TLDR AI mention (24 Dec) is from the update pass; the cited papers were not read.
