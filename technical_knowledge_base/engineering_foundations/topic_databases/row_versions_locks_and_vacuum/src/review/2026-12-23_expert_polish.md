# Expert, last check, lesson 10

**Can be published.** Nothing must change. Read against README.HOT, the manuals of 18 and 19 and the records; no new server run.

- **(a)** Right: the note (`t_ctid`) also names a version on another page, and a writer that has waited follows it there.
- **(b)** Right: a reader from the index follows the chain only inside the page.
- **(c)** Right: a line pointer that leads on holds only a pointer number of its own page. README.HOT gives the same grounds as a design choice: each page can be cleaned alone, and a reader need not visit many pages. Step 3 says both.
- **(d)** Right, also the reason why the other indexes get an entry on the same page: they share the line pointer, and it cannot lead on for one index and not for another.
- **The 57:** the inference is true. A version takes 40 + 4 bytes, so the page counts as nearly full at 167 pointers (the record says 167): 163 updates after the four rows. 61 × 163 = 9,943, and 10,000 − 9,943 = 57.
- **What waits for VACUUM:** the line pointers; index entries can go earlier.
- **Border:** a version whose maker was rolled back goes in spite of an old snapshot (my round 1 run).
- **Weak table lock:** right.
- **REPACK:** the index that stands in for the key, the table that looks empty and its condition agree with the 19 manual.
