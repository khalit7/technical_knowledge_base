# Lesson 14, expert check of the final polish

## Errors

None.

## Optional

- **S4, a machine dies.** "clicks wait in the service's memory". The sentence just before says the replicas answer the redirects, so a reader may think that people wait. Only the counts wait. Clearer: "the click counts wait in the service's memory".

## Checked and correct

- **Round 4, error 1:** "The percentages above are from one repeat of three" fits the text above it (stored sentence too).
- **Round 4, error 2:** 107 MB for 10,000 people with 100 posts each; a hundred times that is about 11 GB, over the test database's 3 GB. The run's limit is 3,072 MiB.
- **Room left:** 1,667 + 232 = 1,899. Version 2's medians: 6,942 a second on many links, 7,079 on one; "about 6,900" is right.
- **"Almost four thousand simple reads":** lesson 6 has 3,893 (the world's own run 3,769). Sections 1 and 2 agree, and 1,899 stays below it.
- **Primary dies:** lesson 9 promotes the replica that received the most, by hand in four steps, and names Patroni; lesson 10 explains Patroni. Failed writes go back into memory, as the printed code does; inserts fail, so "new links cannot be made" is right.
- **"Brings an index":** true in Postgres for every primary key.
- **"Both rows use the same Redis":** true in the lab code; only the order of reading and adding differs.
- **"Why 200, not 101?"** and **"for so few requests":** right.
- **Cuts:** nothing needed later is lost. Section 7 still says "It is section 5's race"; "failing open" is still defined where it is used; the opening still says that the shortener is a second, small service.

**Pointers, opened on the published pages:**

- Lesson 11: A11 has the rate-limit algorithms on one burst; A6 has the 243 times; section 5 is the circuit breaker; section 7 has the canary.
- Lesson 13: section 7 is prompt caching; A5 has batch APIs and "embeddings from different models live in different spaces"; A7 and A8 have routing to cheaper models; A8 has the semantic cache's false hits.
- Lessons 11, 12 and 13: 34, 33 and 30 minutes, as quoted; `check_times.py` finds 0 stale quotes.
- $4.59 and Sonnet 5.6 ($2 and $10) agree with lesson 13.


Clear to publish
