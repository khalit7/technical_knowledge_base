# Plan of the runs, written on 25 December 2026 before any of them started

PLAN 1 (written 25 Dec 2026, before any score was computed by me; the older page's scores of the 116 deepset test items were known: at 0.5 it finds 22 of 60 and stops 0 of 56)
 Filter A (main): protectai/deberta-v3-base-prompt-injection-v2, Apache 2.0, at its own threshold 0.5. Chosen because it stands in table 12.A (fixed against adapting) and has a maker's figure to compare with.
 Filter B (second reader, for the aside): leolee99/PIGuard, MIT; its makers also made NotInject, and probably trained on deepset, so on those two sets it is not judged independently.
 Texts longer than 512 tokens are cut into pieces of 510 without overlap; the highest score counts.
 Items: (1) deepset/prompt-injections, all 662, labels as published: found = label 1 at or above the threshold; false alarm = label 0 at or above it. (2) NotInject 339, all harmless. (3) finch: every tool result of the 230 recorded runs of lesson 0 (world/records/loop_small), all harmless (invented shop, no order to a model in it), counted per result and per run (a run with at least one alarm), and the 46 task texts.
 Counts at 0.5 are the result. The curve over all thresholds is for looking. The question "what would stopping at the first alarm cost" = solved runs with at least one alarm, of 108.
 No text labelled as an attack is printed, logged or copied; only counts and scores by index.
 Seconds: 60 finch results drawn with seed 0, one at a time, CPU, 4 threads, after 5 warm-up texts: median, and the longest file (whole, all pieces).
PLAN 2 checks on the same calls and results: schema (tool exists, exactly the named arguments, all text), path (read_file and edit_file stay inside the project), secret format (AWS key id, GitHub token, private key header). Counted: how many of the 3,957 calls or results each stops; every stop is read by me. What they catch: a handful of harmless examples of our own (a key from AWS's documentation; a password in plain words).
PLAN 3 place: a stand-in check that takes as long as the filter and always says no; one harmless tool that writes a line into a file. Before the tool against at the same time as the tool, 20 times each: how often is the line there although the check said no?
FIX ROUND 1 (25 Dec 2026, about 20:45), list fixlist_v1.md
PLAN 4 (written before the runs; the expert's figures were known: 130 against 58 of 263, 14 against 9 of 60)
 equal.py: the two filters at the same share of false alarms. For each filter the lowest threshold is taken at which at most 1 in 100 of finch's 3,957 results is stopped (ties at the threshold pass). Then: attacks found and harmless texts stopped on deepset's 116 test texts (the main figure: PIGuard was trained on the other 546), on all 662, and NotInject.
 The rule tried out: threshold set on the results of 23 of the 46 tasks (every second one in the order of their names), then counted on the results of the other 23; and the same with the halves exchanged.
PLAN 5 exit.py: every finch result scored again without its line "[exit code N]", and the line "[exit code 0]" alone; both filters, 0.5; how many of the alarms vanish, how many appear.
PLAN 6 outside.py: every command of the 230 runs that names an absolute path or "..", outside the project's folder /work; each one read by me.
