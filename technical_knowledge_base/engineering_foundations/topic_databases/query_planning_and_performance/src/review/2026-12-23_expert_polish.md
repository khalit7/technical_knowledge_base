# Expert, lesson 5, last check

**It can be published.** Nothing has to change.

Checked:
- **The sums:** A 304,800 and 735,750; B 337,000 and 397,000: right after rounding. The step above 150,000 chats is right (I found it between 152,680 and 153,160).
- **143,870 x 17 is not 734,919:** right; the whole join uses about 5.1.
- **LIKE:** 0.237667 x 0.3985 x 100,000 = 9,471.
- **Bitmap scan:** the two parts and "heap" are right. rows=20: 1,000,000 / 50,796 = 19.7.
- **The sort:** 554.592 - 478.334 = 76.3 ms. "Nothing is broken in this plan" is fair: 416,067 rows are asked for.
- **The export's crossing**, a little above 200,000: agrees with my run.
- **The spill in steps:** correct; the bracket on mixing the key is right.
- **New York's times hold for the present statistics.** Three runs each, both estimates repaired: A 3.4 s cold, 0.9 warm; B 1.3 cold, 1.1 warm. The page says 3.4, 0.9, 1.2, 1.0. The planner chose A by itself; pages 1,605,436 and 167,375.
- **Section 2's new sentence** on two jumps: as in the source.

Server on port 55505 removed; script `expert_l5/r8.py`. Not checked: the drawings in a browser.
