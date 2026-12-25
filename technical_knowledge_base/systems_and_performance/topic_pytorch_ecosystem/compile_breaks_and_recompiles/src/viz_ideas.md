# When torch.compile does not help. Visual ideas (built and rejected)

| Idea | Where | Why |
|---|---|---|
| Stepper: the function left, compiled graph 1, Python and compiled graph 2 right | 1 | the cut happens at one line, and the pieces run in turn in every later call |
| Three lanes, one forward pass each | 1 | the same line in three places: 1, 2 and 8 runs, and how much is left to Python |
| What is left after a break: one rest in guess, a rest in every round of the loop | 1 | the reason for the loop rule: each rest holds the next break |
| Three boxes, one for each level of the error message | 2 | shows which line to repair and why its place matters |
| Two lanes: .item() with if, and torch.where | 3 | 8 runs become 1 |
| Four rows of twelve squares | 4 | which changes settle and which run into the limit is a pattern in time |
| Three rows of six squares | 5 | the same lengths, three settings; the 1 stands out |
| Bars: first step with 4 and 8 blocks | 6 | only one of the two grows |
| Two lines that cross | 7 | a cost paid once against a cost paid in every step |
| Rejected: an animation of the recompiles (the row shows all calls at once), a stage in 3D for the break (it stays in Advanced), a flow chart of the checklist (three lines of text do it) | | |

Advanced (taken over from lesson 16): the stage of the break (#stg-brk), the widget with nine breaking lines and twelve repairs, the grid of five ways to handle sizes, the phases of the first step for whole, per block and nested, and with the caches.
