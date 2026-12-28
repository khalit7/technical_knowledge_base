# How this page is built

An article page (`.claude/skills/explainer-page/page-kinds/article.md`), a reference page, built 2026-12-28 from the `src/` of `whats_new/articles/kaplan_pacing_frontier/` (itself from the reference folder `weight_space_programming/`).

## Build and check
```sh
python3 -I src/extract_article.py <scratch>/post.html 2026-12-28   # from src/: the article to inputs/article.txt (gitignored) and inputs/anchors.txt
bash src/build.sh                                                   # recompute.py, mk_article.py, assemble ../index.html; stops on a missing text fragment
node src/check_page.mjs <page>/index.html                           # from the repo root: controls, three viewports, the toy, embedded data, prose numbers
python3 html_utils/ledger.py init <page> && python3 src/label_ledger.py && python3 html_utils/ledger.py check <page>
```

## Files this page adds or changes
| File | What |
|---|---|
| `inputs/figures.json` | Every number the figures draw, transcribed from the article's tables, captions and the printed labels of its Figure 7 SVG, with the source of each block. |
| `recompute.py` | Recomputes the derived numbers (the swapped coefficients and the two optimal token counts, the design effect, the two formulas of Figure 6, error-to-residual ratios, coverage shares, Case 4 multiples) into `inputs/derived.json`. |
| `parts/23_js_st_figs.js` | Seven static figures, drawn from `window.ARTICLE.fig` or computed from printed coefficients. |
| `parts/24_js_st_toy.js` | The design-effect toy: exact false-positive curve and a seeded simulation on click (never on load). |
| `check_page.mjs` | The generic loop, plus: every slider value, the simulation against the exact curve, figure labels, embedded data, the prose numbers, two numbers recomputed independently. |
| `extract_article.py` | URL and START/END for cimeister.github.io (Hugo Blox), Hugo footnote markers dropped. |
| `mk_article.py` | The DATA_EXTRA comment; "1 point" in the singular. |

## Departures from page-kinds/article.md
- **Margin labels use real section ids (`ah:`)**; claims use text fragments (44, all checked). No fragment sits in a figure caption (those are inside closed boxes on the article's page) or contains a dash (the extract writes `--`).
- **The live ingredient is a widget, not a recompute of the article's fits.** No per-run data or code is released with the post; the toy teaches the mechanism behind Case 1 (the design effect), which reading states but does not show moving. Its defaults reproduce the article's example independently.
- **Part II's four cases are kept whole and each gets its appendix in one closed block**, because the evidence judgement depends on what the appendix discloses (post hoc choices, the low-budget location of Case 2's misses, the alternative formula of Case 4).
- **No figure of the article's is embedded**: its licence (CC BY-NC-ND 4.0) forbids adaptations, and a redraw from printed numbers matches the page's colours and lets the AI buddy cite each value.

## Length
Reading 27 minutes core plus 8 in closed details (measured 2026-12-28 with `html_utils/audit_pages.mjs`), against the article's own 83 minutes of main text (108 with its appendix). It carries the motivating example, the three concepts with their worked cases, the four experiments with their controls and checks, the guidance table, the evidence judgement and the responses; the appendix detail and the full symptom table are closed. Ledger: 290 units, core 190, depth 93, volatile 4, fat 3, problems 0.

## Sources read (28 December 2026)
The post (fetched 28 December; metadata: published and modified 21 December; Wayback offline that day, no diff); its figure SVGs for printed labels; Held's Delphi post (11 May 2026); arXiv records of Kricheli, Reid and Sarkar (2605.08541, 8 May 2026), Mlodozeniec and Frei (2610.34514, 25 October 2026), DataDecide (2504.11393); Hacker News items 51007361 and 51018444 (Algolia API); TLDR AI of 22 December 2026. Web searches found no other discussion or reply.
