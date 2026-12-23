**Can it be published: yes.**

No real errors in the changed passages.

Checked:
- **to_months.sql as printed:** rerun beside a program that starts a chat and then saves its message. Both finished. Without the two LOCK lines the same test ends in a deadlock.
- **Author's test (record read, not rerun):** 5,883 messages, 0 missing, 0 deadlocks, switch 0.5 s, 189 refused tries, all during the switch.
- **26 milliseconds:** the record says 25.7 for the 10 million rows.
- **GRANT, defaults, views, foreign keys, 1 June and the invalid index:** all in Advanced A4, and right.
- **Id lookup:** 42 pages against 4. **Chat lookup:** 36 + 5 + 8 = 49.
- **Sums:** 15.6 TB and about 16 with the index, 7.2 TB, eight servers against ten, 17.6%, 28% of the write limit.
- **Lost:** nothing true that a reader needs.
