# Lesson 7, check of the final polish

Four changes; the rest is right.

1. **Section 8, wrong direction.** The later change can be lost alone.
   OLD: "so it can only be lost together with it, never survive alone."
   NEW: "so if the first is lost, his is lost too. It never survives alone."
   "At once" is right. In my run a second session saw the row while its log was still only in memory; after the kill both that row and the row built on it were gone.

2. **Section 2, contradicts sections 3 and 8** (written is not yet on the disk).
   OLD: "'The log is on the disk up to X' means: the file has reached the place X."
   NEW: "'The log is on the disk up to X' means: the disk has stored everything before the place X. (Section 3 shows why writing to the file is not enough.)"

3. **Section 5, misleading.** Four of my 12 kills were arranged to end at a border; by chance that is rare.
   OLD: "In 12 kills with reused files it was 8 times the zeros and 4 times the old position."
   NEW: "We saw both in kills with reused files. Usually it is the zeros; the old position appears only when the log ends exactly at the end of a piece."

4. **Section 8, arithmetic.** Headings: 24 bytes per 8,192, so 168 × 24 ÷ 8,168 = 0.5, not 1.
   OLD: "and on average 1 for the headings of the log file."
   NEW: "and on average not quite 1 for the headings of the log file and a few other records."

Checked and right: everything else you named, including the parts of the 3.2 MB, three records per moved row, the damaged byte, 186 and 277 MB.
