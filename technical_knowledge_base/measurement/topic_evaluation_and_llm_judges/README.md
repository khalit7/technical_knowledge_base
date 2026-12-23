# Topic: evaluation-and-llm-judges

Notion: https://app.notion.com/p/3c65c17b0d0d8181b351e1b8fc6a1546
Site: https://khalit7.github.io/technical_knowledge_base/measurement/topic_evaluation_and_llm_judges/

HTML-only page (`index.html`), built from `src/` by `src/build.sh`. Since 2026-12-22 the root of the Evaluation and LLM judges course and its **lesson 0, "What an eval is: does the score measure what we want?"** (Reading: 24 min, plus 9 in closed asides): on robin's checkpoints from the LLM training course, the four parts of an eval, three graders on the same answers (the word rule, Claude as a judge through `claude -p`, the reader), validity (the rule passes robin as often as the dataset's own stories; the judge does not), reliability (four draws of the same eval), and Goodhart's law (training on the rule without the brake: the rule's rate rises to 0.994 while the words crowd the stories), then the course list. Tabs: Reading, Further reading. The Advanced tab (the former Reading tab, a map of the field) and the Judge atlas moved to Designing an eval (`designing_an_eval/`, read last) on 2026-12-23. `src/README.md` records the rebuild and the runs.
