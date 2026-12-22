# Lesson 11, check of the final polish: two errors

1. **Section 4, what was done to "Copy".** The old network does not move either: `backward()` puts slopes only into the network that runs, so the old one has none and Adam skips it (tested: no weight of either changed).
   OLD: `the optimiser was built first, then the network was copied. It moves the old one.`
   NEW: `the optimiser was built first, then the network was copied. It still holds the old one, which gets no slopes, so nothing moves.`

2. **Section 7, few pairs.** Once in 32 (0.031) misses the bar of once in 40 set just above, and pairs on one inbox share its luck, so this does not "prove" a gain (decision 27).
   OLD: `So a few pairs prove a gain only when there are at least five and all agree.`
   NEW: `So with a few pairs, ask for at least five, spread over several inboxes, and all agreeing. Even then say "probably".`
