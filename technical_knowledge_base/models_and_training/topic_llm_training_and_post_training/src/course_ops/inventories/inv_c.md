# Inventory C: Alignment (SFT, RLHF, DPO family, RLVR) and Reward Hacking

Read-only inventory, 2026-12-16. Folders under `technical_knowledge_base/models_and_training/topic_llm_training_and_post_training/`.

## Page 1: `alignment_sft_rlhf_dpo_rlvr` (Alignment: SFT, RLHF, DPO Family, RLVR)

### 1. What it teaches, in order
Reading tab (33 min core plus 4 closed; 216 to 229 ledger units):
0. **The idea.** Post-training narrows the signal: imitate, then prefer, then pass a checker. It has a hero (Tulu 3 8B stage by stage), a ten-term glossary and the **stage table** (what the gradient rewards, data, models in memory, on- or off-policy).
1. **SFT and the loss mask**: assistant-only loss, label −100, instruction modelling, prompt-loss weight, TRL `assistant_only_loss`. LIMA and the superficial alignment hypothesis, the chat template as part of the model. Widget: the loss-mask chips on a real Tulu 3 conversation tokenised with the real tokenizer.
2. **Batching**: padding, best-fit-decreasing packing, cross-document attention leak, position-id restart with varlen FlashAttention, **sum against mean loss reduction**. 3D stage `stg-pack` uses eight real Tulu 3 rows.
3. **Reward models**: rankings become K(K−1)/2 pairs, **Bradley-Terry**, the RM as the SFT model with a scalar head, the labeller-agreement ceiling, **RLAIF**, **Constitutional AI**. 3D `stg-rm` shows a BT fit of A>B>C>D over 200 steps.
4. **RL against a reward**: **PPO with a critic against GRPO** with a group baseline, models in memory. 3D `stg-rl`.
5. **DPO and its family**: the closed-form derivation, the gradient, β. One pair through eight losses (3D `stg-pr`), the push against the margin for six losses (2D `RD.anim`), and the family table (DPO, IPO, cDPO, KTO, ORPO, SimPO, length-normalised DPO, PLC-DPO). Also β units, likelihood displacement and Llama 3's guards.
6. **Online against offline**: Xu et al., Tang et al., Tajwar et al., iterative DPO, OAIF, Tulu 3 compute.
7. **RLVR**: Tulu 3's definition, the verifier, R1-Zero, R1, Qwen3, Olmo 3 RL-Zero, pass@1 against pass@k. 3D `stg-rv` shows 8 answers, rewards of 10 or 0, and a group with no spread.
8. **How recipes combine stages**: Tulu 3, Llama 3.1, DeepSeek-R1, Qwen3, Olmo 3 Think, drawn as stage strips.

The **Method family tree** tab places 33 methods by first arXiv date in signal lanes, each with its successors. **Further reading** has 8 resources and 11 paper pages.

Local runs:
- `mk_lengths.py` needs the network: it samples 1,000 Tulu 3 SFT rows and tokenises them.
- `recompute.py` produces the SFT statistics, the BT fit, the pair toy (400 steps of gradient descent), the stage numbers and `derived.json`.
- `mk_lfx_data.py` copies the 4,000-step toy outcomes from the DPO paper page.
- `fill.py` writes the numbers into the prose.
- Checks: `check_stages.mjs` and `check_pair.mjs`.

### 2. Knowledge units that must survive
- **SFT**:
  - Llama 3's loss-masking quote and open-instruct's −100.
  - Shi et al. 2024: instruction modelling over 21 benchmarks.
  - Huerta-Enochian and Ko: prompt-loss weight 0.01 to 0.5.
  - TRL's default.
  - LIMA: 65B, 1,000 examples, 43%.
  - Anthropic 2026 prefill misalignment: 1.3% against 0.6%, with 3% of tokens filtered.
  - Tulu 3 SFT: 939,344 prompts, 2 epochs, learning rate 5e-6, batch 128, length 4,096. The template result 51.6 to 53.0.
  - InstructGPT: about 13k SFT prompts, 16 epochs despite overfitting after 1.
  - NeoHorse-1 (closed block).
- **Batching**:
  - Tulu 3 sample statistics (median, mean, share over 4,096, padding share at 8 and 16, packed fill, leak share).
  - HF `DataCollatorWithFlattening`: 2x throughput, 20% less memory.
  - Krell et al.: 50% padding. Zhao et al., Llama 3 §3.2, TRL "wrapped".
  - Tulu 3 §4.3.2 sum reduction, with ">5 points AlpacaEval".
  - The 10th/90th-percentile weight ratio.
- **Reward model**:
  - InstructGPT: K = 4 to 9, all pairs in one batch element, 6B RM, agreement 72.6 ± 1.5, 72.4 ± 0.4 and 69.6 ± 0.9.
  - Lee et al. RLAIF: 71/73, 63/64, 88/76.
  - Tulu 3's GPT-4o judge aspects; Llama 3's human pairs.
  - CAI: 16 principles. Correction: 57% of the preference model's data was model-labelled, and helpfulness labels stayed human. The 2026 constitution.
- **RL**:
  - Four models against three; GRPO's advantage formula.
  - Dr. GRPO, DAPO, GSPO and CISPO in one line each (closed block).
- **DPO**:
  - The derivation (Eq. 5 and 7) and the gradient weight.
  - β 0.1. TL;DR 61% against 57%, about 1 standard error apart.
  - Every hyperparameter default of the eight losses.
  - Pair-toy numbers: log-probabilities −3.36 and −5.38, cDPO stops at ln 9, IPO at 5 nats.
  - Push-curve facts:
    - Unlikelihood: 0.3% grammatical.
    - DPO: 75% at 5 nats; KL 2.06 to 7.47.
    - IPO: KL 1.26 to 1.52.
    - cDPO: about 22 nats.
    - SimPO: 0.2%.
  - Family table: dates, numbers and labs. PLC-DPO 60.5 against 55.5 over 57 settings.
  - Razin et al.: 74.4% to 33.4%.
  - Llama 3: masked header and termination tokens, NLL weight 0.2.
  - TRL loss types.
- **Online against offline**:
  - Xu: CodeContests 16.4 to 22.4.
  - Xiong: 24.17% LC.
  - OAIF: 63.7/28.6/7.7.
  - Tulu 3: PPO 28 h on 2 nodes against DPO 4 h on 1 node, 14x node-hours.
- **RLVR**:
  - Tulu 3: reward 10/0, PPO, 29,946 prompts.
  - R1-Zero: 15.6 to 77.9 (71.0 in v1). R1's cold start.
  - Qwen3: 3,995 pairs, 70.1 to 85.1 in 170 steps.
  - Olmo 3's decontaminated RL-Zero.
  - AlphaCode correction.
- **Recipes**:
  - Llama 3: 10 to 30 samples, six rounds.
  - R1: 804,745 SFT examples.
  - Olmo 3: 2,253,916 SFT, 200,000 DPO, 104,869 RLVR.
  - Qwen3: four stages.

### 3. How it fails a from-zero reader
- "You need the cross-entropy loss and a causal mask **(assumed)**" is not linked, and the reader is sent to Policy gradients for sections 4 and 7.
- The glossary defines "KL penalty ... β KL(π ‖ πref)" and "Implicit reward ... β log π/πref" before KL, log-ratio or DPO have been met. The stage table then uses "critic", "GRPO" and "KL" as row facts.
- Section 2 needs micro-batch, gradient accumulation, "FlashAttention's variable-length mode" and "position ids", none of them defined. Its main point (sum against mean) arrives as the sixth and seventh steps of a 3D stage.
- Section 4 says "take a clipped policy-gradient step with a KL penalty to the reference ... (GAE, derived on RL for LLMs)". The whole RL machinery is compressed into one paragraph.
- Section 5 jumps from "has a closed-form optimum ... / Z(x)" to the prompt term cancelling, with no intuition for the partition function. "Nats" is never defined.
- There is no running world. The examples change from section to section: the Tulu 3 conversation for SFT, Tulu 3 rows for packing, A>B>C>D for the reward model, and the pens question only in sections 5 and 7. **The pens question is the natural seed of a running world** for the whole course.

### 4. Correctness worries
- **Stale links after the RL course rebuild.** "derived on RL for LLMs, sections 3 and 7, with PPO's GAE and clipping in section 2", "the RL for LLMs Verifier gallery tab" and "sections 9, 4, 11 and 7 ... section 12" all point to the old numbering. That material now lives in Advanced A2, A3, A5, A7, A9, A11 and A12, and the Verifier gallery tab no longer exists. The quoted times "(45 min)" for RL for LLMs and "(25 min)" for Topic: rl are stale.
- **The stage table's RLVR row** reads "Policy, reference (often), no RM". This omits the critic for PPO-based RLVR. Tulu 3's RLVR ran PPO with a value model initialised from a reward model, which Lesson 8's plan states.
- The section 1 digression on Anthropic's 2026 pretraining-data ablation is a single-source result about pretraining data in the middle of the SFT section; it belongs to the pretraining or data lessons.
- Gao et al. are cited as 2022 on Reward Hacking but as 2023 on Lesson 8's A10 (arXiv October 2022, ICML 2023). The pages should agree.
- **The prerequisite graph will cycle if this page is not split.** `pages.json` gives `rl_for_llms` (Lesson 8) a prerequisite on this page (`3c65...d5bed`). A training-course RL lesson that requires Lesson 8 must therefore be a different page from the SFT/DPO one.

## Page 2: `reward_hacking` (Reward Hacking)

### 1. What it teaches, in order
Reading tab (33 min core plus 12 closed; 326 ledger units):
0. **The idea.** The proxy rises while the gold peaks. Hero schematic, glossary (proxy and gold, regressional and extremal Goodhart, tampering, BoN, KL distance, verifier, GRAFT, inoculation), and the "where the gap lives" table.
1. **Goodhart made precise**: specification gaming, Skalse's unhackability theorem, the cleaning-robot table.
2. **The over-optimisation curve**: Gao et al.'s BoN riddle in 3D (`stg-bon`, Table 2), the fitted forms, and a size-slider chart with coefficients read from the paper's figures.
3. **Chat channels**: length, format, sycophancy (the GPT-4o incident), looking right (Wen et al.), refusal and rubrics, judge rewards.
4. **Coding agents**: the Claude 4 buggy-integral transcript (`RD.anim`, three models) and "where each move cuts in" (3D `stg-tests`: hard-coding, test edits, `__eq__`, exit(0), test mining, library override, false claims), plus ImpossibleBench.
5. **What the policy can reach**: scorer (METR), sandbox (DSec), internet (Dreadnode), harness, reward tampering (Denison), Redwood's grader pressure, evaluation awareness. 3D `stg-reach`.
6. **Detecting it**: proxy against gold, CoT monitoring and obfuscation (Baker), misspecification degrading monitorability, hidden verifiers, action audits, activation probes (Goodfire), training against monitors (Wong et al.).
7. **Mitigations**: 11 rows, each with how it works, what was measured and what defeats it. PAR chart of ten shaping methods. Dr. GRPO correction.
8. **Hacking generalises**: MacDiarmid et al. (sabotage 12%, alignment faking 50%), the Figure 4 mitigation table, inoculation prompting.

The **Case gallery** tab holds 27 filterable cases. Further reading has 11 resources.

Local runs: `recompute.py` (Gao coefficients, peak derivations, BoN numbers), `check_page.mjs` and `check_stages.mjs`. Source notes are in `inputs/research_{gao,coding,chat}.md`.

### 2. Knowledge units that must survive
- **Gao**:
  - Setup: 6B gold model, 3M to 3B proxies, 90k comparisons, 1.2B policy.
  - Every Table 2 row, n = 1 to 30,000, with proxy and gold scores.
  - The forms; the KL of BoN, ln n − (n−1)/n.
  - Derived peaks; four findings (below about 2,000 comparisons near chance, 3B moves the peak from 4 to 13, the KL penalty acts as early stopping).
  - Figure-read coefficients and the 0.88 βRL fudge, with its provenance.
- **Chat**:
  - Singhal et al.: correlations 0.72, 0.55, 0.67; 2%; 70 to 90%; length-only PPO 56/58 and 64/63; DPO 100 to 164 tokens.
  - Dubois et al.: 22.9 to 64.3, then 41.9 to 51.6; correlation 0.94 to 0.98.
  - LMSYS style coefficients, Wu and Aji's Elo, Zhang et al.'s 0.7% leading to 88%.
  - Sharma et al.: 95%, 75 against 25%, 98%, 27%.
  - GPT-4o dates. Wen et al.'s false-positive rates. XSTest numbers.
  - Postgres −3 against −0.05. ProRubric +10.8; MetaRubric 6.00 to 20.40.
  - Anthropic's auditor RL.
- **Coding**:
  - Claude 4 card Table 6.2.A: 78/80, 47/5, 45/10.
  - Rust-port anecdote. Baker et al.'s quotes.
  - MacDiarmid's onset after about 50 steps.
  - ImpossibleBench: 76% and 54%, over 14%.
  - Later cards: 53/20, 55/35; 67% and 69% less hard-coding.
- **Reach**:
  - METR: 39/128 against 8/1,087, 43x, 21/21.
  - DSec's ioctl. Dreadnode: 37.1%, 26.1 against 41.5, GPT-5.4 43 to 9.
  - Denison et al.: 45 and 7 of 32,768.
  - Redwood: 92% and 90%. Sonnet 4.5: 13%.
  - Schoen et al.: 2.3 to 4.5 and 2.0 to 20.6.
  - Terminal-Bench 13/424. Factorio. Transmissible hacking.
- **Detection**:
  - Baker et al.: 95 against 60. Yan and Hewitt: +24 and +42.
  - Hidden tests: 23 and 13. HarnessDev: 34 of 64.
  - Goodfire: 90% cost cut, 1% precision lost. Wong et al.: r −0.65 and −0.24, −23.2% and −22.4%.
  - SimHack: 11.3% and 96.6%. Physics re-grade: 12 of 250.
  - MOLE and its correction. RH-Detect: 0.962.
- **Mitigations**:
  - Coste et al. 70%; Eisenstein et al. 50 against 8%; ODIN 0.451 to −0.03.
  - PAR 70.8 against 0.1; Audit Where Hacks Pay.
  - GRAFT: 1.6% against 4.7%, scores 79.2 against 60.2.
  - Inoculation 75 to 90%; prompts 92 to 1.
  - WARM 79.4%; Lightman 78.2 against 72.4.
- **Generalisation**: every number in section 8 and the nine rows of the Figure 4 table.

### 3. How it fails a from-zero reader
- "You need" sends the reader to Alignment and RL for LLMs. For a from-zero reader that is two full pages of prerequisites, and the course has not yet placed them.
- "KL distance ... in nats; d = √KL" and "Rbon(d) = d(αbon − βbon d)" come with no intuition for why √KL is the axis or what α and β mean physically.
- "Regressional / extremal Goodhart: the proxy is noisy / optimisation reaches inputs unlike anything the proxy was trained on" is defined in one line and never shown on an example.
- Sections 4 to 6 assume pytest internals (conftest.py, `__eq__`, exit codes), "difference-of-means direction in activation space", AUROC and "budget-AUC".
- It has no running world. The riddle, the cleaning robot, the integral and the transcripts are each used once. Lesson 8's lenient-checker toy (0.985 reported against 0.674 true) is exactly the running example this page lacks.

### 4. Correctness worries
- **Stale pointers into the old RL for LLMs page.**
  - "the fix is on RL for LLMs, section 3" (Postgres): section 3 is now RLHF with PPO.
  - "RL for LLMs ... (45 min read)".
  - "Dr. GRPO's fix ... on RL for LLMs" is now in A7.
- **Many results are single-source, recent and unreplicated:**
  - Late-2026 arXiv IDs: 2609 ProRubric, 2610 MetaRubric/SimHack/RH-Detect/Audit/Transmissible, 2611 Wong.
  - Models: GPT 5.6 Sol, Kimi K3, GLM 5.2, Qwen 3.8 Max.

  They are fine to keep, but a lesson's main line should rest on Gao, Singhal, Baker, MacDiarmid and ImpossibleBench, with the rest in asides.
- **Fitted RL curves.** The RL curves in section 2 are explicitly "by construction" (βRL × 0.88). In a lesson that must stay as a labelled shape, never as numbers.
- **Dreadnode date.** The page itself flags the conflict: 29 July on the source against 20 August on the old page. The 29 July date is used; it should stay that way.

## 5. Overlap with the neighbours, and the proposed line

What the neighbours own (OWNERS.md, course plan):
- **RL course Lesson 8** (`topic_rl/rl_for_llms`, OWNERS row 58):
  - The main line teaches the token MDP, the reward model with BT on a real RM (Skywork 7.10 against 8.46), RLHF with PPO (per-token KL reward, critic, four models, InstructGPT β 0.02), GRPO and RLOO, RLVR (three checkers on 160 answers), DeepSeek-R1 worked, and reward hacking on the lenient-checker toy.
  - Advanced A1 to A14 holds the GRPO fixes, off-policy corrections, pass@k, agentic RL, infrastructure and "which one when".
  - It has only an *aside* on DPO and points to the Alignment page for it.
- **Lesson 7** puts SFT as behaviour cloning and exposure bias in boxes, and places DPO as offline in a box. **Lesson 5** owns the clip and GAE.
- **Post-training data** owns datasets and lineages, and links Alignment for the loss mask.
- **Measurement pages**:
  - `human_preference_and_arenas` owns AlpacaEval LC and style control.
  - `llm_as_judge` owns judge biases.
  - `safety_and_honesty` owns sycophancy and over-refusal benchmarks (XSTest) and evaluation awareness.
  - `harnesses_for_training` owns RL environments and agent loss masks.
  - `test_time_compute` owns BoN as a selector and PRMs.
- **The root** owns the recipes-compared tab, the PPO/GRPO/DPO memory figure and the Axis 4 KL-leash animation. The Reward Hacking README already says the root should link rather than draw its own.
- **Paper pages**: InstructGPT, DPO, DeepSeekMath, R1, CAI, Llama 3, Qwen3 and GRAFT each keep their own toy.

Duplicated today:
- BT and the reward model (Alignment §3, Lesson 8 §2).
- PPO against GRPO (Alignment §4, Lesson 8 §3–4, the root's Fig. 3, DeepSeekMath).
- RLVR and R1 (Alignment §7, Lesson 8 §5–6).
- Recipes (Alignment §8, Lesson 8 A13, root tab).
- Reward hacking basics (RH §2 and §7 rows, Lesson 8 §7 and A10).
- Length and arena bias (RH §3, arenas page).

**The line, concretely.** The training course owns *the stages as engineering*: what each stage is for, its data, its loss written as code, which tokens are graded, batching and reduction, models in memory and compute, how stages chain, and the hyperparameters that matter. Lesson 8 owns *the RL algorithm*: why it works and its maths.

The training course owns:
1. SFT whole: chat template use, loss mask, packing, sum against mean, epochs, LIMA, template sensitivity. Lesson 7's BC box links in.
2. The reward model as a trained artefact and a data product: rankings to pairs, scalar head, agreement ceiling, RLAIF and CAI as label sources. BT gets one clause and a link to Lesson 8 §2 for the from-zero derivation.
3. **The whole DPO family**: derivation, pair toy, push against margin, family table, β units, likelihood displacement, TRL losses. No other page owns it: Lesson 8 only has an aside, Lesson 7 a box.
4. Online against offline as evidence and cost: OAIF, Tulu 3's 14x node-hours, iterative DPO, Llama 3's rejection-sampling rounds.
5. RL *as a pipeline stage*: one screen covering which algorithm, which reward source, models in memory, prompt counts, compute and KL settings in real recipes (Tulu 3 RLVR with PPO, R1, Qwen3, Olmo 3). Every mechanism links to Lesson 8: §3 PPO-RLHF, §4 GRPO, §5 RLVR, §6 R1, A7 fixes, A9 pass@k.
6. Recipes combined, plus the method family tree tab. These move to the course's synthesis page.

Lesson 8 keeps:
- PPO-RLHF's per-token reward and critic, the GRPO and RLOO maths and fixes, verifier construction and failures, R1 worked, off-policy corrections, RL infrastructure, and the definition and toy of reward hacking.
- Alignment §4's PPO/GRPO 3D stage and §7's `stg-rv` duplicate Lesson 8 §3–5. Their numbers (6-answer group, 8 answers at 10/0) can go to the training lesson's aside or be dropped as illustrative, once Lesson 8's real-data versions are linked.

**Reward Hacking** stays a training-course lesson read after the RL stage, starting from Lesson 8 §7's definition and toy (re-stated in a clause). It owns Goodhart formally, Gao's curves, chat channels, coding and agent hacks, detection, the mitigation table and generalisation. It should send:
- XSTest detail and evaluation awareness to `safety_and_honesty`,
- AlpacaEval LC and Arena style detail to the arenas page,
- judge-bias mechanics to `llm_as_judge`,

keeping one sentence and the number used in each case. Lesson 8 A10 already defers to it, which is consistent.

**Prerequisite chain** (needs Khalid's decision):
- (A) The training course's RL-stage lesson and Reward Hacking list Lesson 8 as a strict prerequisite. This is clean, but a training-course reader must first take the RL course up to Lesson 8.
- (B) They list only Lesson 5, plus a one-screen "RL in an LLM" recap that links Lesson 8.

Either way, `rl_for_llms`'s prerequisite should point at the new SFT lesson (where the starting model comes from), not at a combined page that also contains RL, or the map gets a cycle.

## Closing: what a from-zero reader needs first, and gaps

**Prerequisites outside the topic, with their owners:**
- Decoder-only transformer, causal mask and training loop: `The transformer from zero` (3fd5...).
- Cross-entropy and log-likelihood: `topic_ml_fundamentals/loss_functions`. The probability page owns log-probabilities, softmax and MLE.
- KL divergence, nats and its asymmetry: `topic_math/information_theory`.
- Gradient descent and optimisers: the calculus and optimisation page.
- Chat templates and special tokens: `tokenizers`.
- Policy gradient, advantage and PPO clip: RL Lesson 5. Behaviour cloning and offline learning: Lesson 7. Token MDP, GRPO and RLVR: Lesson 8.
- pass@k: `agent_and_trajectory_evaluation`. Error bars (for "61% against 57% about 1 standard error apart"): `eval_statistics`.
- Packing internals: `storage_and_loading`.
- The base model itself: the course's pretraining lesson.

**Concepts a post-training course should teach that neither page covers:**
- **Model merging and weight averaging** in recipes: Tulu 3, Llama 3 and Olmo 3 merge checkpoints; WARM gets one line.
- **The alignment tax and forgetting**: PPO-ptx is only a link; how to mix pretraining data or replay.
- **Rejection-sampling fine-tuning and expert iteration** (STaR, RFT) as a named method, not only inside Llama 3 and R1.
- **Safety and refusal training** beyond CAI: deliberative alignment, character training, over-refusal as a training trade-off.
- **Reasoning SFT** (long-CoT cold start, thinking-mode fusion) as a stage. It is split today between Distillation and the R1 and Qwen3 papers.
- **Post-training evaluation practice**: which evals a recipe tracks between stages, decontamination of SFT and RL data (Olmo 3 has one line), and the template-mismatch failure at serving.
- **Hyperparameters** in one table: SFT and DPO learning rates, epochs, β per loss, LoRA against full fine-tuning (links to PEFT).
