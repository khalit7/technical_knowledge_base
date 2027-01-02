# Lesson 2 plan: Features as directions

Title: "Features as directions: is a fact written in the model's vectors, and does the model read it?" (sharpened from the course plan's "Features as directions: probes and their controls").
Page prefix `it2`. Written 2027-01-01 before any magpie run; result-dependent lines are questions until their run (PROGRESS, ~/kb_data/interp/l2/PROGRESS.md).

## Where it sits
- Lesson 0 (root): magpie, activations read with a hook, intervention, the control, known answers.
- Lesson 1: behaviour, representation and mechanism; faithful against plausible; every claim needs a control. It previewed a probe (trained against untrained) without teaching it.
- This lesson owns: linear probes, difference-in-means, control tasks, selectivity, random-label fitting, concept erasure as the first "is it used?" test. Lesson 5 owns patching; lesson 13 owns steering; lesson 3 owns superposition.
- Names on this page: magpie, untrained magpie, the wired model; people (Tobin Marrow ...), towns (Brellow ...), countries (Vesk, Oranth, Pellia, Durmond, Kessara, Tolvane, Marrun, Zeboa) are names of the invented world. Variables: x (one activation vector), y (a label), w (a direction), c (a class), b (a block number), K (number of classes, 8), d (width, 384). Said once in the opening.

## Opening
- Last lesson: an explanation is a claim at one of three levels; a representation claim says information is present at a place and can be read; only a control tells plausible from faithful.
- This lesson's puzzle on magpie: asked "Q: Which country does Tobin Marrow live in? A:", magpie answers (accuracy per half and rung: MEASURE). Before the question words are even read, at the name's last piece, is the country already written in magpie's 384 numbers? In which block? And if it is, does magpie read it from there?
- At the end: train a probe on any model's activations, say what its accuracy shows and what it does not, run the two controls that catch a probe that memorises, and test with erasure whether the model uses what the probe reads.
- This lesson's 6 core ideas: Feature; The linear representation hypothesis; Linear probe; Difference-in-means direction; Control task and selectivity; Decodable against used (concept erasure).

## Sections
1. **Feature: what would "country is written at the name" mean?** Def: a feature is a property of the input that the model represents in its activations, such that some fixed readout recovers it. Instance: the stream at "Marrow" (the name's last token) after block b: 384 numbers, the same for every question that follows (causal model). Visual: magpie stack, the read point, the vector (static). Wrong idea: every property of the input is a feature of the model (the model may drop it).
2. **The linear representation hypothesis: is a feature a direction?** Def: features are directions in activation space; a feature's value is the dot product of the activation with its direction. Instance: 2D view of held-out people's vectors on two directions (fit on other people), coloured by country, block selector; untrained magpie beside it. Plain words: reading = one dot product. Aside "Why linear?": what the next layer can read (attention and MLP inputs are linear maps of the normalised stream). Wrong idea: one neuron per country (directions need not be axes; lesson 3). Aside: Othello, wrong basis.
3. **Linear probe: can a straight line read the country?** Def: a linear classifier trained on frozen activations to predict a label. The loop in numbered steps (collect activations, split by person, fit, score on held-out people). Formula p(c|x) = softmax(W(x - mu) + b)_c; code that ran. Result: accuracy by block, 3 seeds, untrained magpie, chance 1/8 and majority 0.15. Check: predict untrained. At scale: Gurnee and Tegmark, Llama-2-70b place probes (R^2 0.911 linear, 0.926 MLP, Table 2) and their own caveat that decodable is not used.
4. **Difference-in-means direction: do we even need training?** Def: the mean activation of one class minus the mean of all. Instance: accuracy vs the probe, cosine between the two directions. At scale: Marks and Tegmark Table 2 (LLaMA-2-13B, cities: LR 0.13 vs MM 0.77 false-to-true NIE).
5. **Control task and selectivity: can a probe fit countries we made up?** Def: control task = each person gets a fixed random country; selectivity = real accuracy minus control accuracy, same probe, same split. Instance: random labels fit on training people (train accuracy) and fail on held-out people; on a frame split (same people, other sentences) the control is learnable; linear vs MLP; capacity slider; untrained magpie on a frame split. Slogan moment: fitting is not finding. Split by person as the control that makes memorising useless.
6. **Decodable against used: does magpie read what the probe reads?** Def: decodable = a probe recovers it; used = changing it changes the output. Concept erasure: project the probe's subspace out of the stream, rerun, measure the answer. Wired model first (known: previous-token subspace used, decoy not), then magpie: country answer with and without erasure, random subspace control, town answer as a side effect. Two-hop half: decodable at the name and answered? Slogan: "A probe shows what can be read, not what is used."

## Summary for later
Core sentence; formula of the probe and of DIM; table: method, what it shows, what it cannot, its control; new terms one line each. Still broken: 384 numbers hold 600 people, 48 towns, 8 countries, jobs, pets, years and the stories: how can so many features fit? Lesson 3.

## Advanced
A1 the full per-block, per-seed tables; A2 probe hyperparameters (L2 sweep); A3 per-frame results; A4 Hewitt and Liang's table; Alain and Bengio's monotonic finding; A5 Park's causal inner product; A6 iterated erasure (INLP) and what a second probe finds after one erasure; A7 Othello in full; A8 reproduction.

## Terms and symbols (where each is shown, named, defined)
Feature s1; activation / stream / block / name's last token (re-defined) s1; direction, dot product s2; linear representation hypothesis s2; probe, linear probe s3; held-out people, split by person s3; chance, majority baseline s3; W, mu, softmax s3; difference-in-means s4; cosine s4; random labels, control task, selectivity, frame split, MLP probe, capacity s5; decodable, used, erasure, projection, subspace, rank s6.
