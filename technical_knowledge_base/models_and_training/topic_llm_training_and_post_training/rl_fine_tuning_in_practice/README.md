# RL fine-tuning in practice: GRPO with a checkable reward

Notion: https://app.notion.com/p/4395c17b0d0d8162bf4dd866c1e2fd57 (link page).
Parent: Topic: llm-training-and-post-training (lesson 11 of the LLM training course, `../src/course.md`).

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 11 of the 2026-12-16 course: RL as a training stage, on robin (the course world's 27M-parameter model): robin-dpo trained by GRPO against the Words check (reward 1 if all three requested words appear) into robin-grpo; one step worked; the reward check, the group, the reference and beta, the rollout budget, reading the run's curves, what RL buys over more SFT (rejection sampling) and more DPO at matched answers, and its costs, with the first signs of reward hacking left to lesson 12. A guest, Qwen2.5-0.5B-Instruct trained by GRPO on GSM8K, shows the accuracy and length curves robin cannot. The mechanics (policy gradient for tokens, PPO-RLHF, GRPO's objective, RLVR, DeepSeek-R1) are owned by RL lesson 8 (`../../topic_rl/rl_for_llms`) and linked. Tabs: Reading, Advanced, Further reading.
