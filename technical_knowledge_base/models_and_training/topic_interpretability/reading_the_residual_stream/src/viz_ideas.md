# Lesson 4 visuals (one per core idea)
- Opening: two facts and the question (static diagram: person, town, country; dashed never-stated arrow; magpie's wrong pick).
- 1 The logit lens: stepper up the 7 readings for the opening person, seed 0 (stack of blocks, top 3 tokens, rank of the town's first piece, country's place among 8), step list on the left.
- 2 KL: line chart of KL per reading, one dot per seed, untrained in grey; a worked table of 5 tokens in the text.
- 3 Lens bias: bias per reading per seed, with the table of the five most over-rated tokens after block 1 per seed.
- 4 The tuned lens: logit against tuned KL per reading, constant lens as a dashed line.
- Two hops: per-reading shares (known country, two-hop country, untrained control, own town), lens toggle.
- 5 A blank reading: three ranges after block 5 (logit, tuned, tuned on untrained), known half.
Rejected: a 3D view of the stream (depth carries no information here); an animation of training the translators (the change over training is not the point).
