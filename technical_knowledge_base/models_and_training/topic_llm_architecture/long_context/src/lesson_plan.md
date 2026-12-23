# Lesson 7 plan: Long context (what breaks past the trained length, and what fixes it)

Course: LLM architecture (the course plan, row 7). Reader: has lessons 0 to 6 (6 and 5 as their
plans say: lesson 5 teaches RoPE as a rotation of queries and keys by position, in frequency pairs; lesson 6 teaches sharing keys and
values across heads). The KV cache is owned by inference lesson 1: re-defined in a clause here and linked.

## Opening
- Where we are: lesson 6 made each token's keys and values smaller (shared across heads). Lesson 5 marked order by turning queries and
  keys by an angle that grows with the place. Neither asked how long a text a model can read.
- The question, as a failure on the world: robin has 256 place rows; a 300-token story has no row for place 257 (the code stops).
  The guest turns instead of adding rows, so it can be given a longer text: given 65,536 tokens of a novel, twice the 32,768 it was
  trained on, its loss is flat to 32K and then climbs (numbers from `lesson7/out/guest_past.json`). Why, and what fixes it?
- At the end: say why a model breaks past its trained length, what each fix changes, what long prompts cost, and what a "128K
  context" promises.
- Core ideas (7): the context window and length extrapolation; the cost of length (attention's square, the cache's line); position
  interpolation and NTK-aware scaling; YaRN and training at length; sliding-window and sparse attention; effective context; what
  long context does once trained: retrieval heads.

## Sections
1. **The context window: what breaks past the trained length?** Worked: wren with RoPE (3 seeds) read at 2,048 tokens, 8 times its
   256; loss by position; then the guest at 65,536. Why: distance d appears L - d times in a training window; the slow pairs turn to
   angles never seen. Slogan: "A model has only learned the angles it has seen." Wrong idea: "the context limit is a memory limit".
2. **The cost of length: attention's square and the cache's line.** Worked on the guest by formula (`cost.py`): attention work per
   token grows with T; its share 4% at 1,024, 59% at 32,768; the cache 12 KiB a token, 384 MiB at 32,768, equal to the weights at about
   80,400 tokens. Measured prefill times as a rough check. Slogan: "Work grows with the square, memory with the line."
3. **Position interpolation and NTK-aware scaling: stretching RoPE.** By hand on two frequency pairs (lesson 5's pairs): angle = place
   x frequency; PI divides the place by s (every angle back in range; close places blurred); NTK raises the base (fast pairs nearly
   untouched, slow pairs squeezed). Wren numbers per rule. Wrong idea: "squeezing positions is free".
4. **YaRN and training at length.** YaRN: per pair, keep the fast, squeeze the slow, ramp between, plus a temperature. Wren numbers;
   then continued training at 1,024 (3 seeds), with the control of the same extra tokens at 256. How production models do it (sources).
5. **Sliding-window and sparse attention.** By hand: a window of W keys per query; work W x T instead of T^2/2; cache W. Wren win64:
   no wall, a small in-length cost, and copying from 100 back fails while 50 back works. Local and global layers (Gemma 3), sparse
   attention (fixed patterns, chosen keys) in a paragraph; DSA and MLA's detail linked to lesson 6.
6. **Effective context: what a long context promises.** Needle test; the guest's one needle against four similar needles by length and
   depth; RULER (half of the models claiming 32K hold at 32K), lost in the middle (U shape).
7. **What long context does once trained: retrieval heads.** Rank heads by weight on the needle while answering; switch off the top 10
   and 20 beside random sets; ordinary-text control; fluent and wrong answers. How far to trust it.

Summary for later; you can now; what is still open (a cache that grows with every token: lesson 9, models with a fixed-size memory).

## Advanced (t-adv)
The whole older page, ids kept (lc-s0 to lc-s9, lc-more, stg-*), A0 to A9, each opened by a line naming the lesson section it extends.
KV-cache calculator tab unchanged; Further reading last.
