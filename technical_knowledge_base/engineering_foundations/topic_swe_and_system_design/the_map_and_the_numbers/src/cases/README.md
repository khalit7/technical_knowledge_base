# Case files tab (t-cases)

33 published architectures and outages, each mapped to the walls of the Reading map (section 1).

- `inputs/extracts_*.json`: per case, the source, URL, published and event dates, access date, and short verbatim quotes. `inputs/verify_log.txt`: the full word-for-word check of 2026-10-04. On 2026-12-22 the sources were downloaded again: all quotes of 27 of the 33 cases were found; the other six (CrowdStrike, Knight, Stripe, Instagram, Netflix, Twitter) refused the download or quote a second page, and were not re-read. Character.AI is read from an archived copy (its address now leads to the front page).
- `annot_a.py`, `annot_b.py`, `annot_c.py`: the cards in plain words (system, what happened, what changed, lesson, numbers, terms).
- `build_cases.py`: joins the two into `cases.json` and `../parts/33_js_cases_0data.js` (do not edit that file by hand). Fails if a quoted number is not in a quote of its case.
- `verify_extracts.py <folder>`: checks every quote against the downloaded source texts (kept in scratch, not committed; re-download from the URLs to re-run).
- `recompute.py`: derived numbers and the flagship animation's model; writes `recompute_out.json`.
- `check_cases.mjs`: puppeteer run over every control at 390 px dark and 920 px light, and JS model against `recompute_out.json`.

To add a case: add its extract, verify it, add its card to an `annot_*.py`, run `python3 build_cases.py`, then `sh ../build.sh`.
Parts owned by this tab: `parts/33_tab_cases.html`, `parts/33_js_cases_0data.js`, `parts/33_js_cases_anim.js`, `parts/33_js_cases_main.js`.
