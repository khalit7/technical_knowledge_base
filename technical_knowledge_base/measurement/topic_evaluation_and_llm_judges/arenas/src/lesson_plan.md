# Lesson 8 plan: Arenas: from pairwise votes to ratings

Written before the HTML (2026-12-23). Numbers from `src/lesson8/out/lesson8.json` (analyse.py) unless a source is named.

## Opening
- Where we are: lesson 6 asked Claude which of two stories is better (pairwise, both orders); lesson 7 builds a judge to trust. Each verdict compared two checkpoints.
- The problem on robin: five players (robin-base, robin-sft, robin-dpo, robin-grpo, no-brake), 320 battles judged by Claude, scheduled unevenly as an arena's sampler is; and the word rule voting on every pair of eight players (22,400 votes). Which is best, by how much, how sure? Raw win rates put robin-sft first (0.836), but it met mostly the two weakest players.
- At the end: turn any set of pairwise votes into ratings with intervals, read a leaderboard rating and ask the right questions.
- Core ideas (8): the win rate; the Bradley-Terry model; fitting it by logistic regression; online Elo; intervals on ratings and ranks; ties; style control; selection by best-of-N.

## Sections
1. **The win rate**: battle, vote, win rate (ties half). Claude's matrix. sft 0.836 (60 of 60 vs base, 35 of 40 vs no-brake), dpo 0.707, grpo 0.564. sft-dpo 10 to 10. Wrong idea: the win rate is a strength. Check: which would you rank first? Slogan: a win rate depends on who you played.
2. **The Bradley-Terry model**: P(i beats j) = s_i / (s_i + s_j). By hand: sft, dpo, grpo, 120 battles, Zermelo's iteration: [1, 1.0727, 0.7091] after one round, [1, 1.023, 0.651] after 11; ratings 1500, 1503.9, 1425.4 (R = 1500 + 400 log10 s). Predicted 0.494, 0.606, 0.611 against observed 0.5, 0.6, 0.6125. Aside: why the iteration (expected wins = actual wins). Only differences mean anything: anchor.
3. **Fitting by logistic regression**: row +1, -1, label s; no intercept; PyTorch code (bt_torch.py, ran, same as bt.py within 0.04). Five players: dpo 1546.1, sft 1500, grpo 1469.7, no-brake 1022.3, base 459.2. Raw order sft, dpo, grpo; BT order dpo, sft, grpo. In an LLM: the reward model's loss is this (link preference tuning; lesson 9). In your work: MT-Bench people: gpt-3.5 0.652 raw vs claude-v1 0.650, BT claude-v1 1007.5 vs 1000.
4. **Online Elo**: R_i += K (s - E). One update by hand. 1,000 orders, K = 32: robin-dpo's final rating spans 206 points; first place dpo 602, sft 327, grpo 71. Arenas moved to BT (Chiang et al. quote). Aside: K 4, 16, 64.
5. **Intervals on ratings and ranks**: bootstrap over requests (the unit drawn); rule arena: votes-bootstrap 2.2 to 2.6 times too narrow. Claude: dpo - sft +46.1 (-70.5 to 157.6); dpo - grpo +76.4 (7.6 to 149.0). Rank shares: dpo 1st 75.4%, sft 23.3%, grpo 1.3%. Rule: sft-seed1 - sft -22.8 (-43.9 to -4.7) (lesson 1's twin gap). MT-Bench: claude-v1 and gpt-3.5 ranks 2 to 3.
6. **Ties**: 53.9% of the rule's votes. dpo-grpo: 15, 126, 659 ties. Half: gap 58.9, P 0.584; drop: 367.5, P 0.892; ranks unchanged. Claude: 2 ties in 320. Davidson in Advanced.
7. **Style control**: z = (len_A - len_B)/(len_A + len_B + 1), standardised; gamma. Claude: longer won 182 of 315 raw; gamma -0.397 (odds 0.672 per SD); ranks unchanged. Rule: +0.055; pass by length third 0.658, 0.738, 0.834. Caveat: observational. Link the arena page for Arena's coefficients.
8. **Best-of-N selection**: ten copies of robin-dpo, 280 votes each: best +36.7 on average (10th to 90th percentile 22.5 to 50.8); fresh 2,800 votes +0.0 (sd 5.6). 24.1 x 1.539 = 37.1. By N: 13.7, 28.4, 36.8, 43.9. Arena scale simulation 14.2; LMArena +11 after 50 tests and 3,000 votes (9 May 2025); Singh et al. (29 Apr 2025): 27 Meta variants; 19.2%, 20.4%; up to 112%; reply: 112% on Arena-Hard; open 40.9% not 8.8%.

## Closing insight
Two voters, two leaderboards: rule order no-brake, grpo, dpo, sft, base (no-brake above grpo +16.5, 9.5 to 24.6); Claude: dpo, sft, grpo, no-brake, base. dpo vs sft would need about 218 head-to-head battles (they had 20).

## Box: Reading a leaderboard rating.

## Summary, what is still open (lesson 9: training against a voter; BT as the reward model's loss).

## Advanced
Zermelo and the likelihood equations; separation and robin-base; anchors; Davidson (nu 11.8); Elo K; sandwich vs bootstrap; MT-Bench people vs GPT-4; per-pair fit check; full rule arena; best-of-N details; reproduction.

## Terms and symbols (where defined)
battle, vote, player, win rate (s1); strength s, Bradley-Terry, rating R, anchor, Zermelo iteration (s2); theta, logistic regression design row, sigmoid (s3); Elo, K, expected score E (s4); bootstrap, cluster, rank spread (s5); tie, Davidson (s6); covariate, style control, gamma, z (s7); selection effect, best-of-N, private variant (s8). Letters: s (a vote's result) and s_i (strength) kept apart: the vote result is written "result", the strength s_i.
