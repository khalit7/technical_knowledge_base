# Proposed removals from the root (lesson 0), for Khalid's approval

Written 2027-01-01. Nothing here has been removed. Every old tab and visual is still on the rebuilt root: the
Dedup lab, Quality lab, Mixing lab and Tool map tabs sit in the tab row after the Pipeline lab, unchanged; the
old Reading's figures and tables are in Advanced, A4 (the page stepper, Fig. A3, is in Advanced, A3).

A piece is proposed only where a published lesson holds the same piece, with the same id, in its built page
(checked by id in each lesson's `index.html` on 2027-01-01). Lesson 20 (`choosing_a_data_recipe`) was published on 2027-01-01.

| Piece on the root | Ids | Held alive by (lesson, anchor) |
|---|---|---|
| Dedup lab tab | `t-dedup`: sections `dd-s0` to `dd-s10`, animations `dd-show-card`, `dd-sa-card`, `dd-bf-card` | Lesson 5, Exact deduplication (`deduplication`): `#dd-s0` to `#dd-s10`, `#dd-show-card`, `#dd-sa-card`, `#dd-bf-card`; lesson 6 (`near_duplicates_minhash_lsh`) also holds `#dd-s2`, `#dd-s3`, `#dd-s6`, `#dd-s9` |
| Quality lab tab | `t-qual`: `q-s1` to `q-s11`, `q-shard-card` | Lesson 7 (`quality_classifiers_and_data_selection`): `#q-s1` to `#q-s6`, `#q-s9` to `#q-s11`, `#q-shard-card`; lesson 8 (`llm_graded_quality_and_selection`): `#q-s7`, `#q-s8` |
| Mixing lab tab, except its last section | `t-mix`: `mx-s0` to `mx-s6`, `mx-calc-card`, `mx-st-card` | Lesson 11 (`data_mixing`): `#mx-s0`, `#mx-s1`, `#mx-s5`, `#mx-calc-card`; lesson 12 (`proxy_mixtures_and_annealing`): `#mx-s2`, `#mx-s3`, `#mx-s4`, `#mx-st-card`; lesson 13 (`continued_pretraining`): `#mx-s6` |
| Mixing lab, "Check yourself" | `mx-s7` (predictions `mx-pr2`, `mx-pr3`, five mistakes, four interview questions) | **No lesson holds it.** If the Mixing lab goes, move it to Advanced as a static section (drafted once as an Advanced section on 2027-01-01, values filled: 1.62 GPT-2 tokens per Comma token, Wikipedia repeated 230 times, 10.4B of 35.0B math tokens) |
| Tool map tab | `t-map`: `tm-s-atlas`, `tm-s-pick`, `tm-s-line`, `tm-s-lic`, `tm-s-toy`, `tm-s-store`, `tm-s-iq` | Lesson 20: all seven ; `#tm-s-lic` also in lesson 10 (`personal_data_licences_and_opt_outs`) |
| Old Reading: "What each stage is worth" table | `rd-worth` (Advanced, A4) | Lesson 2 (`judging_a_dataset`): `#rd-worth`; lesson 20: `#rd-worth` |
| Old Reading Fig. 2, corpora over time | `rd-lin-card` (Advanced, A4) | Lesson 20: `#rd-lin-card`  |
| Old Reading Fig. 4, SmolLM2 bars | `rd-smol-card` with `rd-smol-bars` (Advanced, A4) | Lesson 8: `#rd-smol-bars` (the bars; the card id itself is not there) |
| Old Reading Fig. 5, pipeline-sizing calculator | `rd-calc-card` (Advanced, A4) | Lesson 20: `#rd-calc-card`  |
| Old Reading tables: quality recipes, post-training shapes, tools | A4 under `#rd-s5`, `#rd-s9`, `#rd-s10` | Lessons 7 and 8 (recipes), 16 and 17 (shapes), lesson 20 (tools); as prose, not the same table: proposed to stay in A6 unless you want them gone |

Not proposed: the Pipeline lab (`t-pipe`; its funnel, extractor and source sections are held by no lesson), the
Post-training data lab (`t-post`; `pt-s1`, `pt-s6`, `pt-s7`, `pt-s8` are held by no lesson), Fig. 1 (`stg-pipe`)
and the page stepper (`rd-page-card`, Advanced A3): they belong to lesson 0.

If approved, the removal is: delete the tab's parts (`32_*`, `33_*`, `34_*` after moving `mx-s7`, `36_*`), their
buttons in `10_header.html` and their entries in `39_tab_more.html`; delete the A4 pieces; rerun `ledger.py check`
(units in removed tabs then need `owned:` labels pointing at the lessons above) and `check_stale.py` (0 ANCHOR:
no page outside the root links a root anchor as of 2027-01-01).
