# Lesson 10, expert check of the polish
No error in the 13 changed passages. All numbers recomputed; both errors of round 4 are fixed everywhere.

## One error in the header line (older than the polish, missed until now)
There are 300 training messages, not 100.
OLD: A network gets 99 of its 100 training messages right, and its held-out loss
NEW: A network gets 99 of 100 training messages right, and its held-out loss

## Before publishing
index.html (22:45) is older than three Advanced and Further reading parts (30_tab_adv_a, 30_tab_adv_c, 70_tab_more; 22:49), which now point to lesson 11. Those links are not in the built page: run build.sh again. Their targets exist in lesson 11 (#t-lab, #t-debug, the four presets).
