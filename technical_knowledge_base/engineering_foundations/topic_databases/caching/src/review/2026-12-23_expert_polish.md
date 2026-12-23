Can it be published: yes.

No real error in the changed passages.

- "Counted", the early delete: right. Step 2 is the read, 3 the COMMIT, 4 the delete, 5 the store. The rule matches my runs of round 6.
- Version counter: right. An old list is found again when the restarted counter (missing counts as 0, the next rename makes it 1) reaches a number under which a list is still stored. With a TTL that is possible only until that list's TTL ends. counter_out.py records it: v0 and v1 were hits with old titles.

One true sentence was lost in 4c (it is nowhere else in the Reading tab); restoring it is advised, not required:
OLD: "The second goes wrong with both kinds of pairs."
NEW: "The second goes wrong with both kinds of pairs: with a load, the rename stores the new list, and then the slow load stores the old one over it."
