# Final expert check: closing page and root change

## THE PAGE
Four sentences changed; all are true and agree with their rows. The v2 error is fixed. No new error.

## ERRORS IN THE ROOT CHANGE
1. system_design_case_studies `30_tab_adv_b.html`: "(Alex Xu's ranges, quoted on the course's last page: scope 3 to 10 minutes...". False: the ranges stood in the root's Advanced tab, which goes. The new page lacks them; this lesson's own Reading tab has them (`20_read_d.html`). Correct to: "(Alex Xu's ranges, also in the Reading tab: scope 3 to 10 minutes...". Ledger unit 33 then needs the key "also in the reading tab: scope 3 to".
2. Same file: "planned at half a benchmark (the Scale simulator's derating)". False: the simulator has no derating. The 0.5 is the Numbers to know estimate calculator's, and it is for GPUs (`32_js_num.js`, `num_data.json`). Correct to: "planned at half a benchmark (our margin; the calculator in Numbers to know halves a GPU's figure the same way)".
3. nosql_in_practice `39_tab_more.html`: after the repointed link the card still says "About 39 minutes per case." That was the root's reading time. Correct to: "About 20 minutes for all the cases."
4. capacity_planning_and_performance `20_read_h.html`: "(root case file, "The first Monday of the year..."" is missed by the script. Correct to: "(the course's {{case file|n:@ID@}}, "The first Monday of the year...".

## SMALL, NOT BLOCKING
- database_behind_a_service `30_tab_adv_a.html`: "the rate was the old root's estimate". Better: "the rate is the estimate in the course's Numbers to know".
- Two ledger keys do not carry their unit: root 489 ("each page uses only what the pages before it taught", key "in reading order, are listed at the end of the") and distributed_systems_fundamentals 499 ("Its Step 2 introduces replicas, sharding and CAP", key "github 2018, discord 2023 and others"). Mark both as retired navigation, with a note.

## CONFIRMED
- My four v2 errors are fixed, and the doubtful points are handled.
- Three corrected claims: the simulator's tab and code contain no "cold cache" and no retry storm switch; 21 queries come to 42.25 ms, so "42 ms" is right.
- The 118 new or changed edits were read in context. The case files, 56 GPUs, 2,315 streams, 4,418 tokens a second, 69 ms, the 70% and 60% limits and the `#mp-old` anchor are on the new page.
- Applied to a scratch copy: 169 of 171 edits match (2 already done), 0 problems. The root rebuilds with no leftover tab or placeholder. Apart from the points above, no sentence I found still sends the reader to a tab that left.
- Ledger: 10 of the 55 new keys read against their units, 8 good. Every moved root unit has its key on the page named.

## NOT CHECKED
Rebuilt pages in a browser; checkpage and `ledger.py`; lesson 6's data script (the author reports all pass).

The page: Clear to publish
The root change: Fix first (errors 1 to 4; no further review needed if applied as written)
