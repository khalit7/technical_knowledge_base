# Advanced (the Reading tab before the course) and Further reading (`t-adv`, `t-more`) of Topic: rag-and-retrieval

Since 2026-12-24 the Advanced tab stands on the last page of the course, `choosing_a_retrieval_design` (parts `30_tab_adv_*` there); here only Further reading remains. What follows is its history. From 2026-12-23 the parts named `20_read*` below are `30_tab_adv_0` (opens the tab), `_a` to `_e` and `_z`; the Reading tab is lesson 0 (`../README.md`).

Rebuilt on 2026-10-24 as a map (see `../README.md` for the method and the length judgement).

Parts: `../parts/20_read.html` (opens the tab, scoped CSS, section nav), `20_read_a.html` (the idea in one screen: core sentence, hero, you need, new terms, the running example), `20_read_b.html` (1 why retrieve, 2 four ways to score a passage), `20_read_c.html` (3 the stages, 4 where an answer gets lost and the two recalls), `20_read_d.html` (5 who decides what to read, 6 after launch, 7 tools), `20_read_e.html` (8 child cards with each child's header time), `20_read_z.html` (closes the tab); JS `21_js_rd_common.js` (the explainer-page skill template), `25_js_s3.js` (the 3D renderer v2, a template), `26_js_sc_hero.js` (Fig. 1, the hero stage; its step list `sx-hero` links each stage's owner) and `27_js_sc_who.js` (Fig. 2, who decides what to read; step list `sx-who`); the 2026-11-06 changes are in `../README.md`. The static SVG hero (`22_js_rd_hero.js`) was removed that day; `39_tab_more.html` (Further reading). Every number on the tab is static HTML, so `html_utils/ledger.py check` sees it.

Every measured number comes from the topic's shared runs (`../pipe/out`, `../vec/out`, `../agent/out`) or a child page, and was already on the page before the rebuild (the ledger, `../ledger.json`, records where each now lives).

## Check
```sh
node <page>/src/read/check_tab.mjs <page>/index.html <screenshot folder>   # from the repository root
sh html_utils/checkpage.sh <page>
python3 html_utils/ledger.py check <page>
```

## Notes
- The 2026-10-14 Reading tab (taught from zero, about 46 minutes), its data script `make_data.py` and its checks were in `../retired/`, deleted on 2026-11-18; they are in git history (before commit 2437dfc6e).
- `viz_ideas.md`: visuals built and rejected for the old tab.
