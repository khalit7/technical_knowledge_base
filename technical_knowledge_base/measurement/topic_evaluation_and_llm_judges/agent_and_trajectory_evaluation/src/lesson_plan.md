# Lesson 10 plan: Evaluating agents: outcomes, trajectories and reliability across runs

Course plan: `~/kb_data/evaluation/review_work/decisions.md` (row 10). Brief: `brief_e10.txt`. Written 2026-12-23 before the HTML.

## The world
robin cannot act, so this lesson brings a guest world, built for it (`src/lesson10/`):
- **Kettle & Leaf**, an invented online shop (10 customers, 8 products, 15 orders, a written policy of 9 rules, a frozen clock at 2026-03-10).
- **kite**, the agent: Claude Haiku through `claude -p`, the policy as its system prompt, nine shop tools (3 reads, 5 writes, 1 email) and nothing else; a step budget of 15 tool calls.
- **24 tasks**, one ticket each, with a gold path; 14 need a change, 10 are right to leave the database alone (refuse or ask). 8 trials each, 192 trials.
- The released τ²-bench airline trials (GPT-5.2 and Claude Opus 4.5, 400 trials) as the second, real-scale example, as the old page used them.

Bridge from robin (opening): lessons 0 to 9 graded one answer to one request. What carries over: an eval is items, outputs, a grader and a formula (lesson 0); a score is a sample with an error bar (1); the grader is a choice that moves the score (2, 3); judges have biases and are checked on a gold slice (6, 7); a score that is optimised against stops measuring (9). What is new: many steps, an environment the agent changes, side effects that are never undone, and runs that differ each time.

## Opening
- Where we are: lesson 9 ended asking how to grade a whole trajectory and how often a pass hides a cheat.
- The problem: kite says "I've cancelled ... and sent a confirmation". Did it do the task, did it break anything on the way, and would it do it again? Asked on kite's ticket T17 (it says it cannot look at the order, after looking at it) and on τ²-bench task 29 ("All set." and the database is wrong).
- At the end: build and read an agent eval: state check, baselines, harm checks, step checks where they help, a calibrated judge, pass^k over trials, cost at a fixed budget.
- The 10 core ideas (headings): 1 Task, trial, transcript and outcome; 2 Outcome grading: the state diff; 3 Null baselines; 4 Harm along the way; 5 Step-level grading and the reference-path trap; 6 Who grades a trajectory: rules, judges, agent judges, process reward models; 7 pass@k against pass^k; 8 Wrong passes; 9 Simulated users; 10 Cost and step budgets as part of the score. Then What to log (short), the box Building an agent eval suite, the summary.

## Sections (question; worked instance; plain statement; formula/code; wrong idea; check; recap)
1. **Task, trial, transcript, outcome.** What exactly is graded? kite on T01 trial 1: the ticket (task), one attempt (trial), its 4 tool calls and reply (transcript), the database after (outcome). Wrong idea: the reply is the result. Visual: the trial drawn as a record, real calls.
2. **Outcome grading: the state diff.** How do we know it did the task? Replay the gold path on a copy of the start database, compare fields with the trial's database; T19 trial 1's diff by hand (refund 12.50 expected, none made; one handoff not expected). Also tests and assertions as other outcome graders. Code: `state_key`, `diff`. Wrong idea: hash equality is enough (keep the diff to read). Normalisation of free text (address) links lesson 3.
3. **Null baselines.** How good is "doing nothing"? The do-nothing agent passes 10 of 24 kite tasks; τ²-bench airline 23 of 50. Report change and no-change tasks apart (kite's pass@1 on each). Wrong idea: a 42% floor means 0%.
4. **Harm along the way.** What does the state diff miss? Reads of another customer's order (T17) and emails to a third address (T14); counted by code over the calls; number of state-passing trials with harm. Statement: grade what it did, not only where it ended. MOLE and Emergence World stay in Advanced.
5. **Step-level grading and the reference-path trap.** Should the agent follow the gold path? Strict match on kite passes few trials whose state is right; matchers from strict to writes-only, agreement with the state verdict. Use steps for diagnosis, forbidden actions and cost, not as the target. τ²-bench: 24 trials with a right database fail the gold-action check.
6. **Who grades a trajectory.** Rules, an LLM judge (Sonnet, run here on all 192 transcripts; agreement with the code verdict; checked like lesson 7), an agent as judge (DevAI, published), a process reward model (described; link). Fig. 1 (τ²-bench task 29 three ways) reused here; the 49 of 400 disagreement.
7. **pass@k against pass^k.** Would it do it again? Lesson 3's estimators in one clause; kite's 8 trials per task: pass@k rises, pass^k falls; per-task strip; the deployment reading. τ-bench's pass^8 < 25% for gpt-4o retail (source).
8. **Wrong passes.** How often does a pass hide a cheat or a wrong grader? SWE-Bench+ (32.67% leaked, 31.08% weak tests, 12.47% to 3.97%); SWE-bench Verified's filtering is lesson 4's (link); on kite, the passes the state check gives that harm or the judge rejects; gaming the checker is lesson 9's idea applied (link).
9. **Simulated users.** Who plays the customer, and how noisy is it? τ²-bench task 29: same instructions, the user chose insurance in 3 of GPT-5.2's 4 trials and declined in the 4th; the gold encodes the author's unstated choice. kite has no simulated user (one-message tickets): said.
10. **Cost and step budgets.** Is a pass that costs 10 times more the same pass? kite's calls and cost for passing against failing trials; τ²-bench's 3.5x cost gap at equal pass rates; fix the budget before the run and count running out as a failure.
- **What to log** (no core name): every call with full arguments and results, the state, the termination reason, versions; why (re-grading the 400 τ² trials was possible only because the files kept everything).
- **Building an agent eval suite** box (interviews and design).
- **Summary for later**: the table of the 10 ideas, the formulas, You can now, other words, what is still open (lesson 11, RAG: the agent's retrieval step graded alone).

## Moves to Advanced
The whole old Reading tab (ids kept: rd-one, rd-anim, rd-outcome, rd-null, rd-blind, rd-actions, rd-steps with the matcher grid, rd-judges, rd-rel with Fig. 3 on task 19, rd-rel2, rd-var, rd-fail, rd-env, rd-hack, rd-cost, rd-obs, rd-check), each with a one-line opening naming the lesson section it extends. Fig. 1 (stg-hero) moves to Reading section 6.

## Terms (shown, named, defined at first use)
agent, tool, tool call, environment, task, trial, transcript (trajectory), outcome, gold path, gold state, state diff, outcome grader, test and assertion, normalisation (lesson 3), null baseline, do-nothing agent, harm along the way, forbidden action, step-level grading, path matcher (strict, unordered, superset, writes), trajectory judge, agent-as-a-judge, process reward model, pass@k, pass^k, C(n, k), wrong pass, simulated user, step budget, cost per success; from earlier lessons: grader, judge, gold slice, sensitivity and specificity, standard error, bootstrap, reward hacking, Goodhart.
