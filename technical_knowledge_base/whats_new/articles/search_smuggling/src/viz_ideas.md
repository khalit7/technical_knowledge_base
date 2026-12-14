# Visual ideas: Search Smuggling (ids P-search_smuggling.k)

The question the page keeps returning to: does a price in the query explain the low answers, or only describe what agents type?

## Built
| id | Visual | Kind | Why |
|---|---|---|---|
| P-search_smuggling.1 | Hero: one illustrative fee market searched neutrally and with "$250" OR "$300" (two dot plots, same axis) | static before/after | The mechanism the post claims, in one picture; numbers illustrative and labelled, redrawn after the post's own "Why smuggling breaks percentile research" |
| P-search_smuggling.2 | Fig. 1: run e258's eight searches with the marked prices, and its answer | real log | The real object (what the agent typed); shows both the early guess and the later upward probes, and the answer below every price |
| P-search_smuggling.3 | Fig. 2: runs smuggled out of 25, model by thinking level | static heatmap | Recounts the post's scorecard from the released runs; shows model spread dwarfs level spread |
| P-search_smuggling.4 | Fig. 3: per-model share of runs against share of searches, one switch | toggle-compare of end states | The order changes with the unit (Astra 69% of runs but 6.6% of searches against Luna 57% and 48.4%): the switch teaches what "biggest models were worse" depends on |
| P-search_smuggling.5 | Fig. 4: answers of smuggled and clean runs, mirrored histograms, with $299, $447 and $372.5 marked | static chart | The page's central test: both groups are low; within model and level they do not differ |
| P-search_smuggling.6 | Fig. 5: position of each run's first smuggled search | static histogram | Turns "guess first" into "probe after the first results" with the released data |

## Rejected
| Idea | Reason |
|---|---|
| A results browser (pick model, level and run, read its searches) | The post has one with all 13,248 searches; rebuilding it adds nothing, and shipping the 7.6 MB JSON (no licence) is not ours to do. Linked instead. |
| Independence curve 1-(1-p)^n with a slider for p, the four levels as points | The level points fit by construction of p; binned by search count the runs do not follow one curve because models differ 60-fold per search, which Fig. 3 shows more directly. The level prediction (36/45/63/74% against 32/42/65/79%) is one sentence. |
| Animated stepper of run e258 | Eight searches read faster as a list; the motion carries no information. |
| Redraw of the post's "by model and thinking" line chart | Same data as Fig. 2 at lower density; HN readers noted its labels collide. |
| Simulation of rahimiali's halving quantile estimator | A good method, but it teaches an estimator the post is not about; one sentence in the responses. |
| A chart of the fix test (42/131 against 0/190) | Two numbers with no per-run data; a sentence says it completely. |
