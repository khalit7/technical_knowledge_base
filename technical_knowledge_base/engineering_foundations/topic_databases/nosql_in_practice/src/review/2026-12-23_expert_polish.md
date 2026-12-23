Can it be published: yes, with two small corrections.

1. S7, lightweight transaction. "Another partition lies on other machines, which are not asked." Not always: in the lesson's own drawing chat 1 is on B, C, D and chat 4 on C, D, A.
   Replace with: "The agreement covers one partition. Another one can lie on other machines, which are not asked."

2. S3 aside. "because a few small pages that lead to the piece are written with it": I traced the writes: 32,768 + 4 x 4,096 = 49,152 bytes at every checkpoint. The tree has 3 levels, so at most two of the four small pages lead to the piece; the others are the file's own bookkeeping (WiredTiger's lists of used and free space).
   Replace with: "because four small pages of 4 KB are written with it: those that lead to the piece, and the file's lists of used and free space."

Checked and right:
- Fourth index page: the index on chat_id has 3 levels (1, 40, 11,096), and the 587 entries stand on two leaves (264 + 323). The index on chat, time, id has 4 levels, and its last leaf for this chat holds 29 entries, so 50 need a second one.
- 100,000 chats in the sample's tenth; the short document has 99 bytes; 7,507 / 50 = 150.
- Timeline: 90 - 50 = 40 and 90 - 30 = 60; both answers are in the stored run. "Every write needs a condition" is right.
- "Keeps a note for it": Cassandra's hints; the Advanced tab gives the three-hour limit.
- Batch, later time wins, the month key, the Redis limit and "In the drawing, ... a quorum" are right. The links to lessons 8 and 10 lead to pages that cover the subject. Nothing true that matters was lost.
