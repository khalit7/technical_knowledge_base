# Lesson plan: Libraries on top: which lines of your loop does each take over? (lesson 24)

**Place.** Part 5, after 23 (Shipping a model), before 25 (PyTorch: the map). Prerequisites 14 and 18. Rebuild in place of "Libraries on top of PyTorch".
**Question.** Which lines of my loop does a library take over, what does it decide without telling me, and when do I hand the loop over?
**Running model.** Lesson 7's small GPT on lesson 0's page of Alice: 3,186,944 numbers, 150 steps, 8 windows of 64 characters.
**Puzzle.** The same training in our loop and in the Trainer: losses of steps 0 and 1 are equal, step 2 is 3.1678 against 3.3574, no error. (The clip at 1.0.)

| Section | Core idea | Instance | Visual |
|---|---|---|---|
| 1 | The ten duties | `full.py`, two processes | the program with its lines lit duty by duty (stepper) |
| 2 | Who takes which duty | four libraries; a torchtitan recipe; four programs, one output | table of ticks |
| 3 | Equal settings, equal losses | 150 losses to the last bit | the same loop four times |
| 4 | How to find the setting that differs | hook, printed settings, proof both ways; one slope through two updates of AdamW, with and without the clip (table) | lengths against the limit |
| 5 | The other defaults | three settings, where the difference begins; what a small test hides; list to compare (all nine settings and the dated table closed) | dots of the change |
| 6 | The average over unequal pieces | four losses by hand; 124, 10, 90, 13 characters; who divides afterwards (table), the two traps of the count | share of each piece, right and wrong |
| 7 | PEFT and TRL | 131,072 numbers counted by hand; defaults of three classes | none (table of LoRA's sizes) |
| 8 | When to hand over, when to go back | four questions, three cases | the questions as a flow |

**Not here.** DDP (18), FSDP2 (19), autocast and clip themselves (14), pieces (5, 13), checkpointing (13), LoRA and preference losses (training course).
**One rule, the same words everywhere.** The comparison rule (section 3): print enough (six digits, first and late losses, step size, not rounded, and length of the slopes at every update), run the real case (processes, pieces, number format, texts).
**Slogan.** Know the loop, then hand it over.
