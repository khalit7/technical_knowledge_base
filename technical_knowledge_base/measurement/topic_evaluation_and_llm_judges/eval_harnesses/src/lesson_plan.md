# Lesson 2 plan: Same model, different scores: prompts, formats and harnesses

Written 2026-12-23 before any HTML (lesson brief, method step 2). Numbers: `lesson2/out/lesson2.json` (written by `lesson2/analyse.py` from the runs in `lesson2/`); sources named per section.

## Opening (eh-start)
- **Where we are.** Lesson 1 put an error bar on robin's score and compared checkpoints on the same requests; every error bar held the eval itself fixed: the same wording of the request, the same software reading the answer, the same rule.
- **The problem, on robin.** robin-dpo, the same 200 held-out requests, the same seeds, the same word rule. Only the way the request is written changes: "Words: marry, mustache, glad" 0.800; the words in the opposite order 0.605; each word capitalised 0.008 (answers sampled on this machine's CPU). Only the way the answer is read changes, on lesson 1's own 800 answers: the course's word rule 0.818, a rule that accepts only the exact word 0.685. Every one of these differences lies far outside lesson 1's paired error bars. The guest: Qwen2.5-0.5B-Instruct on 200 MMLU questions, 41.5% or 8.0% with only the chat template switched on; LLaMA 65B, 0.637 or 0.488 (lesson 0's In your work).
- **The question.** Which of these is robin-dpo's score? A score belongs to a model together with the whole procedure that asked and read. Which parts of the procedure move it, by how much, and what must a report say so that someone else gets the same number?
- **At the end** he can name every choice between a benchmark and its number, measure the effect of one choice with a paired comparison, read a harness as a bundle of such choices, and write a report line that makes a run repeatable.
- **This lesson's 8 core ideas**: the prompt template and few-shot examples; the chat template; generation and the extraction rule; log-likelihood scoring; the multiple-choice and cloze formulations; format sensitivity; the eval harness; the report line (reproducibility).
- You need: lessons 0 and 1. Chat tokens recalled in a clause (LLM training course, SFT).
- Which is which (an aside): robin-dpo's 0.818 (lessons 0 and 1: answers sampled on a GPU) and 0.800 (this lesson's format runs: the same requests and seeds sampled on a CPU); every format is compared with the CPU chat run, every rule with the GPU answers.

## 1. The prompt template and few-shot examples: what exactly does the model read?
- Definition box: a prompt template is the fixed pattern that writes an eval item as the text the model reads; few-shot examples (shots) are solved items written into that text before the question.
- Worked instance: item = three words (marry, mustache, glad); template `<|user|>Words: {1}, {2}, {3}<|assistant|>`; the token pieces robin reads (figure, LTWD.tokenStrip from `lesson2/tokens.py`). Two changed templates: reversed order, capitalised words. robin-dpo 0.800 to 0.605 (paired -19.5 points, 95% interval -23.8 to -15.2) and to 0.008 (-79.3).
- Why (the reason, measured): capitals are other tokens (" Do" "g" instead of " dog"); in every training request the words come as a verb, a noun and an adjective (TinyStories paper), and with the order reversed the verb, now last, is missed in 227 of 800 answers against 55.
- Shots: robin's template has none (its context is 256 tokens and it was trained without them). On the guest: 5 shots against 0 for the base model and for Instruct (guest run).
- Wrong idea: the template is a neutral container that a capable model reads through. Check: predict which change hurts more.
- In your work: lm-eval's MMLU template (`default/_default_template_yaml`), its shots `first_n` from the dev split; GSM8K's 5 shots drawn per problem.

## 2. The chat template: what changes when the request is wrapped as a conversation?
- Definition: a chat template wraps the request in the special tokens and roles a chat model was trained on, marking where the user's turn ends and the model's answer begins.
- robin: chat tokens against none: robin-dpo 0.800 against 0.766 (no detectable effect: interval includes 0), robin-sft (run), robin-grpo 0.953 against 0.909.
- Guest Instruct: raw prompt answers with a letter; inside its chat template it explains first; strict parser finds no letter in 168 of 200: 41.5% to 8.0%; "Answer with only the letter." gives 38.5%. Qwen's template adds a system line nobody asked for.
- What a base model does with a chat template: guest base run.
- Wrong idea: switching the chat template on makes the test more realistic, so the score is more right.

## 3. Generation and the extraction rule
- Definition: generative scoring lets the model write and then runs an extraction rule (code that finds the answer in the text) and a normalisation before comparing with the expected answer.
- robin: the word rule is an extraction rule. Same 800 answers of robin-dpo: exact word only 0.685, the course's rule 0.818, substring 0.824. By hand: "excite" and "excited"; "dish" inside "dishful".
- Guest: real chat outputs read by the strict and the lenient parser (8.0% to 25.5%); the lenient one can read the article "A".
- Normalisation: "$18", "18.", "1,000"; Advanced Fig. 4 (seven GSM8K rules, 0 to 2 correct of 10 on identical text).
- Wrong idea: a parser failure is rare noise; it is a silent zero that tracks the model's style.

## 4. Log-likelihood scoring: the letter or the answer text
- Definition: never let the model write; compute how probable the model finds each given option as the continuation, pick the most probable.
- By hand on one MMLU item (guest Instruct): four letter log-probabilities; the four answer texts' summed log-probabilities; divided by length (acc_norm).
- Code form (PyTorch, 12 lines). Guest numbers. LLaMA-65B: 63.6 (letters) against 48.8 (answer text, with other changes).
- Wrong idea: log-likelihood tells you what the model would answer.

## 5. The multiple-choice and the cloze formulation
- Definition: MCF shows lettered options and scores the letter; CF hides the options and scores each option's text after the question.
- Guest pair, both formulations, with the letters' probability mass. Madaan et al.: small models sit at chance on MCF while CF tracks learning; capable models do better on MCF.

## 6. Format sensitivity
- Definition: how far the score moves across formats a person would call equivalent; the best format for one model need not be the best for another.
- Guest: 8 formats and reversed options, both models; robin: formats across SFT, DPO, GRPO. Sclar et al.: median spread 7.5 points, up to 76; ranking of formats kept 57.46% between Llama-2-7B and 13B.

## 7. The eval harness
- Definition: the program that runs a benchmark end to end, with a default for every choice above.
- Table by choice: lm-eval, Inspect (inspect_evals), HELM, lighteval. Requests against a program per sample in one paragraph (Advanced section 1). Versions dated 23 December 2026.

## 8. The report line
- Definition: a run is reproducible when its report names every choice and pins the code and data, and the per-item outputs are kept.
- robin's report line; the guest's; even the machine (GPU and CPU answers differ in all 800 texts; the score by 1.8 points).
- Box: Before you compare two numbers.

## Closing insight
- Picked from the data after the runs (see README): the rule that reads robin-dpo's answers moves its score by 13.3 points, as much as the whole GRPO stage (13.9), and under the exact rule GRPO's gain is 20.0 points.

## Summary for later, still open
- Table of the 8 ideas (one line each, the robin or guest number). You can now. Still open (lesson 3, Metrics): the word rule and the parsers are metrics of the simplest kind, a string match against a known answer; what of answers that have no single right string?

## Advanced
The old Reading tab unchanged in place (ids kept), one opening line per section naming the lesson section it extends; the dated status table rechecked on 2026-12-23.

## Terms and symbols (where shown, named, defined)
prompt template (1), few-shot example / shot (1), token (1, recalled), chat template (2), special token (2), system prompt (2), base and instruct model (2, recalled: Instruct = after instruction tuning), generation / greedy decoding (3; greedy recalled from lesson 1), extraction rule / parser, strict, lenient (3), normalisation (3), log-likelihood, log-probability (4), acc, acc_norm (4), cloze (5), MCF and CF (5), probability mass (5), format (6), format sensitivity (6), harness (7), lm-eval, Inspect, HELM, lighteval (7), report line, reproducible (8). From lessons 0 and 1: eval, item, request, grader, word rule, score, point, checkpoint, paired comparison, paired standard error (SE), 95% interval, held-out, temperature.
