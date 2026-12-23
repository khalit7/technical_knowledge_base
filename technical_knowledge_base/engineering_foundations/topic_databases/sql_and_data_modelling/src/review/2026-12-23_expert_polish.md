# Expert check of the final polish, lesson 1

**No errors.** No replacement wording is needed. Every passage in `changes_polish.txt` stands in the built page as listed, nothing else in the Reading text changed, and the Advanced tab is unchanged.

Both round-2 errors are gone:
- Interview: "the next 20 after the last row I have seen (its values in all the ORDER BY columns)" is right for any sort order.
- Opening: "Two things are shortened" now names the +00 of a time as well.

## Checked on PostgreSQL 18.7
- All query boxes match, the two new ones included: `zero_count` 2, 2, 1, 0; `chat5_zero` 4, 1, 1, 2, 0.
- `tokens IS NOT NULL` returns seven messages. `ORDER BY tokens DESC, id` puts message 2 before 4.
- Chat 5: COUNT is 0, SUM is NULL. For Oskar, COUNT(*) is 1 and COUNT(chats.id) is 0.
- Grouping by `users.id` alone and showing the name works, as the aside says.
- `ORDER BY cost / 2` is refused, and the reason given is right.
- SELECT DISTINCT with a SUM in the same query still shows 1,420.
- NOT EXISTS "in one pass over both tables": this is the plan seen in round 2 (a hash anti join).

## Contradictions
None found. "By the rule just above" and "the closed box below" point to the right places; the summary row, the terms and the interview answers agree with the new text.

Not checked: the new reading time (30 minutes, 8 in asides).
