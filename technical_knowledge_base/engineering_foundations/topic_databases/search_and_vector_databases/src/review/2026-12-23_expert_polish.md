Can it be published: yes.

Real errors: none. No replacement text needed.

What was checked
- Walk, by hand: all 8 distances, every list and the stop follow HNSW's rule with a list of 3. C drops out when B is opened, so H is never seen. True nearest three: H, F, D.
- 1,095 pages: 42.5 + 949.4 + 92.2 + 11.0 = 1,095.1. In walk.py opening reads the page of links, comparing reads the page of the vector; 11 is the start page and ten rows; the sum is never more than 1 page off in 500 questions. (Read from the script and l17.json, not run again.)
- Section 7 and A10: nothing true lost. Both tables, relaxed_order, the error message, partial index, partitions (now with the way each user was read), the planner and MATERIALIZED are there. The planner's price figures are gone; the remaining sentence is right without them.
- My four points: all fixed (BM25 better alone; Lucia's searches hand over what they saw; "error or E4012"; 16,384 bytes).
- Section 8: 1,239 + 38 - 48 = 1,229; the order of the methods agrees with my five builds.
- Figure at 1440 and 820 pixels wide: agrees with the table, labels do not overlap, no script errors. Dark theme and phone width not looked at.
