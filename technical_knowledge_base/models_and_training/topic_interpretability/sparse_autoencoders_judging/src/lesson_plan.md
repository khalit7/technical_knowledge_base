# Lesson 11 plan: Sparse autoencoders II: is a latent's label true, and when do neurons or probes do as well?

Written 2027-01-02 before the HTML, after the plan of runs (~/kb_data/interp/l11/PROGRESS.md). Numbers: `src/l11/out/*.json`
through `make_l11_data.py` (every `@@key@@`).

## Where we are, and the problem
Lesson 10 trained sparse autoencoders on magpie's residual stream after block 3. The main one (TopK, k = 32, 3,072 latents)
explains 0.88 to 0.89 of the variance, yet no latent is a town or a country by the known-answer check, where a linear probe
finds 15 to 17 towns. So what are its latents? The field reads them: a dashboard per latent, a label written by a language
model, a score for the label. Puzzle: the best latent for the country Vesk (by the known answers) is, read by hand, a latent of
bracket lists; the best latent for "any town" looks like "town names". Is a label like that true, and how would we know? And
even if it is, does the dictionary let us do anything a probe or a neuron could not?

## The 7 core ideas (headings, in this order)
1. Feature dashboard: what does one latent respond to?
2. Automatic interpretation: can a language model write the label?
3. Detection scoring: does the label predict where the latent fires?
   (then the known-answer check of the labels, and untrained magpie's autoencoder as the control)
4. Feature splitting: what happens to a latent when the dictionary grows?
5. Feature absorption: when does a general latent go silent?
6. Evaluating an autoencoder: which scores tell a trained model from an untrained one?
7. Baselines: do latents read a concept better than a probe, a difference of means or neurons?

## Per section (question, worked instance, idea, control, wrong idea, check, recap)
- Opening: prompt "... resides in the town of Wimden." / "Poskden is located in Vesk."; the three dashboards' latents named;
  what the reader can do at the end; core ideas list; names vs variables; verdict rule (paired); You need: lessons 10, 2, 3, 1.
- 1 Dashboard: define; the three cards (frequency, spectrum, top contexts, logit effect with its caveat: skips blocks 4-6);
  reading by hand: the Vesk latent is a bracket-list latent with a spelling piece; the any-town latent; the random one.
  Wrong idea: top examples are the latent. Control: the known-answer precision and recall printed on the card.
- 2 Automatic interpretation: the labeller prompt printed; 20 examples (10 top, 10 random); which latents (150 random +
  concept latents); three labels shown. Wrong idea: the labeller is a judge (it is, and the evaluation course owns its biases).
- 3 Detection: the scorer prompt; 10 + 10 held-out windows; score = accuracy; distribution; shuffled-label control;
  the known-answer check (claim rules, F1 >= 0.5); untrained magpie's autoencoder (Heap et al.): paired verdict.
- 4 Splitting: the ladder 384 to 12,288 (trained: lesson 10's; untrained: ours); the any-country latent and its tree;
  countries with own latent by size; untrained control.
- 5 Absorption: parent recall with and without a child; absorbed share; Chanin's example in the aside; Matryoshka in Advanced.
- 6 Evaluating: one table, trained against untrained, per measure: variance explained, loss recovered (lesson 10), median
  detection, labels right by truth, own latents, sparse-probing accuracy. Which measures separate.
- 7 Baselines: the task (country of a written town, held out by town), readers (probe, difference in means, k latents, k
  neurons), accuracy by training size, untrained control. Verdicts by size.
- Summary for later: You can now; the one sentence; table of the 7 ideas with runs; other words; what is still open
  (lesson 12 transcoders; lesson 13 steering).

## At scale boxes
Dashboards: Templeton et al. 2024 (Golden Gate Bridge feature 34M/31164353; 65% variance) and Neuronpedia. Autointerp:
Bills et al. 2023 (307,200 GPT-2 XL neurons, over 1,000 scoring 0.8), Paulo et al. 2024 (Llama 3.1 70B explainer, detection,
fuzzing). Splitting: Bricken et al. 2023 (base64 into three). Absorption: Chanin et al. (first letter; every SAE tested).
Evaluating: SAEBench (eight metrics, 200+ SAEs; proxies do not predict practical use). Baselines: Kantamneni et al. 2025
(SAE probes do not beat baselines in four regimes), AxBench (difference in means best for detection; prompting beats
representation steering). The 2026 turn (Anthropic's priorities update of 2026-12-03, verified at source): Advanced.

## Advanced
A1 Simulation scoring (Bills et al.) and why we used detection; Paulo's other scores. A2 Our prompts and settings, and
labeller limits (7B, greedy, one example per prompt). A3 Chanin's absorption metric against ours. A4 Matryoshka autoencoders.
A5 SAEBench's eight metrics. A6 Kantamneni's four regimes and AxBench. A7 The 2026 turn to native components, with the
two article pages linked.

## Terms and symbols (where defined)
dashboard (s1), frequency, activation spectrum, top contexts, direct logit effect (s1); label, labeller, automatic
interpretation (s2); detection score, scorer, held-out windows, shuffled labels (s3); claim, right by truth (s3); feature
splitting, ladder, expansion factor (s4; from lesson 10); feature absorption, parent, child (s5); sparse probing (s6/s7);
difference in means (lesson 2, re-defined s7); neuron (block 3 MLP, s7); precision, recall, F1, mention (lesson 10, re-defined
in the opening).
