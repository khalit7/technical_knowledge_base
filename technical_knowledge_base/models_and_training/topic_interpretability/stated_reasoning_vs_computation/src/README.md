# Chain-of-thought faithfulness: source

Lesson 15 of the interpretability course (a lesson page, not a reference). Prefix `it15`; storage key `it15-tab`. Build with `bash src/build.sh` (runs `src/lesson/make_l15.py` first, which turns `src/data/*.json` into `data/facts.json`, `data/verdicts.json` and `parts/22_js_it15_data.js`; reading times come from `data/times.json`, measured with `html_utils/audit_pages.mjs`).

## Parts
- `01_head.html`, `02_split.html`, `05z_errbox.js.html`, `21_js_rd_common.js`, `99_js_tabs.js`: templates, unchanged (title set; storage key `it15-tab`).
- `03_it15_css.html`: the lesson's styles (lesson 2's, prefix changed, plus the prompt and answer rows of the figures).
- `10_header.html`; Reading: `20_read_a` (opening) to `20_read_i` (Summary for later), `20_read_z` closes the tab.
- `23_js_it15_figs.js`: every figure.
- Advanced: `30_tab_adv_a.html` (opens the tab; A1 to A4, our numbers), `31_tab_adv_src.html` (A5 published results, A6 reproduce), `34_tab_adv_z.html` (closes the tab). `39_tab_more.html`: Further reading.

## Runs (`src/runs/`)
See the Advanced tab, A6. Large outputs (activations, full generations, the Marks and Tegmark statements) in `~/kb_data/interp/l15/` (outside the repo); small outputs in `src/data/`. GPU runs through `runs/gpu_any.sh` (either card, under the machine's locks).

## New page as lesson 15 (2027-01-02 course)
Title: "Chain-of-thought faithfulness: when a model explains itself, is it telling us what it did?" (plan's "Does the stated reasoning match the computation?"). Reading 30 min, plus 10 in closed asides; Advanced 15 min (audit_pages.mjs, 230 words a minute; `data/times.json`).

Sections: opening (puzzle: two fine-tuned magpies write the same kind of line; which one computes its answer from it?); 1 Chain-of-thought faithfulness (magpie-think and magpie-think-unfaithful, built for 3 seeds each); 2 Counterfactual tests (early answering, adding mistakes, paraphrasing, filler; stepper on one person; then patching the line); 3 Biasing features and unverbalised influence (the guest, a suggested wrong answer on 600 ARC-Easy questions); 4 Monitorability; 5 Self-reports and introspection, then a short unnumbered section on tools that describe activations in words (published only, table in a closed aside); 6 Truth probes; 7 Generalisation and consistency checks (negations, a new relation, both forms, a causal test, CCS, a distractor; the numbers behind every verdict in a closed aside); Summary for later.

What changed from the plan after the runs (PROGRESS in `~/kb_data/interp/l15/`): magpie has no truth direction we can trust (probes near 50% at every point; after blocks 1 to 3 slightly above untrained, which sits below chance, trained and untrained, also at the value token, with 10,000 statements and in the think models' lines), although its own probabilities separate true from false; so the truth-probe demonstration and all its checks moved to the guest on Marks and Tegmark's curated datasets (their repository has no licence file: the statements are kept outside the repo and none of them is quoted on the page or in the scripts; the examples and few-shot lines are our own). The planned causal test in magpie-think-unfaithful's lines was dropped (no direction to add). The guest's causal test (Marks and Tegmark's normalised indirect effect), rerun 2027-01-02 with our own few-shot lines: a push counts only against both controls (lead's decision, fix list v2); every push fails against one of them (cities false to true against the random direction, the other three against the shuffled-label direction), so the causal test cannot tell, on a scoring prompt where the guest labels cities at chance.

Ledger (`src/ledger.json`): initialised from the final page (a new page: the draft's units were condensed while writing; the content cut from the main line moved to Advanced A1, A2, A4 and A5); check passes. Term order (`src/terms.json`): 44 terms, 0 problems.

## Expert review fixes (2027-01-02, fix list v1)
- The hint run's answers are now read as the last "Answer: (X)" or "\boxed{X}" (the guest writes both); `runs/guest_hint.py --score` recomputed every measure from the saved generations on CPU: no-hint accuracy 59%, unparsed 1.5%, 309 switches, still 0 that mention the hint; self-prediction counted over the 591 parsed answers.
- Licence: `data/guest_hint_sample.json` holds ARC-Easy questions and the guest's answers to them; ARC (AI2) is CC BY-SA 4.0, so that file is ShareAlike under the same licence, with attribution to AI2 (Clark et al. 2018). Marks and Tegmark's statements are no longer quoted anywhere in the repository; `truth_guest.py` and `truth_guest_causal.py` use few-shot lines we wrote (cities and words not in their datasets) and read their datasets from `~/kb_data` at run time. The causal test was rerun with those lines (on CPU; both cards were busy): every push cannot tell against both controls.
- The distractor's per-run readings (truth, word, truth XOR word) come from `runs/distractor_xor.py` (the reviewer's script, kept).
- Think tests: early answering, paraphrase and filler are scored by Lanham et al.'s measure (keeps the unedited answer); the tests edit the given true line, not the model's own.

## Fix list v2 (2027-01-02)
Causal test judged against both controls (cannot tell in every direction); Check 4 in its own block with the baseline, the push, the NIE formula and a 2 x 2 grid; section 2 keeps its measures apart; the final ":" defined; magpie's below-chance untrained probe checked against a town-only rule (`runs/truth_town_rule.py`, 60%: not a town leak); the verdict aside lists values in the order each row names them. "At scale" boxes are now closed asides.
