# The control, written before its first try (2026-12-25 21:00)

Question: does compaction solve more tries than doing nothing, or was 108 against 93 chance?
Runs: from the same 130 saved beginnings (first request above 6,000 tokens) one more batch of "nothing done" (window 8,000, no room made) and one of "compaction" (as before). Seeds of the continuations: 31 to 35 (after a compaction 1,000 more each time), used by no other lesson. Both run side by side on one server.
Counted: tries solved in one batch and not in the other; the net gap by whole tasks (tasks change sides at random, two-sided).
Rule: compaction is **confirmed** only if the new pair alone (compaction 2 against nothing 2) has compaction ahead with less than 5% chance. Anything else: "not confirmed, we cannot tell".
The same standard for early against late compaction: one batch alone does not confirm; early has only one batch, so it stays "cannot tell" whatever its gap.
Also reported: how far nothing 1 and nothing 2, and compaction 1 and compaction 2, lie apart. Nothing is run again whatever comes out; only tries that failed for a technical reason are finished.
