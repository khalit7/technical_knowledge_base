# How this page is built

The article method is `.claude/skills/explainer-page/page-kinds/article.md`; this `src/` is a copy of the newest article folder `whats_new/articles/kaplan_pacing_frontier/src/` (itself from the reference `weight_space_programming/src/`), changed as below. Built 2026-12-14.

## Build and check
```sh
bash src/build.sh                                   # writes ../index.html; runs recompute.py, then mk_article.py; stops on a missing text fragment, an em-dash or an unexpanded macro
node src/check_page.mjs <page>/index.html           # from the repo root: every control, 390 dark, 920 and 1400 light; embedded data against inputs/derived.json; the in-page NTT and the calculator recomputed; quoted numbers present; autoplay and reduced motion
python3 src/label_ledger.py                         # after `python3 html_utils/ledger.py init <page>`; then `ledger.py check <page>`
```
To refetch the article (the download never enters the repo):
```sh
curl -sL -A 'Mozilla/5.0' <article url> -o <scratch>/post.html
python3 -I src/extract_article.py <scratch>/post.html 2026-12-14     # from src/: writes inputs/article.txt (gitignored) and inputs/anchors.txt
```

## Files this page adds
| File | What |
|---|---|
| `recompute.py` | every derived number, into `inputs/derived.json`, exact integer and Decimal arithmetic: the article's NTT example (1234 x 5678 mod 337), the d = 5 recovery coefficients, the gadget's slice-call counts for h = 8 to 60 from David Harvey's two formulas (his note of 20 October 2026, sections 7.5 and 7.6), kappa by his amplification formula, the sizes at which each kappa gives a factor of 2, the elliptic-curve exponents. |
| `parts/23_js_wm_figs.js` | the hero tower, the NTT step animation (computed live and compared with recompute.py: `window.WM_NTT_OK`), the d = 5 recovery step animation, the saved-over-wasted chart. |
| `parts/24_js_wm_calc.js` | the live ingredient: leading-term costs at a chosen size, constants set to 1, for integer multiplication (seven methods) and the elliptic-curve discrete log (Pollard rho against the rumoured 2^(b/3)). |

## What differs from the reference
- `extract_article.py`: START `<title> What AI math` (the site repeats the title inside the body), END the first `</div>` after it (searched from START); the inner `<title>` is dropped. MathJax TeX stays in the extract as `\(...\)`; no fragment uses TeX. Four headings carry ids, so four margin labels use `ah:`.
- `mk_article.py`: `DATA_EXTRA` ships only the fields of `inputs/derived.json` the figures draw.
- `check_page.mjs`: the generic loop kept and extended (it clicks every animation control, step item and mode switch and moves the slider); the data checks are this page's.

## Departures from page-kinds/article.md
- **The live ingredient is a calculator, not a replay.** The essay's evidence is a construction and an analogy; what reading cannot show as fast is how little a polylog exponent buys at any real size, and how much an exponential one buys. The calculator sets every constant to 1 so it shows the exponents alone; the text says what that hides.
- **A derived figure the article does not have**: saved over wasted slice calls from Harvey's independent formulas (crossings at h = 10 and h = 22), which puts numbers on the article's "two steps saved per pair, 2d(d + 1) wasted" and on how galactic the gadget is before any tape cost.
- **The primary sources are read beside the post**: the OpenAI preprint, the repository's Lean scope and comparator statement, Harvey's note, Sutherland's slides and the Cui, Liu and Woodruff repository, because the verdict turns on them (the article mixes the September and November results and never names the 2019 record).
- **No version diff**: the Wayback Machine has a copy from 7 December 05:57 UTC but the sandbox's egress policy blocked web.archive.org. Said in Provenance.
- **No author figures**: the site carries no reuse licence; the NTT and recovery figures are redrawn from the article's own numbers.

## Length
Reading 21 minutes plus 1 in closed blocks (measured with `html_utils/audit_pages.mjs`, 2026-12-14, after condensing the captions and response intro from 22), against the article's own 17. The extra is evidence the essay does not carry: Harvey's counts and what they imply (h = 22, kappa about 2^-31 for the gadget alone), the Lean status of both proofs, the four omissions, and the calculator's readings. The explainer part is shorter than the article's. Ledger: 171 units, core 134, depth 34, volatile 1, fat 2; `ledger.py check` problems 0.

## Sources read (14 December 2026)
The post; the OpenAI preprint of 23 September (abstract, sections 1 to 1.8); openai/math README, history.md, CONTENTS.md entries for families 109 and 379, lean/docs/109.md, lean/formalization.yaml entries, ComparatorChallenges/NearSquareRootMultiplication.lean; David Harvey's note (20 October); Andrew Sutherland's seminar slides (evidence as of 3 November); lockqueue/intmul and CrocSwap/integer-mult-bounds READMEs; the Hacker News thread (item 50792109, Algolia API, all 104 comments) and the Lobsters thread (hrz9tm); CACM January 2020 on the 2019 algorithm's threshold (via search). The author's X post was not readable (HTTP 402); its text is from a search result and its time from the post id.
