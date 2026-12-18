# Visuals of lesson 1 (2026-12-18)

Built (each chosen by what the concept is):
- Opening: log-scale bars of the puzzle (one chain, CPU wins; fp32 matmul, GPU wins), CPU = 1. Static: two numbers side by side.
- Section 1: stepper, 6 + 3 in a 4-bit ripple-carry adder, one column per step (the carry's wait is the point, so it steps).
- Section 2: static timing diagram of one clock tick, the carry through four columns, sum bits hatched until right. Illustrative times, said so.
- Section 3: static 4 x 4 matmul with row 1 and column 1 highlighted and the four multiply-adds of C[1,1] in order.
- Section 4: stepper with two modes (one chain, four chains) through a 4-stage pipeline over 8 ticks; and the measured chains chart (CPU core one lane, GPU per lane) with the unit limits dashed.
- Section 5: log-scale bars of the two measured ladders, multiply-adds per tick.
- Section 6: three paired bars, FLOPs per tick, clock held, peak at that clock (measured beside it): width beats clock.
- Section 7: log-scale bars of six GPU / CPU comparisons, coloured by fair (same work and format), calculated, and mixed format.
- Summary: the course world's zoom ladder with the multiply-add rung opened.

Rejected:
- A 3D die or transistor view: depth carries no information here.
- An animated tile race (the old page's): replaced by a table in Advanced A1; the per-tick bars carry the same point with measured numbers.
- A gate-level animation of the FMA unit: stage counts are not published, so it would be invented.
- A power or clock-over-time chart: lesson 7 owns it.
