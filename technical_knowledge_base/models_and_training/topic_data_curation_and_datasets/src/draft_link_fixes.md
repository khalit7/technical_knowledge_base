# Link and text fixes on other pages, for the lead (lesson 0 rebuild, 2027-01-01)

No page outside the root links a root anchor (`check_stale.py --about`: 0 ANCHOR, 0 PAGE). No tab was removed, so
links to `#t-pipe`, `#t-dedup`, `#t-qual`, `#t-mix`, `#t-post`, `#t-map` still work. Not edited here.

Times: these pages quote the root's old "35 min" (the header now says 29 min, plus 8 in closed asides);
`python3 html_utils/check_times.py --fix` rewrites them:
- models_and_training/topic_data_curation_and_datasets/deduplication/src/parts/39_tab_more.html ("35 min, plus 6")
- models_and_training/topic_llm_training_and_post_training/src/parts/39_tab_more.html
- models_and_training/topic_llm_training_and_post_training/pretraining/src/parts/39_tab_more.html
- models_and_training/topic_llm_training_and_post_training/reward_hacking/src/parts/39_tab_more.html
- models_and_training/topic_llm_training_and_post_training/the_whole_pipeline/src/parts/39_tab_more.html
- engineering_foundations/topic_databases/analytics_columnar_and_lakehouse/src/parts/39_tab_more.html (topic_databases belongs to another session)

Descriptions: pages whose Further reading describes the root as "the map" with per-stage sections (for example
`extraction_and_filtering`'s Further reading, which names the parent's Pipeline, Dedup and Quality labs) stay
correct while the tabs stay; if `removal_proposal.md` is approved, those mentions must point at the lessons instead.
