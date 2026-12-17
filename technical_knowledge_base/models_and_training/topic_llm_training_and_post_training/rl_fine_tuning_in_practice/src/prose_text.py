"""prose_text.py: the sentences of the page built around measured numbers (called by prose.py).

Each sentence states what was measured, on what, and how sure it is; the numbers come from the data passed in. The
wording was written after reading the results (2026-12-17); if a rerun reverses a comparison, the sentence's claim
must be rewritten, so each claim that depends on a direction is guarded by an assert below.
"""

SENT_KEYS = ["BETA_RECAP", "BETA_SENTENCE", "BETA_WRONG", "BUYS_RECAP", "BUYS_SENTENCE", "BUYS_SURE", "COSTS_RECAP",
             "COSTS_SENTENCE", "FRAC_DETAIL", "FRAC_SENTENCE", "FROMSFT_KL_DETAIL", "FROMSFT_KL_SENTENCE", "FROMSFT_SENTENCE", "G_SENTENCE",
             "GUEST_DETAIL", "GUEST_HELD", "GUEST_SENTENCE", "GUEST_WHY", "HACK_SENTENCE", "KL_TWO_SENTENCE", "LONG_RECAP", "LONG_SENTENCE",
             "NOISE_SENTENCE", "START_SENTENCE", "SUM_BUYS", "SUM_ONE"]


def sentences(D, P, f, pc, a3, a3se, diff):
    E, R, X = D["evals"], D["runs"], D.get("extras", {})
    S = {}
    at200 = lambda key: [q for q in R["long"][key] if q[0] == 200][0][1]   # run long's first 200 steps are robin-grpo
    kla = lambda k: f(E[k]["kl_t1"]["per_answer"], 2)
    g = lambda k, m, d=2: f(E[k][m], d)
    gold_men = X["check"]["heldout"]["mentions"]

    # ---- section 2 and A5: partial credit
    assert abs(E["frac"]["all_three"] - E["long-s200"]["all_three"]) < 2.5 * X["diff_se"]["frac - long-s200"]["se"]
    S["FRAC_SENTENCE"] = (f"all three {a3se('frac')} with partial credit against {a3se('long-s200')} with all or nothing, a difference of "
                          f"{diff('frac', 'long-s200')} on the same requests: no measurable difference. (Each ± is one standard error over the "
                          f"200 held-out requests; for a difference, of the paired difference on the same requests. A difference within about two of them is noise.) On robin the partial reward "
                          f"changed nothing, likely because robin-dpo already passes most requests, so the all-or-nothing groups are rarely "
                          f"all failures (a reading, not tested here). Details: Advanced, A5.")
    fr = R["frac"]
    S["FRAC_DETAIL"] = (f"The partial-credit run's reward was the fraction of the three words used, so its training reward is not comparable "
                        f"with the all-or-nothing run's (it ended at {f(fr['last10']['reward'])} over the last 10 steps). On the held-out "
                        f"requests both are scored the same way: all three {a3se('frac')} against {a3se('long-s200')}, word use "
                        f"{g('frac', 'word_use', 3)} against {g('long-s200', 'word_use', 3)}, KL per answer {kla('frac')} against "
                        f"{kla('long-s200')} nats, repeated 3-grams {g('frac', 'repeats')} against {g('long-s200', 'repeats')}. "
                        f"A partial reward pays most where whole groups fail together; on robin, at a training pass rate near 0.8 from the "
                        f"first step, there were few such groups. Where the model starts far from the check (robin-sft at 0.361, or a hard "
                        f"maths set), the comparison could come out differently; it was not run here.")

    # ---- section 3: guest
    gu = D.get("guest")
    if gu:
        ev = gu["evals"]
        e0, e1 = ev[0], ev[-1]
        best = max(ev, key=lambda e: e["accuracy"])
        r0, r1 = gu["reward10"][0][1], gu["reward10"][-1][1]
        c0, c1 = gu["cut10"][0][1], gu["cut10"][-1][1]
        assert r1 - r0 > 0.1 and c0 - c1 > 0.08 and abs(e1["accuracy"] - e0["accuracy"]) < 0.06
        r3 = gu["reward10"][2][1]
        c3 = gu["cut10"][2][1]
        later = [c[1] for c in gu["cut10"][2:]]
        # cut-off answers score 0, so the pass rate among answers not cut off is reward / (1 - cut share)
        n0, n3 = r0 / (1 - c0), r3 / (1 - c3)
        cf = n0 * (1 - c3)                      # fewer cut-offs alone, at the early pass rate
        third = (cf - r0) / (r3 - r0)
        assert 0.25 < third < 0.42 and n3 - n0 > 0.08
        S["GUEST_SENTENCE"] = (f"Its training reward (answers sampled at temperature 1.0) rose from {f(r0)} over the first 10 steps to "
                               f"{f(r3)} over steps 21 to 30 and stayed near it ({f(r1)} over the last 10).")
        l0, l1 = gu["len10"][0][1], gu["len10"][-1][1]
        S["GUEST_WHY"] = (f"<b>Where the rise came from.</b> About a third from fewer answers being cut off, two thirds from more "
                          f"of the finished answers being right. Fewer training answers ran past the 512-token limit: {pc(c0)} over the "
                          f"first 10 steps, {pc(c3)} over steps 21 to 30, {pc(min(later), 0)} to {pc(max(later), 0)} in every later "
                          f"10-step block (mean length {f(l0, 0)} to {f(l1, 0)} tokens). Assume a "
                          f"cut-off answer scores 0 (it never reaches its box). The pass rate among answers not cut off (reward over share not cut off) rose "
                          f"from {f(n0, 4)} (steps 1 to 10) to {f(n3)} (steps 21 to 30). Fewer cut-offs alone give the later share not "
                          f"cut off times the early pass rate, {f(1 - c3)} × {f(n0, 4)} ≈ {f(cf)}: {f(round(cf, 3) - round(r0, 3))} above "
                          f"{f(r0)}, a third of the {f(round(r3, 3) - round(r0, 3))} rise to {f(r3)}.")
        S["GUEST_HELD"] = (f"<b>The held-out score</b>, a different measurement (300 test problems, one greedy answer each, always taking "
                           f"the likeliest token), moved much less: {pc(e0['accuracy'])} at step 0, {pc(e1['accuracy'])} at step "
                           f"{e1['step']}, about one standard error (2.9 points) higher. It peaked at {pc(best['accuracy'])} at step "
                           f"{best['step']}, about three standard errors above the start in one run, and did not stay there. Greedy "
                           f"answers were rarely cut off ({pc(e0['cut_off'], 0)}), so the cut-off third could not show there, and their "
                           f"length barely changed ({f(e0['length'], 0)} to {f(e1['length'], 0)} tokens): R1-Zero's long-reasoning "
                           f"curve (below) does not appear in 150 steps on a 0.5-billion-parameter model. A rising training reward is "
                           f"not yet a better model; the held-out measurement decides. Verdict: in 150 steps RL did not measurably help the guest "
                           f"on held-out problems.")
        assert 2.5 < (best['accuracy'] - e0['accuracy']) / 0.029 < 3.5
        S["GUEST_DETAIL"] = (f"<b>What it measured.</b> {gu['steps_run']} steps in {f(gu['wall_s'] / 60, 0)} minutes. Held-out accuracy by step: "
                             + ", ".join(f"{pc(e['accuracy'])} at {e['step']}" for e in ev)
                             + ". Held-out answers cut off by the 512-token limit: "
                             + ", ".join(f"{pc(e['cut_off'], 0)}" for e in ev)
                             + f". The KL from the starting model reached {f(gu['kl10'][-1][1], 4)} nats per token (mean of the last 10 "
                             f"steps); training answers cut off by the limit went from {pc(gu['cut10'][0][1], 0)} to {pc(gu['cut10'][-1][1], 0)}. "
                             f"One run, one seed, 300 test problems: a difference of a few points between two steps is within noise "
                             f"(the standard error of a rate near 50% over 300 problems is about 2.9 points).")

    # ---- section 4: group size
    assert E["g4"]["all_three"] < E["long-s200"]["all_three"]
    S["G_SENTENCE"] = (f"<b>Groups of 16 won.</b> With groups of 4, all three reached {a3se('g4')}; with groups of 16, {a3se('long-s200')}: a "
                       f"difference of {diff('g4', 'long-s200')} on the same requests, larger than the difference between two seeds of the "
                       f"same G = 16 run ({diff('seed1', 'long-s200')}). The small groups also moved robin less (KL {kla('g4')} nats per "
                       f"answer against {kla('long-s200')}): over the last 10 steps {f(R['g4']['last10']['groups_all_same'], 1)} of their 64 "
                       f"groups per step were all the same ({pc(R['g4']['last10']['groups_all_same'] / 64, 0)}), against "
                       f"{f(at200('same10'), 1)} of 16 ({pc(at200('same10') / 16, 0)}) for "
                       f"groups of 16 at the same point. Only groups of 4 and 16 were compared, one seed each; the reason offered here (fewer groups that teach, a noisier baseline) "
                       f"fits the numbers but was not isolated.")

    # ---- section 5: beta
    b1, b4, b16 = "beta0.01", "long-s200", "beta0.16"
    assert E[b1]["all_three"] > E[b4]["all_three"] > E[b16]["all_three"]
    assert E[b1]["kl_t1"]["per_answer"] > E[b4]["kl_t1"]["per_answer"] > E[b16]["kl_t1"]["per_answer"]
    S["BETA_SENTENCE"] = (f"<b>A smaller β bought score with distance.</b> KL reached per answer: {kla(b1)} nats at β = 0.01, {kla(b4)} at 0.04, {kla(b16)} at 0.16; all three "
                          f"{a3se(b1)}, {a3se(b4)} and {a3se(b16)}. Against robin-grpo, β = 0.01 gained {diff(b1, b4)} for three times the "
                          f"distance, and β = 0.16 lost {diff(b16, b4).lstrip('−')} for about a quarter of it. The distance shows in what the check does "
                          f"not see: at β = 0.01 answers repeat more ({g(b1, 'repeats')} repeated 3-grams (three-word sequences that recur within an answer) against {g(b4, 'repeats')}) and "
                          f"use the requested words more often ({g(b1, 'mentions', 1)} times per answer against {g(b4, 'mentions', 1)}; the gold "
                          f"stories {f(gold_men, 1)}), while the story-words loss (lesson 8's forgetting measure, section 8) barely moved ({g(b1, 'story_words_loss', 3)}, "
                          f"{g(b4, 'story_words_loss', 3)}, {g(b16, 'story_words_loss', 3)}).")
    S["BETA_RECAP"] = (f"on robin, β = 0.01 bought {f(E[b1]['all_three'] - E[b4]['all_three'])} more on the check for three times the KL, "
                       f"with more repeats and more uses of the words.")
    S["BETA_WRONG"] = (f"raising β from 0.04 to 0.16 cut the KL per answer from {kla(b4)} to {kla(b16)} nats and the held-out score from "
                       f"{f(E[b4]['all_three'])} to {f(E[b16]['all_three'])}. The charge is small because the run stays close; it is what keeps "
                       f"it close.")
    _part = E['long-s200']['kl_t1_from_sft']['per_answer'] - E['long-s200']['kl_t1']['per_answer']
    assert 1.8 < _part / E['robin-dpo']['kl_t1_from_sft']['per_answer'] < 2.2
    S["FROMSFT_KL_SENTENCE"] = (f"Each stage's anchor limits only that stage's move: robin-grpo sits "
                                f"{f(E['long-s200']['kl_t1_from_sft']['per_answer'], 2)} nats per answer from robin-sft, {kla('long-s200')} "
                                f"of it from this stage.")
    S["FROMSFT_KL_DETAIL"] = (f"robin-dpo alone is {f(E['robin-dpo']['kl_t1_from_sft']['per_answer'], 2)} "
                              f"from robin-sft, on its own answers. On robin-grpo's answers the log-ratios add, "
                              f"{f(E['long-s200']['kl_t1_from_sft']['per_answer'], 2)} = {kla('long-s200')} + {f(_part, 2)}, but the "
                              f"{f(_part, 2)} is robin-dpo's log-ratio to robin-sft averaged over another model's answers, not a KL, "
                              f"so nothing makes it equal {f(E['robin-dpo']['kl_t1_from_sft']['per_answer'], 2)}. It is about twice as "
                              f"large, likely because robin-grpo writes further in the direction DPO moved ({g('long-s200', 'mentions', 1)} "
                              f"word uses per answer against robin-dpo's {g('robin-dpo', 'mentions', 1)}); not tested.")

    # ---- section 6: the 400-step run
    L = R["long"]
    S["LONG_SENTENCE"] = (f"the held-out score stopped rising after about step 150: "
                          + ", ".join(f"{f(v)} at step {s}" for s, v in D["curves"]["long"] if s >= 150)
                          + f" (the highest, {f(max(v for s_, v in D['curves']['long'] if s_ >= 150))}, is the best of six checkpoints, "
                          f"picked after the fact, and step 400 fell back). Step 400 against step 200: {diff('long', 'long-s200')}, nothing measurable, while the KL per answer kept "
                          f"growing ({kla('long-s200')} to {kla('long')} nats) and the share of held-out answers ending by themselves fell "
                          f"({pc(E['long-s200']['ended'])} to {pc(E['long']['ended'])}). The second 51,200 answers bought distance, not "
                          f"score: past the plateau, more rollouts are a cost.")
    S["LONG_RECAP"] = "bought nothing more after step 200, only distance."

    # ---- section 7: what RL buys
    assert E["long-s200"]["all_three"] > E["dpo2"]["all_three"] > E["rft"]["all_three"]
    rl4 = E.get("rft_lr1e-4")
    rft_hi = (f" At ten times the rate (10<sup>−4</sup>), the same RFT reached {a3se('rft_lr1e-4')}" +
              (f", {diff('rft_lr1e-4', 'long-s200').lstrip('−')} below GRPO." if rl4["all_three"] < E["long-s200"]["all_three"] else f".")) if rl4 else ""
    S["BUYS_SENTENCE"] = (f"<b>GRPO did most with as many answers, at the learning rates tried.</b> On the held-out requests: GRPO {a3se('long-s200')}; two more DPO rounds "
                          f"{a3se('dpo2')} (GRPO ahead by {diff('dpo2', 'long-s200').lstrip('−')}); RFT {a3se('rft')}, no change from "
                          f"robin-dpo's {f(E['robin-dpo']['all_three'])}. RFT ran with GRPO's optimiser and rate, so that only the loss differs; the same rate moved it far less "
                          f"({kla('rft')} nats per answer against {kla('long-s200')}), so a ten-times rate was also tried.{rft_hi} RFT was not tuned further: 3 × 10<sup>−4</sup>, lesson 8's SFT rate and thirty times GRPO's, "
                          f"was never tried, so the gap to RFT is an upper bound. The DPO rounds "
                          f"moved robin further than GRPO did ({kla('dpo2')} nats per answer against {kla('long-s200')}) but partly towards "
                          f"something else: their judge breaks ties by repeats, and their answers got shorter ({g('dpo2', 'answer_tokens', 0)} "
                          f"tokens) with far fewer repeats ({g('dpo2', 'repeats')}), at the highest story-words loss of any model here "
                          f"({g('dpo2', 'story_words_loss', 3)}).")
    S["FROMSFT_SENTENCE"] = (f"it reached {a3se('from_sft')} (lesson 0's extra test, GRPO from robin-sft; lesson 0's main RL stage, 0.956, is this lesson's GRPO from robin-dpo), well above robin-sft's "
                             f"{f(E['robin-sft']['all_three'])} and robin-dpo's {f(E['robin-dpo']['all_three'])}, but below DPO then GRPO "
                             f"({diff('from_sft', 'long-s200')}), with more repeats ({g('from_sft', 'repeats')} against "
                             f"{g('long-s200', 'repeats')}). The course's order, preference tuning then RL, did better here; the comparison is "
                             f"not at matched cost, since the DPO stage used its own pairs.")
    S["BUYS_SURE"] = (f"Each number is one run on one seed, scored on 800 answers to 200 requests; ± is one standard error over requests "
                      f"(a bootstrap), and differences are paired on the same requests and seeds. Two seeds of the GRPO run differ by "
                      f"{diff('seed1', 'long-s200')}, so the gaps to DPO and RFT are many times the run-to-run noise. What is less sure is "
                      f"what the gaps mean. RFT was under-tuned: it ran at GRPO's rate, 1/30 of lesson 8's SFT rate, and at ten times it "
                      f"scored higher ({diff('rft_lr1e-4', 'rft')}, about two standard errors); 3 × 10<sup>−4</sup> was never tried, so its gap to GRPO, {diff('rft_lr1e-4', 'long-s200').lstrip('−')} "
                      f"at best, is an upper bound. DPO ran with lesson 10's judge, which prefers fewer repeats as well as the words, so it optimises a slightly "
                      f"different target. And all of this is one task with an exact, cheap check on a 27-million-weight model.")
    S["BUYS_RECAP"] = (f"with about 51,200 answers each, all starting from robin-dpo, GRPO reached {f(E['long-s200']['all_three'])}, two more DPO rounds "
                       f"{f(E['dpo2']['all_three'])}, and RFT {f(E['rft']['all_three'])} at GRPO's rate, {f(E['rft_lr1e-4']['all_three'])} at ten "
                       f"times it (higher at the larger rate, so its gap is an upper bound); RL after DPO beat RL straight "
                       f"after SFT.")
    S["SUM_BUYS"] = (f"on robin, with 51,200 answers each, GRPO {f(E['long-s200']['all_three'])}, two more DPO rounds "
                     f"{f(E['dpo2']['all_three'])}, RFT {f(E['rft']['all_three'])} (at ten times the rate, {f(E['rft_lr1e-4']['all_three'])}, higher at the larger rate: an upper bound on the gap).")

    # ---- section 8: costs
    sft, dpo, grpo = "robin-sft", "robin-dpo", "long-s200"
    assert E[grpo]["mentions"] > E[dpo]["mentions"] and E[grpo]["repeats"] > E[dpo]["repeats"]
    S["COSTS_SENTENCE"] = (f"From robin-dpo to robin-grpo, on the held-out answers at temperature 0.8: uses of the requested words per answer {g(dpo, 'mentions', 1)} to "
                           f"{g(grpo, 'mentions', 1)} (gold stories {f(gold_men, 1)}); repeated 3-grams {g(dpo, 'repeats')} to "
                           f"{g(grpo, 'repeats')}; answer length {g(dpo, 'answer_tokens', 1)} to {g(grpo, 'answer_tokens', 1)} tokens; "
                           f"answers ending by themselves {pc(E[dpo]['ended'])} to {pc(E[grpo]['ended'])}; story-words loss "
                           f"{g(dpo, 'story_words_loss', 3)} to {g(grpo, 'story_words_loss', 3)} (robin-sft {g(sft, 'story_words_loss', 3)}, "
                           f"robin-base 1.325). Forgetting barely moved: the RL stage added {f(E[grpo]['story_words_loss'] - E[dpo]['story_words_loss'], 4)} "
                           f"nats ({f(E[dpo]['story_words_loss'], 4)} to {f(E[grpo]['story_words_loss'], 4)} unrounded), about 1/{round(0.107 / (E[grpo]['story_words_loss'] - E[dpo]['story_words_loss']))} of what SFT cost (lesson 8: 0.107). robin moved {kla(grpo)} nats per answer yet forgot almost nothing, "
                           f"likely because the move is on its own answers to requests and forgetting is measured on plain stories, another "
                           f"kind of text (a reading, not tested). What moved is how the answers pass: they say the words more often "
                           f"and repeat themselves more, and both grow as the anchor weakens (β = 0.01: {g('beta0.01', 'mentions', 1)} uses, "
                           f"{g('beta0.01', 'repeats')} repeats).")
    bent_counts = X.get("bent_counts")
    S["HACK_SENTENCE"] = ("Saying a requested word more often is a cheap way to make sure it is there, and the grammar bends to fit it in. "
                          "The first held-out request (<code>marry, mustache, glad</code>; its first answer at seed 0, picked by position alone) "
                          "shows the second: robin-dpo's story has Jane who \"wanted to marry him\"; robin-grpo's has Tom say \"I marry you, thinking "
                          "you look very good\", the word put in where the sentence does not want it. "
                          f"It shows the forced word, not the count: this answer uses the words {X['bent']['robin-grpo_uses']} times, robin-dpo's "
                          f"{X['bent']['robin-dpo_uses']}, against the trend. One answer is a reading; the counts above are the measurement.")
    S["START_SENTENCE"] = (f"With β = 0.04 these changes stay modest: robin-grpo's answers are still stories, and its uses of the words are "
                           f"{f(E[grpo]['mentions'] / gold_men, 1)} times the gold stories', not ten times.")
    S["COSTS_RECAP"] = (f"the check never looks at the story, and the run found the cheap route to passing it: more uses of the words, more "
                        f"repeats, a little more length, bent grammar where a word is forced in; forgetting, by lesson 8's measure, barely "
                        f"moved.")

    # ---- Advanced
    S["KL_TWO_SENTENCE"] = (f"They agree. At the end of robin-grpo's run the logged k3 was {f(at200('kl10'), 4)} nats per token (mean "
                            f"of steps 191 to 200, on the training answers); k1 on fresh held-out answers from the saved step-200 weights "
                            f"was {f(E['long-s200']['kl_t1']['per_token'], 4)} per token, {kla('long-s200')} per answer. For β = 0.01: "
                            f"{f(R['beta0.01']['last10']['kl'], 4)} and {f(E['beta0.01']['kl_t1']['per_token'], 4)}; for β = 0.16: "
                            f"{f(R['beta0.16']['last10']['kl'], 4)} and {f(E['beta0.16']['kl_t1']['per_token'], 4)}. The per-answer figure is "
                            f"the one to quote when comparing stages, because answers differ in length.")
    S["NOISE_SENTENCE"] = (f"The same run with a different seed (seed 1: different requests drawn, different answers sampled) reached "
                           f"{a3se('seed1')} against {a3se('long-s200')}, a difference of {diff('seed1', 'long-s200')}; KL per answer "
                           f"{kla('seed1')} against {kla('long-s200')}. Differences between runs smaller than about 0.015 on all three are "
                           f"not evidence on their own.")
    S["SUM_ONE"] = (f"on robin it raised the held-out all-three score from {f(E[dpo]['all_three'])} to {f(E[grpo]['all_three'])} in 200 steps "
                    f"(51,200 answers, about {P['RUN_MIN']} minutes on one GPU), more than RFT (at the rates tried) or two more DPO rounds with about as many "
                    f"answers, at the price of answers that say the words more often and repeat themselves more.")
    return S


def sumtab(D, P):
    E = D["evals"]
    f = lambda v: f"{v:.3f}"
    return [
        ["Reward", f"the word check: 1 if all three words are used; partial credit (fraction used) {f(E['frac']['all_three'])}, all or nothing {f(E['long-s200']['all_three'])}",
         "Tulu 3: 10 if a verifier accepts, PPO; R1-Zero: correctness and format"],
        ["Group size", f"G = 4 (64 requests) {f(E['g4']['all_three'])}; G = 16 (16 requests) {f(E['long-s200']['all_three'])}; 256 answers a step", "R1-Zero: 16 answers, 32 questions a step"],
        ["β", f"0.01: {f(E['beta0.01']['all_three'])} (KL {E['beta0.01']['kl_t1']['per_answer']:.2f} nats per answer); 0.04: {f(E['long-s200']['all_three'])} ({E['long-s200']['kl_t1']['per_answer']:.2f}); 0.16: {f(E['beta0.16']['all_three'])} ({E['beta0.16']['kl_t1']['per_answer']:.2f})",
         "DeepSeekMath 0.04; R1 0.001; DAPO and Dr. GRPO none"],
        ["Budget", f"200 steps, 51,200 answers, {P['RUN_MIN']} minutes, {P['SAMPLE_SHARE']} writing; 400 steps {f(E['long']['all_three'])}",
         "R1: 10,400 steps; 147,000 H800 GPU-hours for post-training"],
        ["Against SFT and DPO", f"about 51,200 answers each, from robin-dpo: RFT {f(E['rft']['all_three'])} (10x rate {f(E['rft_lr1e-4']['all_three'])}, higher, so an upper bound), two DPO rounds {f(E['dpo2']['all_three'])}, GRPO {f(E['long-s200']['all_three'])}; GRPO from robin-sft {f(E['from_sft']['all_three'])}",
         "Tulu 3: SFT, DPO, then RLVR on 29,946 prompts"],
        ["Costs", f"uses of the words {E['robin-dpo']['mentions']:.1f} to {E['long-s200']['mentions']:.1f}, repeats {E['robin-dpo']['repeats']:.2f} to {E['long-s200']['repeats']:.2f}, story-words loss {E['robin-dpo']['story_words_loss']:.3f} to {E['long-s200']['story_words_loss']:.3f}",
         "R1-Zero: language mixing; R1 added a language-consistency reward"],
    ]
