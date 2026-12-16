# Review: can a newcomer follow this lesson, and is it right?

A lesson passes [checks.md](checks.md) and still fails if a newcomer cannot follow it: the old RL pages passed every mechanical check and failed Khalid (`audit/rl_learnability_2026-12-16.md`). The author cannot judge this: the author knows the subject and always says yes. Every lesson ([../teaching/teaching-contract.md](../teaching/teaching-contract.md)) goes through the four steps below before it is published; a reference page goes through step 3 only. Record each step's result in the page's `src/README.md` (Review, dated), and keep the raw reports in `src/review/`.

## 1. Term order (script)
The lesson keeps `src/terms.json`: every term and symbol it uses, including those taught by earlier lessons, with a regex for its uses and the phrase that defines it on this page (format in the script's docstring).

    python3 html_utils/term_order.py <page folder>

Zero problems before step 2. It caught, on the old Model-free page, "With α = 0.1" used before α was defined: the exact spot where Khalid asked the buddy "what is this?".

## 2. The cold read (two models)
**Why two models and these instructions.** An LLM asked to play a novice leaks what it knows (the "competence paradox", Yuan et al. 2026) and drops a misconception at any correction (Do, Sonkar and Sachan 2026). So the reader gets an explicit list of what it knows and does not know, must quote the page rather than judge it, and must explain each section back; a second model checks those explanations against the page. Its job is to find gaps, never to pass a page.

**2a. The reader**: a fresh Claude subagent (none of the author's context), given the extracted text of the Reading tab in order (figures' step lists included; `html_utils/term_order.py`'s reader, or the plain-text extraction used in the audit) and this prompt, with the slots filled:

> You are reading a lesson as a learner, not reviewing it as an expert. Who you are: an ML engineer who trains models in PyTorch daily; you know supervised learning, losses, gradients, SGD and Adam, probability at the level of expectations and variance, and Python. You do NOT know {{SUBJECT}}: nothing about it beyond its name. You have read these earlier lessons and know exactly what their summaries say, nothing more: {{EARLIER_SUMMARIES}} (paste each earlier lesson's "summary for later" and "you can now"). Anything else about {{SUBJECT}} you must treat as unknown, even if you happen to know it: if the page relies on it without explaining it, that is a gap.
> Read the lesson below in order. For each section (each heading):
> 1. LOST AT: quote the first sentence where a reader with only the knowledge above would have to stop, look something up or guess; say what is missing. "None" if nothing.
> 2. UNEXPLAINED: every term, symbol, number or figure element used in this section that the page has not explained by that point (quote each).
> 3. EXPLAIN BACK: in three to five sentences, explain what this section taught, using only what the page said. Do not add anything the page did not say.
> 4. QUESTIONS: two or three questions a curious learner would want answered at this point that the page leaves open: "why is it done this way?", "is X the same as Y I saw earlier?", "what happens if ...?", "is the problem solved once we have this?", "does this still hold in the LLM case?". Quote the sentence that raises each. A claim stated without its reason raises a question even if every word in it is defined.
> 5. MISCONCEPTION: the most likely wrong idea a newcomer would form here.
> 6. FOLLOW: 1 to 5 (5: a newcomer follows every step).
> At the end: the three places most likely to make a newcomer give up, and the single change that would help most.

**2b. The checker**: a second model (local qwen3.6 via `ollama_ask.sh`, or a second fresh subagent) gets the lesson text and the reader's EXPLAIN BACK answers:

> Here is a lesson and a reader's explanation of each section. For each section, say whether the explanation is correct and complete against the lesson: quote any statement that is wrong, any step of the lesson the explanation skipped, and anything it added that the lesson does not say. Then list the sections where the lesson itself is probably unclear, judged from the explanations.

**Acting on it.** Every LOST AT, every UNEXPLAINED item, every QUESTION and every wrong or skipped explanation is fixed on the page or answered in the page's notes with a reason (for example, "defined in lesson 2; re-defined in a clause at its first use here"). Then run 2a again on the changed sections, with a fresh reader. A lesson goes out when the reader's LOST AT is "None" in every section and the checker finds no wrong explanation of a core step. **When to stop** (2026-12-16, RL pilot): each fresh reader finds a few new small gaps, so "LOST AT None everywhere" may never come. Stop after the round in which every section scores 4 or 5, no core step is explained back wrong and the expert read finds no error (in the pilot this took four to six rounds); then publish and let step 4, Khalid's reading, decide. Scores alone pass nothing: the reader rated the old Model-free body 3 to 5 out of 5, and Khalid still gave up.

**Calibration** (once per model setup, and whenever the prompt changes): run 2a on the old version of a page Khalid actually struggled with (git history before 2026-12-16 of `topic_rl/dynamic_programming` or `topic_rl/model_free_prediction_and_control`) and check that it finds the places where he really asked the buddy for help, listed in [../teaching/evidence-for-teaching.md](../teaching/evidence-for-teaching.md). Those are only a sample (he asked many more questions outside the buddy), so recall on them is a rough signal of the reader's sensitivity, not a target to tune the page or the prompt to. Record the recall in this file below.

## 3. The expert read (correctness)
A separate fresh subagent, told it is an RL (or the subject's) expert reviewer, checks every claim, number, formula, worked example and code block on the page against the sources and recomputes the worked numbers; it reports each error with the sentence quoted and the correction with a source. A rewrite for clarity is where errors creep in (a simplified statement that is no longer true): it also flags any simplification that has become false, and any place where the lesson says something the Advanced tab contradicts.

## 4. Khalid's reading
The final check. Present the lesson; when he reads it, his buddy questions on the page (in `khalit7/kb-notes`, read only with his permission) show where it still fails. Fix those places, and when a question reveals a kind of failure the rules did not prevent, add a dated line to [../teaching/teaching-contract.md](../teaching/teaching-contract.md) or [../lessons.md](../lessons.md).

## Calibration log
- **2026-12-16, v1 prompt (without QUESTIONS), Claude subagent, old Dynamic programming page, after root section 1.** Of the four places where Khalid really asked the buddy for help on that page, it found one ("what is the setup of the problem?": Figure 4.1's steps come before the grid is described). It missed the three why-questions (is the MDP solved once the optimal values are known; store Q rather than V without a model; γ = 1 when an LLM answer may not end soon): it accepted claims stated without their reason. It found many other real gaps (forward references, the student MDP's Pub changing from a state to an action, three value sets under one name, figures before their worlds). Conclusion: good at surface gaps, weak at conceptual ones; QUESTIONS item added.
- **2026-12-16, v2 prompt (with QUESTIONS), same page and reader setup.** It now raised the γ = 1 question for LLM answers (section 9: "LLM RL uses γ = 1. Which guarantee applies there?") and, in part, whether the problem is solved once the values are known (section 7: how would I know the greedy policy is optimal); it still found Figure 4.1's missing setup; it did not raise "store Q rather than V without a model". Recall about 2.5 of 4, up from 1. Its QUESTIONS were mostly real ones (the optimal values 6, 8, 10 appearing before any method computes them; what is sampled in "LLM RL samples instead"). Use it to find gaps, never as proof that none are left; Khalid's reading stays the final check.
