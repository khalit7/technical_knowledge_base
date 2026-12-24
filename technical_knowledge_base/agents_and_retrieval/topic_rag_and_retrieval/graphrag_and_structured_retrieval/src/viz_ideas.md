# GraphRAG and structured retrieval: visual ideas, built and rejected

Question the page keeps returning to: which questions need structure that a top-k of chunks cannot give, and what does building that structure (a graph, or a query against a table) cost against what it buys, measured on the running example?

## Lesson 17 (2026-12-24)
| Visual | Section | Why |
|---|---|---|
| Two questions, two real lists | start | shows at once that the search returns what resembles the words |
| Three abstracts become a graph (5 steps) | 2 | the opposite directions on twins appear only when both lines end at one point |
| Four triples beside their texts | 3 | a fault is seen only next to the source |
| Cosine of six pairs of names | 4 | no limit separates right from wrong pairs |
| One real group, drawn | 5 | what a group is, and how a stray study gets in |
| One question through 196 reports (5 steps, real run) | 6 | the last step goes back to the abstract and finds no disagreement |
| 40 questions, two orders, two judges | 7 | wren's verdict turns with the order |
| The walk around the farm (4 steps, real weights) | 8 | weight reaches the town without a second search |

| Bars: walk, search and loop, both texts came and right (the table's rows) | 9 | the lead is in the texts, not in the answers |
| One abstract taken out, and only another random order, 20 times each | 10 | the groups change as much without any edit |

Rejected: the whole graph as a drawing (69,001 things: a tangle), a 3D stage for the groups (depth would carry nothing), Leiden step by step (the older page's Louvain and Leiden toy in Advanced shows it).

Below: the page before the course.

## Built

| Idea | Where | What it shows | Why it earns its place | Data |
|---|---|---|---|---|
| Graph build animation, NLP against LLM extraction on the same paragraphs | Graph build lab | One question's 10 real paragraphs through extract, merge, prune, link, cluster, connect, with counters (names, distinct, shared, surviving, edges, communities, gold pair linked); toggle to the LLM extraction of the same paragraphs once it exists | The brief's "chunks to entities to edges to communities on real extractions"; the before/after is NLP vs LLM extraction on one input; shows where the graph does or does not connect the gold pair | s_nlp_extract, s_communities, s_examples (graphrag's own functions) |
| Community hierarchy explorer | Graph build lab | Level 0, 1, 2 communities of the pruned subset graph with top members and paragraph counts; click to descend | What GraphRAG summarises; exposes hubs that pruning leaves (month names) | build.json |
| Global map-reduce stepper | Graph build lab | Each community report's map step (best score, kept point), then the reduced answer beside a top-10 answer with calls and tokens | The global-search mechanism step by step on real outputs | pending: s_global.py |
| Before/after lab | own tab | Any of 200 questions, two retrievers side by side revealed rank by rank, gold marked, the linking sentence shown; filters for gains and losses | The brief's "plain retrieval vs graph traversal on the same question"; paired, so a reader can check wins are real | ppr_perq, s_examples |
| Both-gold-in-top-k curves, 7 systems, by question type | Reading 8 | Graph retrieval against BM25, dense, hybrid | The central multi-hop measurement in one picture | ppr.json |
| Entity resolution table and hand-label viewer | Reading 4 | Title recall, link recall, merges, ambiguity, precision of extra merges (30 hand labels per rule) | The precision/recall trade-off nobody shows with numbers | entities.json, merge_labels.json |
| Text-to-SQL lab, four prompt conditions animated | own tab | Same question with no schema, all 20 databases, 5 retrieved tables (gold green), own database; schema tokens to scale; the model's SQL and execution result once run; concert_singer as a Kùzu graph with Cypher | The brief's "with and without schema retrieval on the same questions" | sql_set, schema_ret, kuzu; pending sql_runs, cypher_runs |
| Schema-retrieval curve | Reading 10 | All gold tables in top k, BM25 vs bge-small, tokens per k | Shows lexical retrieval winning on schema, the reverse of passages | schema_ret.json |
| Cost calculator | own tab | Indexing calls and tokens from measured prompt overheads (graphrag 1,717, LightRAG derived), labelled assumptions, list prices, local hours; one global query against vector RAG | Turns "GraphRAG is expensive" into a formula with visible inputs; published anchors beside it (not reproduced, said) | prompt_tokens, lightrag_stub |
| Predict-then-reveal x2 | Reading 1 and 8 | Aggregates over more than 10 rows; agent recall vs dense recall | Belief elicitation on the two least intuitive results | sql_set, root strategies.json |
| Static knowledge-graph drawing | Reading 2 | The Kiss and Tell bridge chain | Defines entity, relation and bridge entity on the topic's own example | hand-drawn from two gold paragraphs |

## Rejected

| Idea | Why not |
|---|---|
| A force-directed drawing of the whole subset graph | 500 nodes and 2,539 edges is a hairball (the root's Agentic lab rejected the same); the per-question subgraph and the community cards carry the content |
| Running Microsoft's graphrag CLI end to end with the local model | Its standard extraction prompt (1,717 tokens) and JSON community reports at default lengths (2,000 words) are written for large hosted models; the page runs graphrag's own prompts and parsers through the root's generator module instead, on a 394-paragraph subset (pending), which isolates the same costs |
| LazyGraphRAG run | Not open source (graphrag 3.3.0 has only the NLP indexer); vendor claims are quoted and labelled |
| nano-graphrag run | Same shape as GraphRAG and LightRAG, unmaintained since 2024-10; its source is read instead |
| HippoRAG package run | Needs an OpenIE pass with a large LLM over the corpus; its PPR mechanism is reimplemented on the CPU (s_ppr.py) and its published tables quoted |
| Leiden vs Louvain animation | Louvain produced no disconnected community on either graph here, so an animation would show a failure that did not happen; the Leiden paper's numbers are quoted instead |
| LLM-judge win rates for the global answers | A 4 B judge on 5 questions would be noise; answers are shown side by side with their cost and breadth (paragraphs behind the points) |
| Spider exact-match metric | Execution accuracy is the standard now; exact match rejects correct rewrites |

## What the methodology lacked for this page
A rule for pages whose generator runs are queued behind other agents: here every generator-dependent number is a pending box with its command and estimated time, and build_data turns each into a result table when its data file appears, so the page is complete and honest at every stage.

## 2026-10-24 rebuild to the teaching contract
Built (all inline in Reading): the hero (four question kinds, the structure that answers each, when it is paid for); a chunk-size slider for prompt tokens per text token, to scale, landing on the measured 14.0 and the derived 2.4; resolution rules as links gained against hand-checked merges right; Louvain against Leiden on a toy graph (illustrative toggle); the GraphRAG paper's Figure 4 (real image, CC BY 4.0) beside the hierarchy; local search's 12,000-token context to scale; DRIFT's five stages; a personalised-PageRank stepper on a toy phrase graph (exact power iteration, labelled illustrative); HippoRAG 2's published indexing bill; DAIL-SQL's drop from Spider 1.0 to Spider 2.0-lite; measured SQL accuracy under four prompts; concert_singer as tables and as a property graph.
Moved from tabs into Reading: the Graph build lab's stepper (section 5), its hierarchy explorer (closed block) and global map-reduce stepper (section 6); the Before/after lab (section 8, now with previous and next buttons instead of a 200-option select); the Text-to-SQL lab (section 10, its Kùzu part in section 11).
Kept as a tab: the Cost calculator (a tool used across sections 3, 6 and 9).
Rejected: an animation of Leiden's refinement step by step (the toggle shows the end states, which is the point); a PPR animation on the real 9,760-paragraph graph (unreadable at phone width; the measured outcome is the chart in section 8).

## 2026-11-06 rollout: split layout and 3D stages (renderer v2)
Built as 3D stages (one scene file each, `29a` to `29d`): Fig. 1 the hero (four question kinds and their structures, schematic, the singer table's real row count); Fig. 2 graphrag's fast path on one question (the recorded extraction, pruning, PMI edges, spring layout and level-0 communities from `GR.build`; replaces the 2D build stepper); Fig. 3 global search as map-reduce over the 18 real community reports (`GR.global_4b`: map scores, kept points, totals, paragraphs behind the points; replaces the 20-frame report-by-report stepper, which broke the long-replay rule); Fig. 4 personalised PageRank on the same toy graph as before, columns for node probability and plinths for passage scores (replaces the 2D stepper).
Kept 2D, and why: the chunk-size slider (a number on an axis, one variable), entity resolution bars, the Louvain/Leiden toggle (a flat toy whose end states are the point), local search's budget bar, DRIFT's five-stage flow (a sequence of text boxes), the both-gold curves and schema-retrieval curves (lines on axes), the published bill and benchmark drop (bars), the SQL result bars, the concert_singer tables-against-graph diagram (labels carry it), and the Kiss and Tell chain (three boxes; depth adds nothing). The Before/after widget stays 2D and became a reader-driven widget (no autoplay, opens on its last step); the one-question-four-prompts card became an explained animation with a four-item step list.
Rejected: a 3D view of the whole subset graph (still a hairball); flows inside the Leiden toy (nothing moves in the real algorithm's output).
