# Visuals: built and rejected

Scored as `visuals/choosing.md` says. The page's question: what evidence a given scaling-law conclusion needs, beyond a good fit. The article's figures are CC BY-NC-ND 4.0 (no adaptations), so every figure is redrawn as SVG from numbers the article prints; none is read off a curve.

## Built
| Figure | Kind | Why it earns its place |
|---|---|---|
| `st-hero`: fit RMSE against prediction error at 1e23 FLOPs, five fits (Case 3 table) | static dumbbell on one log axis | The thesis in one picture: residual size and extrapolation error are not ordered the same way; the four-budget Delphi fit has the smallest residual and 205 times that as its error. The article prints this as a table and a smaller panel. |
| `st-id`: two coefficient sets at 1e21 FLOPs that coincide at 20 tokens per parameter | static curves, recomputed from the printed coefficients | Identifiability made visible: identical residuals, minima 2.5 times apart. Defaults reproduce the article's 91B and 36B independently. |
| `st-de`: the design-effect toy, false-positive rate of a naive test against checkpoints per run, with a simulation button | widget (two sliders, exact curve, seeded Monte Carlo on click) | The live ingredient. It turns "1,000 measurements worth 40" into the placebo mechanism of Case 1: the reader sees the false-positive rate climb with m and saturate, while the run-level test stays at 5%. Defaults at m 50, rho 0.5 reproduce the article's 39, 5x and 30% independently. Opens at m = 1 so the check question's answer is not on screen. |
| `st-mv`: two formulas that agree over the runs and differ at the target | static curves, recomputed | Model validity in the article's own example; 0.54% and 2.25 against 2.02 reproduce. |
| `st-c1`: placebo rejection rates, Gemstones and simulated | grouped bars from the printed labels of Figure 7 | The headline result with its two controls (corrected F-test, wild cluster bootstrap). |
| `st-c2`: predicted against observed loss reduction, four budgets | grouped bars, Appendix C table | The cheap follow-up run that would have exposed developer 2's law; the article puts it only in a table. |
| `st-c3`: coverage of error bands by extrapolation distance | horizontal bars, Figure 13 counts | The one positive check of Case 3 and its limit (95%, 73%, 11%). |
| `st-c4`: wrong picks on C4 by size, three procedures | grouped bars, Appendix E table | Shows the "four times" with the alternative formula beside it, which the main figure omits. |

## Rejected
| Idea | Score | Why not |
|---|---|---|
| Refit the Chinchilla formula on held-out budgets in the browser | 10, build cost high, inputs missing | The post releases no per-run losses; the Delphi data is public but fetching it is outside a self-contained page, and a refit from transcribed table numbers would only replay the printed result. |
| Redraw Figure 9 (recommended tokens per parameter per budget) | 7 | Its values are not printed; reading them off the curve is not allowed. The text's ranges (0.5 to 7.4 recommended against 15 to 28 trained) carry it. |
| The Pile and accuracy panels of Figure 14 | 6 | No printed values; the Welch-restricted table in the closed block gives all twelve settings instead. |
| The motivating example's five ranges (Figure 2) as a chart | 5 | Three of five ranges are given only roughly (about 1%); a sentence says it as precisely as the article does. |
| A selector over the Part III table (pick a conclusion, see the checks) | 4 | Three rows; a table reads faster than a widget. |
| An animation of the bootstrap resampling | 3 | The point is which question a statistic answers, not how resampling moves; motion would decorate. |
