# Visuals of lesson 0 (2026-12-16)

Built (each on the course's world, `src/world/`):
- **A label against a score** (section 1): two static grids side by side; the slogan's picture. Static: structure, not a process.
- **The loop, one step at a time** (section 2): a 9-step `RD.anim` (bare loop, named loop, one 7-move walk with a wall bump). A process, so a stepper with its step list.
- **Discount weights on the 6-move route** (section 3): bars, γ = 1 or 0.9. One toggle, numbers in the caption.
- **Two policies as arrows** (section 4): a static grid with a toggle.
- **The walk widget** (section 5): the random agent walked from A1 (seed 2) with the running average on a log axis converging to −59.43. A widget the text asks the reader to drive; it does not autoplay.
- **Values under two policies** (section 6): shaded value grids, toggle; opens on the shortest-route policy so the check's answer is not in view.
- **Q* at the edges** (section 7): static, with a closed table of all 60 numbers.
- **The route as tokens** (section 8): a 5-step `RD.anim` of the LLM bridge.
- **Discount weights over 30 steps** (Advanced): 2D bars, γ = 0.9, 0.99, 1.

Rejected or retired:
- The 3D loop stage (`stg-loop`, retired to `retired/parts/`): a flowchart in 3D, against the 2026-11-19 rule; its γ content is the Advanced chart, its loop the section 2 stepper.
- A value-iteration sweep animation: lesson 2 owns it.
- A learning curve of an agent improving: no learning algorithm is taught in lesson 0 (lesson 1 onward).
