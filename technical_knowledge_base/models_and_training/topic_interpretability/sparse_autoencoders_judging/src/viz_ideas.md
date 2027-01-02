# Lesson 11 visuals (chosen 2027-01-02)
- f1 Feature dashboard: one card per latent (three buttons): spectrum with the valley, top activations with marked tokens, logit effect, precision and recall against known concepts. A static card the reader switches; no animation (nothing changes over time).
- f2 Labels: a table of 10 labels with detection, trained against untrained (toggle): the point is that both read as fluent.
- f3 Detection: histogram own against shuffled labels (toggle trained/untrained), and the scatter of claims: detection (x) against F1 of the claim (y), the key picture "high detection, false label".
- f4 Splitting: countries with an own latent (or distinct best latents) against dictionary size, four series (two mixes, trained and untrained), one line per seed; and the any-country latent's chain as a small tree.
- f5 Absorption: the parent's recall with and without a child, bars per case.
- f6 Evaluating: a table, trained against untrained, with the verdict per measure.
- f7 Baselines: accuracy against training sentences per town (log x), readers as lines with seed range bars; toggle new wordings / new towns.
