# Lesson 3, expert check of the 19 polished passages

No server started: the facts were run in rounds 1 to 6.

**Nothing is wrong. Three wordings can mislead:**

1. **S3**, "the nearest one counts" can be read as the nearest city.
   - OLD: `the city decides the country: the nearest one counts.`
   - NEW: `the city decides the country. The direct decider counts.`
2. **S5**, the disk is the reason only when the index does not fit in memory. In A7, at 1 million rows, it fits.
   - OLD: `in a large table, a random one goes to a place in the middle that often has to be read from the disk first`
   - NEW: `a random one goes anywhere in the middle, and once the list is larger than the memory, that place often has to be read from the disk first`
3. **Summary, row 9** reads as "written first".
   - OLD: `The rule for every row that is written first, the untouched old rows later, in two transactions.`
   - NEW: `First the rule for every row written from now on, then the check of the old rows, in two transactions.`

**Right:** "From now on every row that is written is checked ..."; the table in its new order, why ADD COLUMN needs the table alone; Emma's five messages in one DELETE (the foreign key is checked at the end of the statement, and no other message answers them); 15 rows with `split_users`; the other passages.
