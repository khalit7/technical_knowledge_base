# Lesson plan: Induction heads (lesson 7), written before the HTML

Title: "Induction heads: how does a model copy what followed last time, and when does it learn to?"

## Opening
- Where we are: lesson 5 (activation patching) copied vectors between a clean and a corrupted run to find which are enough
  and which are needed; lesson 6 (being built) estimates the same with gradients. Both found places; neither found a
  mechanism made of named parts, nor asked when training built it.
- The puzzle, on magpie: "Here is a code: <30 random tokens>. Again: <the same 30>". The random tokens cannot be known from
  training (chosen at random for this prompt), yet magpie's loss on the second copy is 0.05 nats (first copy about 9.0,
  chance ln 8192 = 9.01). It must read the answer from earlier in the prompt. Which heads do it, and when did it learn to?
- Names and variables: magpie, magpie-attn2, the wired model, Pythia are names; a code is a sequence of random tokens;
  letters: [A][B] ... [A] are placeholders for any tokens (the subject's own notation, said once), t a position, L a loss.
- Core ideas (6): previous-token head; induction head (prefix matching, then copying); prefix-matching and copying scores;
  K-composition; the phase change; the in-context learning score.
- You need: lessons 1 (mean ablation, controls, the verdict rule), 5 (patching, path patching, AND/OR), architecture
  Attention (queries, keys, values, heads), the residual stream.

## Sections
1. Previous-token head: which head looks one step back? Definition. Wired head 1.1 (built by hand) and magpie-attn2's head
   in block 1 (5 seeds). Figure: attention heatmap on the display code (toggle wired / attn2 seed 0). Score defined here
   (previous-token score) with its numbers and untrained control. Recap.
2. Induction head: find the last time, copy what followed. Definition: prefix matching + copying. Worked instance: the
   display code, one query token, its earlier copy, the token after it. Wired 2.1 stripe, attn2 2.x stripe. Why one head
   cannot do it (aside: a head's key sees only its own position's token). Slogan.
3. Prefix-matching and copying scores: how heads are found. Formulas in words and code; table over all 12 heads of attn2
   (5 seeds) with untrained control and wired known answer. The check by intervention: mean-ablate the found pair against
   20 random pairs: loss on second copy returns to first-copy level. magpie: several heads (3 to 5) share the job (an OR).
4. K-composition: which input of the induction head reads the previous-token head? Definition (Q-, K-, V-composition).
   The path test (path patching from lesson 5 applied to one input). Wired: key only (known answer). attn2: key big, query
   small, value none. magpie: single-head test shows nothing because several heads stand in (aside).
5. The phase change: when in training. Definition (Olsson). Animation of I's stripe over checkpoints beside the prefix
   score and the code documents' loss. Window 10% to 90% per seed; seeds differ; overall loss: no bump we can see at our
   resolution (slopes, aside). magpie earlier and faster. Pythia: between steps 512 and 1,000 in all three sizes.
6. The in-context learning score: does learning from context jump with the heads? Definition (loss token 200 minus 20;
   Olsson 500 minus 50). attn2/magpie on TinyStories: rises gradually, no jump at formation; yet at the end ablating I
   removes most of it, and from step 500 on. Natural text: the head attends to the token after an earlier copy from
   step 500, long before it works on random codes. Pythia: jumps in the same window. Claim only what runs show.

## Summary for later: the six ideas, the table of what each run showed, still open (lesson 8: a circuit end to end).

## Advanced: Olsson's six arguments and strength table; QK and OV circuits (Elhage); the 1-3 vs 2.5-5 billion tokens
discrepancy; Pythia discrepancy with the world smoke test; scores on bare sequences (world numbers); magpie's query path;
ablation tables per seed; loss slopes per seed; induction in GPT-2 small (lesson 8).

## Terms and symbols (where defined)
attention head, query/key/value (opening clause, linked); code (opening); token (opening); previous-token head (s1);
previous-token score (s1); induction head (s2); prefix matching (s2); copying (s2); prefix-matching score (s3); copying
score (s3); mean ablation (s3, clause, lesson 1); second-copy loss (opening); K-composition, Q-, V-composition (s4); path
test (s4); phase change (s5); checkpoint (s5); formation window (s5); in-context learning score (s6); nat (opening).
