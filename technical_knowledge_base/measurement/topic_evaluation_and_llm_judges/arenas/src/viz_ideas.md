# Visual ideas: lesson 8, Arenas

What each section shows, and ideas not built.

## Built (Reading tab)
- 1 Win rate: Claude's 5 x 5 matrix of wins over battles, shaded by share, with each player's win rate. The uneven schedule is visible as the battle counts.
- 2 Bradley-Terry by hand: stepper (6 steps) on robin-sft, robin-dpo, robin-grpo: the three pair results, actual against predicted wins as strengths are rescaled, then the settled predictions against what was observed.
- 3 Logistic regression: slope chart from win rate to rating (robin-sft drops from first to second).
- 4 Online Elo: stepper (5 steps): ratings after every 8 votes in three orders, then first place over 1,000 orders and robin-dpo's range.
- 5 Intervals: gaps from robin-sft with bootstrap intervals, and rank shares as stacked bars.
- 6 Ties: the rule's 800 dpo-grpo votes as one stacked bar, then the gap under half-wins and dropped ties.
- 7 Style control: dumbbells (rating without and with the length column) and the two length coefficients with intervals.
- 8 Best-of-N: stepper (5 steps): ten copies' ratings on one split, the best kept, the fresh-vote rating, histograms over 2,000 splits, inflation by N.
- Closing: slope chart of the five players ranked by the word rule and by Claude.

## Not built
- An interactive arena: the reader picks a schedule (balanced, uneven) and a voter and sees win rates and ratings diverge. The arena page's "Fit the votes" tab already fits real arena votes, so it was left there.
- A 3D likelihood surface over (theta_dpo, theta_grpo): depth carries no information a contour plot would not, and the section reads without it.
- Animated Elo on the MT-Bench votes: same lesson as robin's three orders, with less familiar players.
