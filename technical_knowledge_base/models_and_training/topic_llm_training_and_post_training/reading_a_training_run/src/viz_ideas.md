# Visual ideas: Reading a training run (lesson 2)

Every figure is a static chart of measured runs, drawn with the world's `world_draw.js` (`lossCurves`, `pipeline`); the change over training is the x axis, so no animation is needed.

- Opening (`rt-f0`): the four mystery runs, held-out loss every 50 steps, log loss.
- 1 (`rt-f1`): raw training loss, 20-step mean and held-out dots of the reference run; below, the same on a log step axis with robin-base's whole run and the two floors.
- 2 (`rt-f2`): final held-out loss against peak rate (log), with seeds and finch; below, four smoothed curves (too low, good, best, too high).
- 3 (`rt-f3`, `rt-f3w`): constant against cosine (2,000 and 4,000 steps) with their rates; final loss against warmup length at two peaks.
- 4 (`rt-f4`): the WSD trunk and its three decays against the cosine end points; rates below.
- 5 (`rt-f5`): steps against tokens per batch size for three targets, with the fitted hyperbola; the gradient noise scale along the run.
- 6 (`rt-f6`): held-out and training loss for 1 to 256 passes, toggles per run.
- 7 (`rt-f7`): gradient norm per step at three peaks with the clipping line; robin-base's norm over its run.
- 8 (`rt-f8`): garbage batches at step 1,001 (log loss); the peak-0.03 run and its restarts.
- Summary (`rt-pipe`): the course pipeline with pretraining lit.
- Diagnose a run: one small chart per gallery run (held-out and training loss, floors), answer closed beside it.

Not done (considered): an interactive "pick a peak, see the curve" slider over the sweep (the static sweep figure carries the same information); a 3D loss landscape (depth carries no measured information here).
