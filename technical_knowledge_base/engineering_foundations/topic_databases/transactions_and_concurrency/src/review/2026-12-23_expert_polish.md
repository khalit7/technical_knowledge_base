# Lesson 9, polish check: one error, 16 passages correct

**Error, section 6, First condition:** "It never noted that request 2 had counted, so it saw the conflict in one direction only, and that looks harmless." It saw neither direction. A REPEATABLE READ transaction takes no part in the check: neither its reads nor its writes are noted (README-SSI: a transaction at another level "will not be affected by SSI"; predicate.c, SerializationNeededForWrite returns false for it). I missed this in round 2: the old "only half of the conflict" was wrong too.
My run, a three-transaction pattern: with the first committer at SERIALIZABLE, one transaction got 40001; with it at REPEATABLE READ and the same statements, all three committed.
Write: "The reason: the server watches only SERIALIZABLE transactions. It noted neither what request 2 had counted nor the chat it added, so it saw no conflict at all."
The sentence before it: "remembers reads only for SERIALIZABLE transactions" is true, but covers half the reason.

**The new rule is correct.** For two transactions, a conflict in one direction leaves an order, the reader first (README-SSI; manual 13.2.3). My runs: one counts and adds, the other only adds; both committed in both commit orders, whether the count came before or after the other's INSERT. Coarse notes and the wider pattern in A4 are right.
Optional: that run also ends at 4 chats, because the other request never counted. Omit it or explain it.

**Also correct:** outbox UPDATE (UPDATE 1, then UPDATE 0 at 40 credits; ROLLBACK is the right reaction, or the email would be stored for an unpaid charge); autocommit=True with conn.transaction(), and the savepoint after an earlier SELECT; first statement takes the snapshot; pages of index and table; one reservation per transaction; A9's title.

**Cuts:** nothing needed is lost.
