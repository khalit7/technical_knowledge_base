# Lesson 8 plan: A circuit end to end: which heads pick the indirect object, and is anything left out?

Written 2027-01-02 before the HTML (numbers filled from src/l8/out/*.json after the runs; the plan of the runs is in
~/kb_data/interp/l8/PROGRESS.md).

## Where we are, and the question
- Lesson 7 explained one behaviour of two heads (previous-token and induction head), found by knowing what to look for.
  Lessons 5 and 6 gave the tools: patching (enough, needed; path patching) and attribution (one backward pass).
- This lesson: a behaviour that needs many heads in a real model. The indirect-object task: "When Mary and John went to the
  store, John gave a drink to" -> " Mary". GPT-2 small (OpenAI's 124M model, 12 blocks of 12 heads) does it; Wang et al. 2022
  published a circuit of 26 heads in 7 classes for it. magpie does it too (lesson 1 used the same task: "picks the name said once").
- The question: can we name every part that does it, show how the parts pass information to each other, and show that nothing
  important is left out? The known answer here is the paper's circuit (a published claim, not ground truth): we rebuild it with
  our own code and rules, and test it with the paper's own three criteria and with controls.
- At the end: run the path-patching chain, choose an ablation and say what it removes, measure faithfulness, find backup heads,
  test completeness and minimality, run EAP and ACDC and read their overlap with a hand circuit; and say what is and is not shown.

## Core ideas (8), in the subject's order (headings "Name: the plain question")
1. Circuit: which parts, connected how? (definition; the task, the logit difference, GPT-2's behaviour; the IOI algorithm in three steps as the hypothesis)
2. Path patching: which head talks to which? (method shown whole on one sender; then the chain: logits -> name movers; their queries -> S-inhibition; S-inhibition values at S2 -> duplicate-token and induction; induction keys at S1+1 -> previous-token; the circuit diagram = reference figure)
3. Zero, mean and resample ablation: what does "removed" replace a head with? (the ABC distribution; a chart: the same knock-outs three ways)
4. Faithfulness: does the circuit alone do the task? (F(C)/F(M); paper 87%; controls: the empty circuit, random circuits of 26 heads, the naive circuit)
5. Backup heads: what happens when the name movers are removed? (self-repair; before/after of every head's direct effect)
6. Completeness: does the rest of the model stand in for missing parts? (|F(C\K) - F(M\K)|: random K, classes, greedy; paper up to 3.09)
7. Minimality: is every head in the circuit needed? (the paper's K sets, reproduced)
8. Automatic circuit discovery: ACDC and edge attribution patching (edges; ACDC's loop shown on one receiver; EAP = lesson 6 on edges; node ROC against the paper's 26 heads; verification by real patching)
Then: does magpie have one? (same code, same rules, 3 seeds, discovered on half the prompts, tested on the other half; untrained control; EAP)
Summary for later; what is still open (lesson 9: a complete explanation).

## Per section (question / worked instance / plain statement / formula and code / tempting wrong idea / check / recap)
- 1: LD = logit(IO) - logit(S) at the last token; the prompt set (15 templates, BABA/ABBA, 99 names); GPT-2: mean LD, P(IO), share IO > S on
  10,000 prompts vs 3.56, 49%, 99.3%. Circuit = a set of (head, position) nodes; C(x) = the model with every node outside C knocked out.
  Wrong idea: "a circuit is the heads with big attention to the answer" (lesson 1: plausible is not faithful).
- 2: path patching = lesson 5's frozen-route patch with one sender and chosen receivers; Algorithm (4 runs); the chain with its
  numbers (draw A), our rule (5% of LD; the largest-effect rule for heads passing two tests); what our rules recover vs the paper.
  Code: path_patch_all in circ.py. Wrong idea: "a head's direct effect is its importance" (backup heads, section 5).
- 3: ABC prompts; zero (0), mean (ABC mean per template, per position), resample (the value on one ABC sentence); chart for the
  circuit's complement and for the three name movers. Wrong idea: "zero means off".
- 4: F(C)/F(M) on 5 held-out draws; random circuits; empty; naive circuit; our own circuit. Check: "is 87% good?".
- 5: name movers removed: LD from F to F'; which heads change (before/after bars). Hydra effect (at scale box).
- 6: the OR example (two serial circuits); random K, classes, greedy (Appendix M) on one draw, re-measured on another; the paper's four sets.
- 7: minimality scores with the paper's K sets (Figure 20) against theirs.
- 8: the edge graph (157 senders, 445 receivers, 32,491 edges); EAP score formula; ACDC loop; ROC AUC for both against the 26 heads;
  published: ACDC node AUC 0.880 (KL), EAP edge AUC 0.904; verification.
- magpie: classes per seed; faithfulness on half B; class knock-out vs random sets; untrained LD; EAP AUC against its own circuit.

## Terms and symbols (where each is defined)
GPT-2 small (opening); indirect object, subject (opening); IO, S1, S2, END, S1+1 (section 1, as position names, said once to be
variables); logit difference LD (section 1); circuit, node, knock out (1); F(M), F(C) (1, then 4); ABC prompts/distribution (2,
first use in path patching; defined there); sender, receiver (2); direct effect (2); name mover, negative name mover,
S-inhibition, duplicate-token, induction, previous-token heads (2); zero/mean/resample ablation (3); faithfulness (4);
backup name mover, self-repair (5); completeness, incompleteness score, K (6); minimality (7); edge, EAP, ACDC, tau, KL, ROC, AUC (8).
Names: magpie, GPT-2 small, the wired model; people in prompts (Mary, John) are names in examples; IO and S are roles (variables).

## Advanced
A1 per-draw and per-seed numbers; A2 each class's attention and copy scores vs published; A3 the greedy sets; A4 ACDC and EAP
details (thresholds, edge counts, time); A5 Greater-Than (Hanna et al.; ACDC's 68 of 32,000 edges); A6 negative name movers
and the paper's token/position signals; A7 MIB benchmark; A8 causal scrubbing (pointer only); A9 reproduction notes (names 99 not
100; places and objects 8 each; no start token; means per template from a separate ABC draw).
