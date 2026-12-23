**Can it be published: no, not before the two table cells below (both ways back were run). Then yes, without another round.**

## Real errors
Both are in the table of the ways back, and both forget the CHECK.

1. **Step 2, before COMMIT: "ROLLBACK, and nothing has changed".** The CHECK was committed earlier and stays. My run: after the ROLLBACK a message of 2 June was refused (`violates check constraint "until_june"`). Whoever gives up here loses every new message from 1 June.
   Replace with: "ROLLBACK, and the table is as before the transaction. If you give up for good, drop the CHECK too: it would refuse every message from 1 June."
2. **Step 2, after COMMIT: "one transaction: take messages_old out, copy the rows of June into it, give it its name again."** As told it fails with the same error at the copy. The author's own run drops the CHECK first. With that it worked, and no row was lost.
   Replace with: "one transaction: take <code>messages_old</code> out, drop its CHECK, copy the rows of June into it, drop the new table, give the old one its name again. Quick only while June is small. The key stays <code>(id, sent_at)</code>."

## Checked and correct
- **Step 1's way back:** the old server followed the new one, then took over again (run).
- **Step 3's way back** from the file: record read, not rerun.
- **Locks:** ADD CHECK gave up beside an open reader; VALIDATE ran beside an open writer.
- **The date:** a later CHECK, validated, then the first one dropped: works.
- **Same id twice:** refused with the same time, saved with a new one.
- **Sums:** 14 + 150 days, 28 October, 16.2 + 0.3 = 16.5 TB.
- **Write limit:** the order is right, and the table and the interview answer agree with it.
