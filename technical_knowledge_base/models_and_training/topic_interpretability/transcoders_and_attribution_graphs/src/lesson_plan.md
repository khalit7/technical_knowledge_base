# Lesson 12 plan: Transcoders and attribution graphs

Written 2027-01-02 before the runs' numbers were in; every number below is filled from `l12/out/*.json` by `l12/make_l12_data.py`.

## Title
"Transcoders and attribution graphs: can we draw every step from a name to a country, and check the drawing?"
(course plan: "How did the model get from the name to the country, step by step?"; the brief's "can we draw the path from a name
to a country, and trust the drawing?", sharpened: "trust" becomes "check", because the lesson's answer is a set of checks.)

## Opening
- Where we are: lesson 10 rewrote one vector of magpie as a few latents of a dictionary; lessons 5 and 6 found which vectors
  carry an answer; lesson 4 read the two-hop question with lenses and saw nothing of the town before the output.
- The problem: "Q: Which country does <two-hop person> live in? A:" needs two stored facts chained (person -> town, town ->
  country). Patching and attribution name places; they do not draw how one part feeds the next. Can we draw the whole
  computation as a graph of readable parts, and check it against what we know must be true?
- Core ideas (7): transcoder; cross-layer transcoder; replacement model; local replacement model; attribution graph;
  pruning and supernodes; validating a graph by intervention.

## Sections (question, worked instance, idea, formula and code, wrong idea, check, recap)
1. Transcoder: why an autoencoder is the wrong shape for tracing (it rebuilds a vector, the MLP's nonlinearity stays in
   between); a transcoder reads the MLP's input and writes its output. Worked: block 1..6 transcoders on magpie; L0, nmse;
   untrained control. Code: tc.py.
2. Cross-layer transcoder: one latent writes to every later MLP output; why (the same feature amplified in many layers);
   published numbers only (Ameisen et al.), none run here.
3. Replacement model: all six MLPs swapped at once; next-token agreement and CE; fact answers; single-layer vs all (errors
   compound); untrained control.
4. Local replacement model: on one prompt, freeze attention patterns and norm divisors, add error nodes: exact by
   construction (max difference printed); why attention must be frozen (aside).
5. Attribution graph: nodes and edges; one edge worked with numbers (activation x (decoder -> frozen path -> encoder));
   the sum check (incoming edges + bias = pre-activation); the graph of the two-hop prompt (seed 0).
6. Pruning and supernodes: influence (the normalised |A|, B = A + A^2 + ...), keep 0.8; node counts before and after;
   completeness and replacement scores; supernodes by label.
7. Validating a graph by intervention: zero a latent in the replacement (the edge's number checks exactly) and in the real
   model (the graph's prediction against the real change, rank correlation pooled over prompts, 3 seeds); the known-answer
   check: share of graphs with a latent labelled as the person's own town, against another town (control) and untrained magpie.
At scale: Qwen3-0.6B with its published per-layer transcoders, one two-hop prompt (Paris -> France -> euro), built with the
same code: pruned node count, error share. The Dallas -> Texas -> Austin example cited (Lindsey et al.).

## Terms and symbols (where defined)
transcoder, latent (lesson 10), L0 (lesson 10), normalised MSE, replacement model, next-token agreement, local replacement model,
error node, frozen attention pattern, norm divisor, node, edge, pre-activation, influence, logit node, demeaned logit,
pruning, completeness score, replacement score, supernode, intervention, labelled latent (lesson 10's P, R >= 0.8).

## After the runs (2027-01-02)
The plan held, with three changes the numbers forced: the untrained control copies more easily than trained magpie (lower
normalised MSE, replacement score no lower), so sections 1 and 6 say what the scores cannot show; check 2's graph-against-real
agreement is no better on trained magpie than on untrained, so it is read as a measure of linearity; no latent labelled with
the person's town appears in any graph, so the supernode of section 6 is a place ("the name") and section 7 swaps it.
The Qwen3 intervention found the "French" latents at the last position to be a competing answer, not the middle hop.
