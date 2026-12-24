# Lesson plan: Keeping it right: edits, deletions and permissions (lesson 19)

**Question**: the system works today. Tomorrow a document changes, one must be forgotten, and a reader appears who may not see everything. How does the answer stay right?
**Slogan**: A copy never knows that it is old. You have to ask.
**Prerequisites**: lesson 0 (wren, passages in a prompt, the Norvane handbook) and lesson 3 (vectors, closeness), both restated in a clause. Lessons 12 to 18 are not assumed.
**World**: lesson 0's 20 made-up notes, one more note that names a person, and 30 notes for the management only (`lesson19/norvane.py`). Readers Noa (open notes) and Ada (all).

| Section | One idea | Numbers (`lesson19/out/`) |
|---|---|---|
| 1 Derived copies | one edit makes passage, vector, two indexes and cached answer wrong | 45 to 20 days; closeness 0.518 and 0.505 |
| 2 Content hash and sync pass | recompute only what differs, delete what is left over | 50 kept, 1 computed; 5 ms against 0.4 s |
| 3 The stale window | half the interval, or an empty queue; caches add their own | 30.2 s, 4.7 s, 0.013 s; 66 s behind 2,000 documents |
| 4 Second index and switch | vectors of two models cannot be compared | 0.30 for one text; 158, 139, 89, 25 of 188 and 168 |
| 5 Deletion from every copy | hidden is not gone | 8 places before, 4 after everything the database can do |
| 6 The permission filter | a rule in the prompt is a request, a filter keeps the text out; filtered answers sound complete | leaks 59, 57, 42, 57, 0 of 60; 9 and 0 of 12 |
| 7 Indirect prompt injection | the attacker chooses the sentence; limit what an obeyed order can do | 24, 16, 6 and 37, 36, 38 of 40 |
| 8 The fixed question set | it finds only what it asks for | 40; 0, 27, 20, 39 of 40; 1 of 60 without a leak |

**Order**: the text changes (1 to 3), the model changes (4), the text must go (5), the reader changes (6), the writer is hostile (7), and how to notice any of it (8).
**Asides**: long documents and moving cuts; random orders; row security; one planted note; what 40 of 40 proves.
**Not here**: speed, cost and whether a cache is worth it (lesson 20; until then A7 to A9 and the Cost calculator), monitoring of live traffic (Evals in production), injection as a security subject (Agent security), row security in general (Data modelling), clean-up in PostgreSQL (Row versions, locks and vacuum).
**Went against the plan**: tags and a data-only rule did lower the French order from 24 to 6 of 40; they did nothing for the second order. The page says both. The long rule did lower leaks (28 points).
