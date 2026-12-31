# Personal data, toxicity, licences and opt-outs: source

`bash build.sh` writes `../index.html` from `parts/`. It first runs `data/make_page_data.py` (stdlib), which reads the measured outputs in `data/out/` and writes `data/facts.json` (every `@@key@@` of the parts) and `parts/22_js_pl_data.js` (the figures' data); a number whose output is missing is written `[pending]` and listed. Kind: **lesson** (lesson 10 of the data curation course). Plan: `lesson_plan.md`; terms: `terms.json` (`python3 html_utils/term_order.py <page> --terms src/terms.json`); visuals: `viz_ideas.md`; ledger: `ledger.json` (written by `old/make_ledger.py`).

- **Reading**: `20_read_a` (start), `b` (1 PII scrubbing), `c` (2 Toxicity filtering), `d` (3 robots.txt opt-outs), `e` (4 Data compliance gap), `f` (5 Licence layers), `g` (6 Provenance), `h` (checklist, Summary for later), `z` (closes the tab). Ids and classes `pl-*`; CSS `03_pl_css.html`; figures `30_js_pl_figs.js`.
- **Advanced**: `35_tab_adv_a` (opens the tab; A0, how this lesson measured), `36_tab_adv_old` (A1 to A5, the older units, written by `old/make_old.py`), `37_tab_adv_z` (closes the tab). Older styles `04_old_css.html`, data `40_js_old_data.js`, scripts `41_js_old_dg.js` to `45_js_old_tm.js`: all written by `old/make_old.py`; do not edit them by hand.
- **Further reading**: `39_tab_more.html`.

## Data and runs (`data/`)
Work folder outside the repository: `~/kb_data/data/l10` (its `venv`: Python 3.12, blingfire 0.1.8, fasttext-wheel, numpy 1.26.4, pyarrow 17.0.0, protego 0.3.1, warcio, urllib3; the world's venv for scripts that import the world). The scripts here are copies of the ones run there; `collect.py` copies their outputs into `out/` (counts, masked examples and harmless sentences only; per-page tables and private match contexts stay in the work folder).

| Script | What it does | Output |
|---|---|---|
| `hosts.py` | doc, URL, host, tokens of every page of `first_wet`, in the token file's order (asserted) | `work/first_wet_docs.parquet` |
| `pii.py`, `pii_kinds.py`, `examples.py` | FineWeb's and Dolma's scrubbers on every page; a keyword sort of the matches; the masked example (its page id kept only in the work folder) | `out/pii_summary.json`, `pii_kinds.json`, `examples_masked.json` |
| `toxicity.py`, `tox_examples.py` | Dolma's two Jigsaw fastText models per sentence (blingfire), both thresholds, histogram; the quoted sentences re-scored | `out/tox_summary.json`, `tox_examples.json`, `models.txt` (sha256) |
| `index_pass.py`, `robots_fetch.py` (`fetch_loop.sh`), `robots_label.py`, `robots_label_protego.py`, `robots_extra.py`, `robots_sample.py` | robots.txt of every host from Common Crawl's columnar index (subset robotstxt) and range requests; labels per page for Fan et al.'s 14 names, the group chosen by RFC 9309 (`robots_label_protego.py`: the first count, with protego's substring choice, kept for the before and after table); the file shown; the interim sample estimate | `out/robots_summary.json`, `robots_example.json`, `robots_top_hosts.json`, `robots_index_manifest.json` |
| `recipe_comp.py`, `recipe_comp_record.py`, `gpu_queue.sh` | the compliant recipe `l10_comp` (the world's `tok/first_wet` minus opted-out documents, same order); the queue that trains it on card 1, one run per hold of lock gpu1 | `out/recipe_comp.json`, `out/gap.json` (with the world's first_wet and fineweb runs) |
| `takedown.py` | the Torstar notice's 353 domains joined with the pool's URL table, our recipe and FineWeb v1.4.0's rows | `out/takedown.json` |
| `rights.py` | rights notices in the WET text | `out/rights.json` |
| `four_cards.py` | the opening's four pages | `out/four.json` |

Models: `allenai/dolma-jigsaw-fasttext-bigrams-hatespeech` (revision 8660901e) and `-nsfw` (revision 9487f717), CC-BY-SA-3.0, about 1 GB each, in the work folder only.

## Units taken over from older pages (not edited there)
All copied by `old/make_old.py` from the repository at commit 8af9c10ea (read with `git show`), unchanged in content, ids kept (the older Decontamination page's `pl-` ids and classes renamed `dgpl-`, which this page's own prefix would otherwise share), each in a wrapper `div.old-XX` with that page's own styles scoped to it.

| Here | Source page, id | What |
|---|---|---|
| A1 | `decontamination_pii_and_governance`, `dg-s7` (with `dg-piisum-view`, the detector lab `dg-pii-lab`, `dg-pii-sum`) | personal data: eight corpora's practice, four detectors on 41 sentences, the sentence view |
| A1 | topic root, Pipeline lab `pip-s-pii` (stepper `pip-pii-view`, bars) | FineWeb's formatter on a constructed page |
| A2 | `extraction_and_filtering`, `ef-s11` (card `ef-tox`) | word list, classifiers, SafeSearch, misalignment-risk filtering, measured on run0 |
| A3 | `decontamination_pii_and_governance`, `dg-s8` (`dg-opt-view`, `dg-opt-svg`) | opt-out signals and their status, robots.txt now for run0's pages |
| A3 | `pretraining_corpora`, `pc-rb-card` (`pc-rb`) | sites blocking each AI crawler across crawls |
| A4 | `pretraining_corpora`, `pc-s7` and `pc-s7b` (`pc-lic`) | four licence layers per corpus; courts as of 2026-10-14 (its Getty row says "appeal pending": section 5 has the 2026-12-10 dismissal) |
| A4 | topic root, Tool map `tm-s-lic` (`tm-lictab`) | licence table of the corpora on the map |
| A4 | `synthetic_data`, `sy-s8` | generators' terms on training with their outputs |
| A5 | `decontamination_pii_and_governance`, `dg-s9` (`dg-prov` stepper, `sx-pv`) | what to record, documentation formats, provenance of one record |

The older pages keep their sections until the lead removes them; lesson 9's page carries `dg-s7` to `dg-s9` under a "Taken over by lesson 10" heading until this lesson is published.

## Built as lesson 10 (2026-12-28 to 2026-12-31)
- Length (html_utils/audit_pages.mjs, 2026-12-31, after round 6): Reading about 25 min (5,864 words) plus 13 in closed asides; Advanced about 41 min. To fit 25 min, the court table, the two code blocks, protego's counts by crawler and the list of new terms sit in closed asides of the Reading tab.
- Ledger (`old/make_ledger.py`, `python3 html_utils/ledger.py check`): 215 units (1 core, 214 depth), 0 problems. Term order (`terms.json`, 29 terms): 0 problems.
- Runs (card 1, 2026-12-31, 160M tokens each, about 645 s): `l10_comp_s0`, `l10_comp_s1` on `l10_comp` (203,193 pages, 286,321,233 tokens, 0.559 of a pass), against the world's `first_wet_s0`, `first_wet_s1`. Verdict "cannot tell" on all five measures (largest 2.0 spreads, PIQA); spreads per the course's noise floor.
- Round 2 (2026-12-31): user-agent lines split on any line ending (24 files use a bare carriage return), 5,206 pages opted out; the corrected compliant list (`data/recipe_comp_record.py`: 203,192 pages, 286,321,106 tokens) is one page and 127 tokens smaller than the recipe the runs read (203,193, kept: the runs stand). Section 5 gained a main-line paragraph on fair use and three decisions; each court row carries its read date. Reading audited at 25.4 min (5,840 words) plus 10 in closed asides.
- Round 3 (2026-12-31): section 3 lists the 13 crawler names in the main line (three are CCBot spellings) and says plainly that 5,076 opted-out pages refused only other names while 130 refuse CCBot itself (17 server-error pages; `data/robots_ccbot.py`); the Dolma table says what its columns count and why its spans exceed FineWeb's (`data/pii_split.py`); section 6 defines the token file, index file and kept-id list in three sentences; section 5 orders the licence layers and names the AI Act article. Detail moved to closed asides to keep the main line at 25.5 min.
- Round 4 (2026-12-31): section 3's main line rebuilt as headline plus method: the 14 names in a small table (10 company crawlers, 3 CCBot spellings, `*`), RFC 9309's group choice shown on a tiny file with a `bot` group, a two-sentence result, and protego's wrong group choice in one sentence; server errors, redirects, the 3.7% upper bound and the 130 CCBot-refused pages moved into the "How each file was read" aside. Also: the Dolma span sum written out, section 6's three files and the id wording, Fan's annealing phase and its missing spreads (arXiv 2504.06219v2, read 2026-12-31), and three legal terms in the decisions aside.
- Round 5 (2026-12-31): section 4 says only what the evidence shows (no gap beyond noise on general measures in Fan's 1.5B models or ours; their one domain difference is from separate 1.7T-token models without spreads; "grows as more sites opt out" labelled as their argument), annealing as a linear cooldown to 3e-5, the C4 pooled spread named. Section 1's scrubber comparison is a table by shape (Dolma's IPs split public/private by `data/pii_dolma_ip.py`). Section 3's aside gives the bound with no-capture hosts counted (4.3%) and explains the 145 pages refused under `*` (`data/robots_ccbot.py`); empty Disallow and the server-error rule stated. Section 5: Getty in plain words; the GPAI Code of Practice's robots.txt commitment (Measure 1.3).
- Round 6 (2026-12-31): section 4 gives Fan's no-news result (43.0 against 42.8) instead of a claimed growth, the pooled-spread formula, each measure's direction (generated from the runs), and in an aside SciQ's seed disagreement and the smallest C4 gap two seeds can detect; section 3 resolves the 130 CCBot-refused pages in the main line and moves protego's paragraph into its aside.
- Expert read 1 (2026-12-31): opt-outs relabelled with RFC 9309 group matching (5,522 to 5,205 pages), server errors disallow everything, Torstar's 361 domains, the example's page id removed everywhere; see `data/robots_label.py` and `robots_label_protego.py`.
- robots.txt files: 122,054 range requests to Common Crawl (2026-12-28 to 30), at under 6 a second after its CDN answered 403 at about 16 a second.
- Checks: checkpage, verify_layout, cut_tables (1280, 1400), screenshots read; privacy grep clean (only reserved example addresses in the older units).
