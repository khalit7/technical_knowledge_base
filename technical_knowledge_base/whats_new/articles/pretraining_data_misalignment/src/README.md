# How this page is built

The article method is `.claude/skills/explainer-page/page-kinds/article.md`; this `src/` is a copy of the newest article folder `whats_new/articles/kaplan_pacing_frontier/src/` (itself from the reference `weight_space_programming/src/`), changed as below. Built 2026-12-14.

## Build and check
```sh
bash src/build.sh                                   # writes ../index.html; runs recompute.py, then mk_article.py; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html           # from the repo root: every control at 390 dark, 920 and 1400 light; embedded data against inputs/; derived numbers recomputed; the animation's autoplay, steps and reduced motion
python3 src/label_ledger.py                         # after `python3 html_utils/ledger.py init <page>`; then `ledger.py check <page>`
```
To refetch the article and re-read its charts (neither the HTML nor the PNGs enter the repo):
```sh
curl -sL -A 'Mozilla/5.0' https://alignment.anthropic.com/2026/pretraining-misalignment/ -o <scratch>/post.html
python3 -I src/extract_article.py <scratch>/post.html 2026-12-14          # from src/: writes inputs/article.txt (gitignored) and inputs/anchors.txt
for i in 5 6 8 9 11 17 22 29; do curl -sL -A 'Mozilla/5.0' -o <scratch>/fig$i.png https://alignment.anthropic.com/2026/pretraining-misalignment/fig$i.png; done
python3 -I src/transcribe.py <scratch> 2026-12-14                         # needs Pillow (not in the repo .venv); writes inputs/figures.json
```

## Files this page adds
| File | What |
|---|---|
| `transcribe.py` | Reads Figures 5, 6, 8, 9, 15, 19 and 26 from the post's PNGs: dot centroids, hollow-dot outlines, bar tops and whisker ends, mapped through each chart's own gridlines (about +-0.05 points); Figure 11 and Figure 8's bar labels as printed. Nothing is read by eye. Output `inputs/figures.json`. |
| `recompute.py` | Every number labelled derived (reductions, seed ranges, sampling error, the Figure 9 means that reproduce the text's 12% to 9%, the Appendix C funnel, the share of the prefixing effect undone per checkpoint), exact decimals. Output `inputs/derived.json`. |
| `parts/23_js_pm_figs.js` | Eight static figures drawn from `window.ARTICLE.fig` and `.der`. |
| `parts/24_js_pm_fun.js` | The elicitation ladder (`RD.anim`, six steps, step list `sx-fun`). |

## What differs from the reference
- `extract_article.py`: START `<h2 id="intro"`, END `</d-article>` (alignment.anthropic.com, Distill template). Headings carry ids, so every margin label uses `ah:`; inline links are `ar:` fragments. Footnotes are inline in the extract but render as hover notes on the site, so no fragment is taken from a footnote.
- `check_page.mjs`: generic loop kept; the data checks are this page's (numbers in captions, independent recomputes, the transcription's internal consistency, the animation).
- `mk_article.py`, `build.sh`, `label_ledger.py`: unchanged.

## Departures from page-kinds/article.md
- **Charts transcribed from pixels.** The post publishes no data and every chart is a PNG, so values are "read from figure" by a script calibrated on gridlines. Two internal checks pass (Figure 5's mean panel against its four panels within 0.01; Figure 9 against the text's 12% to 9%).
- **No live ingredient.** Nothing is released, and the obvious toy (expected incidents per deployment) would need an unprompted rate the article does not give (viz_ideas.md, R.1). The one animation is a step sequence of the article's own counts.
- **No version diff.** The Wayback Machine's copy (10 December) could not be fetched through this machine's proxy.
- **The evaluation prompt in Appendix D and the transcripts are not reproduced**, in line with the post's own request that evaluation material stay out of corpora; the post's canary strings are not copied either.

## Length
Reading 26 minutes plus 3 in closed blocks (`html_utils/audit_pages.mjs`, 2026-12-14), against the article's 28 minutes of main text (37 with appendices, without the Appendix D prompt). The extra over a summary is evidence the post does not print: transcribed values in every caption, the seed-range overlap after post-training, the 12% to 9% recompute and what it depends on, the base-against-chat goal-guarding ratio, the elicitation funnel's bound. Appendix incidents sit in a closed block. Ledger: 248 units, core 191, depth 54, volatile 1, fat 2; `ledger.py check` problems 0.
