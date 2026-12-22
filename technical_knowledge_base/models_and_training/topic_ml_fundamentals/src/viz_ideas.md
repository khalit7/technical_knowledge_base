# Reading tab visuals (2026-11-10, layout rollout)

Built:
- Fig. 1 `stg-step` (3D, renderer v2): one real step of the toy through the seven moments, then the four threads as arcs; driven by `RDE.step` and `RDE.stats`.
- Fig. 2 `rd-vn` (2D, RD.anim, five stretches), Figs. 3 to 5 (2D slider widgets): kept from 2026-10-24.

Considered and left out:
- A 3D bar field of the five networks by 16 layers (Fig. 2 in depth): the quantities span twelve orders of magnitude on log axes, which read better flat; Fig. 1 already shows the two recipes' layers in 3D.
- A U-shaped loop of the seven moments (forward along the front, backward along the back): truer to backpropagation's direction but harder to label and to number in order; the straight line keeps the moments in the page's section order.
- A 3D map of the paradigms in Beyond one network: a table with one row each says it; no spatial structure.

## Lesson 0 (Reading tab, 2026-12-22)
Built: message cards (static), message to row (table), one adjustable number (slider on the plane), cost per message (bars), training moves the line (stepper, three stages), lookup table against line (two planes), who sees which messages (diagram), points won (bars).

Left out: the loss as a surface over two weights (lesson 1 needs it, and it would be a second idea in section 4); a frame for each of the 20,000 updates (after the first the line hardly moves between frames); any 3D stage (all of it is flat).
