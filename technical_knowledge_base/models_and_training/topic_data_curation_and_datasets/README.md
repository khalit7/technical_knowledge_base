# Topic: data-curation-and-datasets

Notion: https://app.notion.com/p/3c65c17b0d0d811fa5ecda8d365ab00f
Site: https://khalit7.github.io/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/

Interactive page: `index.html`, built from `src/` (`sh src/build.sh`; `src/README.md` has the history). Lesson 0 of the data curation course (rebuilt 2027-01-01): does cleaning web text buy a better model at the same compute, measured on the course's world (200 WARC files of CC-MAIN-2024-30, `src/world/`) with sparrow, a 60M-weight model trained on 160M tokens per recipe, every gap read against seed noise; then the pipeline on one picture (Fig. 1) and the twenty lessons in order.
Tabs: Reading, Advanced (A1 to A6), Pipeline lab (`src/pipe/`) and Post-training data lab (`src/post/`), both October 2026 on an Apple M1 Pro, and Further reading. The Dedup, Quality and Mixing labs and the Tool map were removed on 2027-01-01 (approved by Khalid): lessons 5 to 8, 11 to 13 and 20 hold them with the same anchors; the Mixing lab's "Check yourself" is Advanced, A6 (`#mx-s7`).
Twenty lessons, each in its own folder, in the order of `src/lesson0/make_l0.py` (COURSE); lesson 20, `choosing_a_data_recipe`, is read last.
