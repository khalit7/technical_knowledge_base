# Lesson 19, FSDP2: plan (2026-12-24)

**Question:** what if the model does not fit one card? **Slogan:** "Gather a layer, use it, let it go."
**Before:** lesson 18 (ranks, shared calls, DDP), lesson 13 (what fills a card). **Next:** lesson 20, DTensor (wider), or 21, Your own operator.
**Puzzle:** the small GPT on four ranks: 12,747,776 bytes on each with DDP, about 3,187,200 with FSDP2, the same losses. Where are the other three quarters while a layer is calculated?

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | What DDP keeps | four numbers a parameter: 51.0 MB on every card | 16 quarters on each of four cards, or four |
| 2 | Split parameters | lesson 18's table on two ranks; two short lists | stepper A: rows kept, borrowed, slopes, mean |
| 3 | Gather, use, let go | one step on four ranks, bytes from a recording | stepper B: nine moments |
| 4 | fully_shard | the script; the optimiser too early; rank 0 alone | five pieces against one |
| 5 | The bill | two ranks: 1 model received against 1.5 | bars: between steps, highest moment |
| 6 | Saving in parts | save on 4, load on 2 and 1, two losses compared | four files, two ranks |
| 7 | Clipping and 16 bits | 7.6101 and 8.0850 give 11.1032 | right triangle |
| 8 | Will it fit? | rule tested on a 101 MB model, then 3 billion parameters | calculator |

**Traps to defuse:** wrapping only the model works but saves less; an optimiser made early learns nothing without an error; evaluation on one rank; a rank's own norm; FSDP2 does not shrink what is kept for backward; on a 4-block model the borrowed part reaches a whole model.
**Not here:** ZeRO's stages and formulas (Data parallelism and sharding), DTensor's rules and the mesh (20), how a hang is found (18), checkpointing and accumulation as tools (13).
**Advanced:** what lesson 18's page had in A4 (FSDP2) and A9 (DCP), run again on 2.16.0 where possible, and the meta device.
