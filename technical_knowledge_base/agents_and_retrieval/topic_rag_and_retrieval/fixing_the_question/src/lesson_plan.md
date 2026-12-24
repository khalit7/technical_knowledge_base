# Lesson plan: Query rewriting (lesson 12)

**Question**: library and search are good; can a model repair the question before the search, and what can it break?
**Slogan**: Repair what is broken; leave the rest as it was typed.
**Prerequisites**: lessons 1, 3, 7, restated in a clause (BM25, MiniLM, merged list, points for places). Filter (6) and reranker (8) in a clause.
**Running case**: "CR is associated with higher methylation age." (claim 212): the abstract writes "caloric restriction", never "CR". It runs through 1, 3, 5.

| Section | One idea | Case |
|---|---|---|
| start | the question can be the problem: one that a reranker repairs, one that it cannot | CR claim, places 11, 6, 6, 5, 6; "When did he die?", place 41 |
| 1 Query rewriting | a wrong guess ("chronic restriction") still finds it; other rewritings change the meaning | hypoglycemia, cSMAC, fenugreek |
| 2 Conversational rewriting | the follow-up means nothing alone; pasting fails when the subject changes | Noël Coward; 829 conversations |
| 3 Multi-query | spread the bet; a gain that did not repeat | CR claim, eight lists |
| 4 Decomposition | points reward agreement, the parts want different texts: take turns | Phlebodium and Pieris; 950 questions |
| 5 HyDE | a made-up abstract with a false statement finds the true one; keep the claim in | CR claim; cSMAC drags away |
| 6 Leakage | does the passage already hold the study's finding? | rule of 2504.14175, stricter rule, controls |
| 7 Self-query | a wrong filter removes silently | "last year" |
| no core idea | routing, time, which one when | |

Tempting wrong ideas: rewrite everything (1); paste the conversation (2); merge the parts by points (4); show the made-up answer as evidence (5).
Not here: searching again after reading (lesson 14); training a rewriter (Further reading).
