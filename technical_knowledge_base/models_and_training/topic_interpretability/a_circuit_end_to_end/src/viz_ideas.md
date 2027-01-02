# Visual ideas, lesson 8

Built (Reading tab), each chosen by what the concept is:
- f0 Opening: the prompt as tokens with the positions labelled (IO, S1, S1+1, S2, END) and each model's five most likely next tokens; GPT-2 small, magpie seed 0, magpie untrained. Static with a selector.
- f1 Circuit: GPT-2 small's 144 heads as a 12 x 12 grid coloured by class; Wang et al.'s circuit or ours; caption with F(C), F(M), random circuits.
- f2 Path patching: a 4-step stepper of the four runs for one sender (10.10) and the output as receiver; boxes for the parts, locked (dashed) when held at clean; the LD bars.
- f3 The four rounds: the 12 largest effects of each round as signed bars, the 5% bars marked, coloured by the class our rule gives.
- f4 The circuit (reference figure): class boxes at the positions where they act (S1+1, S2, END), arrows labelled with the input they enter (k, v, q); Wang et al.'s or ours.
- f5 Ablation types: three knock-outs (nothing kept, the circuit kept, the model minus 3 name movers) under zero, mean and resample, with per-draw dots.
- f6 Faithfulness: dot plot per draw of F for the whole model, three circuits, 50 random circuits, nothing kept.
- f7 Backup heads: before/after bars of each head's direct effect with the three name movers knocked out.
- f8 Completeness: scatter of F(C \ K) against F(M \ K) with the diagonal; random halves, classes, greedy sets, Wang et al.'s sets.
- f9 Minimality: each head's score, ours (with range) beside Wang et al.'s.
- f10 Automatic discovery: ROC of EAP's head ranking against Wang et al.'s 26, ACDC's thresholds as points.
- f11 magpie: the circuit diagram of f4 for each seed.

Not built (ideas for later): an ACDC stepper on magpie's small graph showing edges removed one receiver at a time; the attention patterns of a name mover on one prompt (Wang et al.'s Figure 3 style).
