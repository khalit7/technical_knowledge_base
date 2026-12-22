# Expert check, lesson 10, final polish

Two errors, both in section 9's code aside. The lab code and results are right.

## Errors

1. **A rule is again missing from the page: stop when `set_home` (or the copy) answers False.** `l10_worker.py` and `l10_orders.py` stop there; the page says so only for `take_office`. In my model of the printed code, ignoring the False loses every message: coordinator 1 stamps, fetches, copies to machine 2; coordinator 2 stamps; coordinator 1's `set_home` is refused; its `drop_copy` empties machine 1, still the home, which has not heard token 2. Bad: 30 of 286 states with two coordinators.
   Fix, after "to delete the old copy.": "Whoever is refused by any of these stops at once: after a refused set_home, the old machine may hold the only copy, and drop_copy would empty it." In A1's steps add: "a refused copy or map write ends the move".

2. **Writes during a move.** The code assumes none, and the polish cut the only sentence outside Advanced that said so (section 2, "Our runs leave out writes during a move"). A message added between fetch and `set_home` is lost, even with one coordinator.
   Fix, in the aside: "This code assumes that nobody writes to the group meanwhile. A real move must also catch up and hold new messages, as in section 2; the token does not do that."

## Doubtful but defensible

- **A1, "between the moves":** the 152,656 states also exclude app writes while the newest coordinator is frozen between fetch and map write. Add "(never between a fetch and the change of the map)".
- **Restart:** stopping leaves the old copy on machine 1. Safe, but say so.
- **`newest_here`:** the text explains "UPDATE 1"; the code compares with "INSERT 0 1". Say so.

## Checked and correct

- **My model**, with both rules and no writes during a move: 0 bad of 4,604 states (two coordinators) and 112,100 (three); a freeze or crash between any two calls, retries under a new token, messages added and deleted between moves.
- **The other rules** agree in page, worker and script: already there, highest token on every store, emptying before the copy, first token on a new machine.
- **`l10_orders.py`** (scratch copy): output identical to the stored run. Runs: restart 10 of 10, 110 seen; delete 0 and 110; fence 100 and 110.
- **Section 7:** 0.8 s follows from etcd's source.
- **Section 10:** Patroni's gap and `safety_margin: -1`, who leads against what survives, the reused claim number.
- **Sections 2, 4, 6, 8:** the new clauses are right.
- **The author's list** matches the text diff; no other trim removed something needed.

## Second check

OK to publish. No fixes needed.

- Text diff: section 9's aside has only the listed changes; A1's two additions are in the built page.
- The refusal rule stands just above the code, the "nobody writes" paragraph just below it. Both match the printed code, A1's steps, `l10_worker.py` and `l10_orders.py` (the script is identical to the one I ran).
- "It does no harm" is right: the map does not name machine 1, and the next copy there empties it first.
- All eight rules are on the page, in the aside. The order fetch, copy, map, delete is given in words there and as a list in A1.
