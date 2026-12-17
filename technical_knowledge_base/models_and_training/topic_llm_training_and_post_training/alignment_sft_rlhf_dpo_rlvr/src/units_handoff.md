# Units handoff: what this page no longer teaches, and where it went

Written 2026-12-17 when the page was rebuilt as lesson 10 of the LLM training course (inventory `src/course_ops/inventories/inv_c.md`, Page 1).
Each unit is an entry of `ledger.json` (id, its old text shortened). `python3 html_utils/ledger.py check` confirms each key is in the destination's built text.

## 1. Already taught by their owner (label `owned:`)

### lesson 0, the course root: 6 units

- 5: The pipeline, and what this page owns A pretrained model continues text. (key `The four training stages`)
- 6: Post-training turns it into an assistant in up to four moves, each trained on a narrower signal than the last: (key `The four training stages`)
- 13: Stage What the gradient rewards Data Models in memory Samples its own answers? (key `The four training stages`)
- 14: SFT Imitating a demonstration, token by token (prompt, response) pairs 1 no Reward model Scoring the preferred (key `The four training stages`)
- 61: NeoHorse-1 is the online variant of this step rather than an offline curation pass: a router over a heterogene (key `sub-scenes`)
- 143: The sandboxes and environments that agentic RL now spends most of its money on are on the parent page (Axis 3, (key `The environment is now the expensive part`)

### lesson 8, Supervised fine-tuning (supervised_fine_tuning/): 59 units

- 7: Supervised fine-tuning (SFT) , also called instruction tuning: train on (prompt, response) pairs with the lang (key `pretraining loss`)
- 8: It sets the format, the persona and the chat template. (key `The template is a training choice`)
- 21: Supervised fine-tuning: which tokens it learns from SFT is the pretraining loss on a different text: conversat (key `pretraining loss`)
- 22: The model reads the whole conversation, but only the assistant's tokens are graded. (key `grade only the answer`)
- 23: Llama 3 states it plainly: "a standard cross entropy loss on the target tokens (while masking loss on prompt t (key `while masking loss on prompt tokens`)
- 24: Ai2's open-instruct code, used for Tulu 3, sets the labels of every non-assistant token to −100, the value the (key `mask the non-assistant part for avoiding loss`)
- 25: Try: which tokens carry the loss A real two-turn conversation in Tulu 3's chat template , tokenized with Tulu (key `every chip is one token`)
- 27: Note that the template's markers are not special tokens in this vocabulary: <|user|> costs five ordinary token (key `costs five ordinary tokens`)
- 28: Every token Assistant turns (Tulu 3, Llama 3) Last answer only Instruction modelling carries loss read, not gr (key `marks a leading space`)
- 29: The conversation is this page's own example; the rules are those of the sources in the caption. (key `own example`)
- 30: Which rule is right is not settled. (key `Which rule is right is not settled`)
- 31: Grading the prompt tokens too ("instruction modelling", template tokens excluded) helped "in many scenarios" a (key `in many scenarios`)
- 32: With short answers, a small prompt-loss weight between 0.01 and 0.5 did best on multiple-choice and short-gene (key `between 0.01 and 0.5`)
- 33: Frameworks pick a default for you: Hugging Face TRL computes the loss on the completion only for prompt-comple (key `assistant_only_loss`)
- 34: LIMA fine-tuned a 65B LLaMa on 1,000 curated examples, with no RL, and people rated it equivalent to or better (key `superficial alignment hypothesis`)
- 35: Production recipes still use many more examples, mostly curated and synthetic: Tulu 3, the open reference reci (key `an effective batch of 128`)
- 36: InstructGPT's SFT set was about 13,000 prompts; its models "overfit on validation loss after 1 epoch", but 16 (key `overfit on validation loss after 1 epoch`)
- 37: The template itself moves scores: Tulu 3's averages ranged from 51.6 with the Llama 3 template to 53.0 with an (key `51.6`)
- 38: Padding, packing, and how tokens are weighted Conversations differ wildly in length. (key `Conversations differ wildly in length`)
- 39: In 1,000 rows sampled from the released Tulu 3 SFT mixture the median is tokens and the mean ; of the 1,000 ex (key `of the 1,000 exceed the 4,096-token limit`)
- 40: A batch padded to its longest member wastes most of its compute on padding: of the computed positions are real (key `at 8 conversations per micro-batch`)
- 41: Krell et al. found padding was 50% of all tokens in Wikipedia BERT pretraining at length 512 and packing doubl (key `Krell`)
- 42: Packing concatenates conversations into full rows instead; best-fit packing of the same 1,000 into 4,096-token (key `best-fit packing of the same 1,000 into 4,096-token rows`)
- 43: Plain packing has a cost: with an ordinary causal mask, a token attends to every earlier conversation in its r (key `attends to every earlier conversation in its row`)
- 44: On the same sample, of the causal attention pairs in packed rows cross a document boundary derived . (key `of the causal attention pairs in packed rows cross a conversation boundary`)
- 45: The fix is to restart the position ids at each conversation and pass the boundaries to a variable-length atten (key `DataCollatorWithFlattening`)
- 46: Masking within documents also gave lower perplexity than plain causal masking across packed documents in pretr (key `Zhao et al. 2024`)
- 47: 2024 ); Llama 3 found the cross-document mask of "limited impact" in standard pretraining but important for ve (key `limited impact`)
- 48: TRL's "wrapped" packing, which cuts mid-conversation, "may mix unrelated examples" and its documentation says (key `may mix unrelated examples`)
- 49: Try: eight real conversations, padded against packed Eight rows drawn at random from the same sample, drawn to (key `padded to the longest`)
- 50: Before : one conversation per row, padded to the longest. (key `padded to the longest`)
- 51: After : packed into full rows, first with a plain causal mask, then with boundaries. (key `plain causal mask`)
- 53: Before: padded batch After: packed rows Lengths are the conversations' real token counts (Tulu 3 tokenizer and (key `10,264`)
- 54: Packing is best-fit decreasing, as TRL's default bfd ; the hatched end of a packed row is drawn as padding to (key `best-fit decreasing`)
- 55: Tulu 3 itself did neither: its reproduction command runs one conversation per GPU per step with gradient accum (key `Tulu 3 itself did neither`)
- 56: How the per-token losses are combined decides how much each token counts. (key `how much each token counts`)
- 57: If the loss is averaged per conversation and conversations are then averaged (what happens with gradient accum (key `every conversation counts equally`)
- 58: Tulu 3 traced a performance gap between its own SFT runs and TPU runs to exactly this ("averaging the loss acr (key `Batch Aggregation`)
- 59: In the 1,000-row sample, the answers at the 10th and 90th percentiles carry and graded tokens: under per-conve (key `under per-conversation averaging, a token of the short one weighs`)
- 60: Production traffic as the dataset. (key `Production traffic as the dataset`)
- 63: Elsewhere: SFT on a teacher's traces, and on-policy distillation, on Distillation and Small Language Models ; (key `teacher's traces`)
- 147: Common mistakes Training on the user's turns without meaning to A conversational dataset in TRL trains on ever (key `assistant_only_loss`)
- 148: It is a choice, not a bug (instruction modelling sometimes helps), but it should be a choice: see the token ch (key `it should be a choice`)
- 149: Averaging the loss per conversation and then over the batch With gradient accumulation over one conversation a (key `56.5 times`)
- 150: Sum the loss over tokens, as Tulu 3 does, or normalise by the total token count of the whole accumulated batch (key `or normalise by the total token count of the whole accumulated batch`)
- 151: Packing without boundaries A plain causal mask over a packed row lets each conversation attend to the ones bef (key `attends to every earlier conversation in its row`)
- 152: Reset position ids and use a variable-length attention kernel, or keep padding. (key `Without a variable-length kernel, keep padding`)
- 153: Serving with a different chat template The template is part of what SFT trains. (key `The template is a training choice`)
- 154: One newline less, a missing end-of-text token, or another model's markers shift the output distribution (Tulu (key `53.0`)
- 181: (35 min) Packing with Flash Attention 2 (Hugging Face) Padding-free packing with position ids and variable-len (key `Packing with Flash Attention 2`)
- 203: Per-rule captions: TRL last-answer rule for prompt-completion data; open-instruct puts the assistant header in (key `prompt-completion`)
- 204: Packing animation step captions and counters (positions computed, cross-conversation pairs, tokens graded) (key `10,264`)
- 208: Sum-or-mean figure drawn to scale, short answer share 1.7% under the sum (key `21-token`)
- 221: Eight real conversations padded to the longest: 10,264 positions for 4,779 real tokens, 46.6% real (Fig. 2 ste (key `10,264`)
- 222: The same eight packed best-fit decreasing into 2 rows: 8,192 positions, 58.3% real. (key `8,192`)
- 223: A plain causal mask on those two packed rows: 75.3% of attention pairs cross a boundary. (key `75.3% of the attention pairs computed in these two rows`)
- 224: Per-conversation mean: each conversation 12.5% of the gradient; a token of #7's 23-token answer weighs 46.9 ti (key `46.9 times`)
- 228: Anthropic's 2026 data ablations qualify the superficial alignment hypothesis for behaviour: dispositions set i (key `dispositions set in pretraining may survive`)
- 229: Research-model scope: 1.3% against 0.6% after post-training, overlapping seed ranges. (key `1.3% after unfiltered pretraining`)

### RL lesson 8, RL for LLMs (topic_rl/rl_for_llms/): 10 units

- 16: The comparison of all training stages is on Topic: llm-training-and-post-training : its Reading tab already sh (key `Same batch, three algorithms`)
- 17: The RL algorithms themselves (PPO's GAE and clipping, GRPO's estimator, Dr. (key `Dr. GRPO`)
- 18: GRPO, DAPO, GSPO, off-policy corrections) are on RL for LLMs: RLHF, GRPO, RLVR . (key `Dr. GRPO`)
- 90: GRPO removes the per-response length normalisation that lets long wrong answers off lightly and the standard-d (key `clips importance sampling weights rather`)
- 91: Animated and live elsewhere, not repeated here: one batch through PPO, GRPO and DPO with the memory each needs (key `Same batch, three algorithms`)
- 92: PPO against GRPO on one question, animated, and all six methods trained live from one toy base are on the Deep (key `Then and now`)
- 140: Open problems, and the infrastructure Four questions are open in 2026: whether RLVR teaches new reasoning or o (key `CoT-Pass@k`)
- 141: Each is owned, with its evidence, by RL for LLMs , sections 9, 4, 11 and 7, which also covers the training sta (key `pass@k`)
- 226: GRPO on an illustrative group of six reward-model scores: mean 0.27, standard deviation 0.57, advantages +0.93 (key `A group of four, worked`)
- 227: A verifier scoring eight illustrative answers 10 or 0: mean 3.75, standard deviation 4.84, advantages +1.29 an (key `A group of four, worked`)

### NeoHorse-1 paper page: 1 units

- 62: Its measured gains, the ten benchmarks and the caveat that the loop ran once are on the parent page's Axis 2 a (key `Schedule the curriculum`)

## 2. Held on this page, Advanced A6, until the destination carries them (label `depth`)

Move each when its lesson is built; then relabel it `owned:` here and delete it from A6.

- 84 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: RL against a reward: PPO and GRPO in brief RLHF with PPO (InstructGPT, Llama 2 ; GPT-4 was also trained with R (key `four models in memory`)
- 85 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: A clipped ratio objective bounds each update. (key `clipped policy-gradient step`)
- 86 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: It is powerful, notoriously fiddly and memory-hungry. (key `notoriously fiddly`)
- 87 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: GRPO ( DeepSeekMath ) drops the critic: it samples a group of G responses per prompt and gives each the advant (key `(its reward − group mean) / group standard deviation`)
- 88 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: With a verifier it is the workhorse of open reasoning RL: DeepSeek-R1 ( paper page ) and Qwen3's reasoning RL (key `workhorse of open reasoning RL`)
- 89 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: Its known biases spawned a family of fixes, each derived and worked through on RL for LLMs : Dr. (key `Dr. GRPO removes the per-response length normalisation`)
- 93 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: A tiny R1-Zero trains in the DeepSeek-R1 page ; a whole RLHF pipeline with PPO and PPO-ptx in the InstructGPT (key `PPO and PPO-ptx`)
- 94 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: The policy-gradient theory underneath is on Topic: rl . (key `The policy-gradient theory underneath`)
- 128 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: RLVR: reinforcement learning with verifiable rewards RL needs some reward. (key `RL needs some reward`)
- 129 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: When the answer is checkable (a maths answer checker, unit tests, a compiler, a rule-based format check, an in (key `a rule-based format check`)
- 130 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: The checker becomes the new proxy: narrower, harder to flatter, still gameable (hard-coded outputs, edited tes (key `narrower, harder to flatter, still gameable`)
- 131 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: Lineage 2022, execution as a filter. (key `execution as a filter`)
- 132 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: AlphaCode sampled huge numbers of programs and kept those that passed the example tests ("filter them based on (key `filter them based on execution results`)
- 133 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: Nov 2024, the name. (key `replaces the reward model with a verification function`)
- 134 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: Tulu 3 introduced "Reinforcement Learning with Verifiable Rewards (RLVR)", which "leverages the existing RLHF (key `a reward of 10 when a verifier accepts the answer`)
- 135 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: Jan 2025, from a base model. (key `from a base model`)
- 136 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: DeepSeek-R1-Zero ran GRPO with rule rewards (answer correctness and a format check) directly on DeepSeek-V3-Ba (key `77.9% (71.0% in arXiv v1)`)
- 137 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: DeepSeek-R1 added a cold start of "thousands" of curated long reasoning examples before large-scale RLVR, for (key `to stop language mixing`)
- 138 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: Qwen3's reasoning RL ran GRPO on 3,995 query-verifier pairs, lifting Qwen3-235B-A22B's AIME'24 from 70.1 to 85 (key `70.1 to 85.1 in 170 steps`)
- 139 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: Ai2's Olmo 3 RL-Zero runs RLVR from a fully open base over maths, code, instruction following, general chat an (key `decontaminated against the pretraining and midtraining data`)
- 142 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: Several rewards at once raise a related budget question: Learn What's Left, Not What's Mastered . (key `Learn What's Left, Not What's Mastered`)
- 144 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: Corrections The old page listed "AlphaCode-style execution feedback" as RLVR's first step without qualificatio (key `AlphaCode-style execution feedback`)
- 145 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: It listed Tulu 3 among later users of RLVR; Tulu 3 is where the name was introduced (November 2024, with PPO). (key `Tulu 3 is where the name was introduced`)
- 146 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: And R1-Zero's AIME 2024 gain depends on the version of the paper: 15.6% to 71.0% in arXiv v1, 77.9% in v2 and (key `71.0% in arXiv v1`)
- 206 to lesson 15 (synthesis): Hero: Tulu 3 8B stage by stage, what each stage rewards, data, models in memory (key `Tulu 3 8B, SFT 939,344`)
- 210 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: RL loop figure, PPO critic against GRPO group baseline, models in memory (key `four models in memory`)
- 211 to lesson 11 (RL fine-tuning in practice) or RL lesson 8: RLVR swap figure: reward model against verifier in the same PPO loop (key `RLVR: rewards from a program`)
- 207 to lesson 15 (synthesis), kept in A6 meanwhile: Tulu 3 8B DPO on 271,409 pairs (Table 15) (key `271,409 pairs`)
- 213 to lesson 15 (synthesis), kept in A6 meanwhile: Recipes: five open recipes as stage strips (Tulu 3, Llama 3.1, DeepSeek-R1, Qwen3, Olmo 3 Think) and three pat (key `Three patterns.`)
- 214 to lesson 15 (synthesis), kept in A6 meanwhile: Olmo 3 32B Think: SFT 2,253,916, DPO 200,000 pairs, RLVR 104,869 prompts (key `2,253,916`)
- 215 to lesson 15 (synthesis), kept in A6 meanwhile: DeepSeek-R1 SFT on rejection-sampled and general data, 804,745 examples (Table 5) (key `804,745`)
- 216 to lesson 15 (synthesis), kept in A6 meanwhile: Qwen3 four stages: cold start, GRPO, thinking-mode fusion SFT, general RL (key `thinking-mode fusion SFT`)

## 3. Dropped as fat (navigation, old-page notes, the retired animations' instructions)

- 1: Alignment: SFT, RLHF, DPO Family, RLVR Topic: llm-training-and-post-training · deep dive · ⏱ 23 min
- 3: Reading Method family tree Further reading
- 4: The pipeline SFT Packing Reward models RL against a reward The DPO family Online or offline RLVR Com
- 10: The RM lets optimisation continue offline, without a person in the loop.
- 15: What lives where This page owns the depth of each stage's mechanics: which tokens SFT learns from, t
- 26: Switch the rule and watch which tokens are graded.
- 52: Watch the counters for wasted positions and for attention that leaks between conversations.
- 71: The same loss on one pair is the first method in the animation of section 4.
- 103: Step through how each loss scores the pair, what it pushes on each token, and where training on this
- 104: Before is the reward model, then DPO, which replaced it; the others are DPO's successors.
- 158: In the pair animation, DPO ends with the rejected answer's log-probability far below where it starte
- 164: This page replaced the written Notion page of the same name (last edited 22 September 2026); every f
- 165: Source and build: src/ in the knowledge-base repository.
- 180: (30 min) The State of Reinforcement Learning for LLM Reasoning (Sebastian Raschka) GRPO, RLVR and th

## Notes for neighbours

- Lesson 0's text still calls a Tulu 3 8B stage-by-stage hero "the hero of Alignment: SFT, RLHF, DPO Family, RLVR"; that hero was retired here (its sizes are in A6, recipes). Lesson 0 should point to lesson 15 or to its own Open recipes tab.
- The illustrative GRPO groups (units 226, 227) are replaced by RL lesson 8's worked group of four.
- The method family tree tab stays here until lesson 15 (synthesis) takes it.
