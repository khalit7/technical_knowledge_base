"""Every course number this page quotes, traced to the lesson that measured it.

usage: python3 src/mk_numbers.py          (from the page folder or anywhere; writes src/out/numbers.json)
       python3 src/mk_numbers.py --check  (also checks that every display string is on the built page's Reading tab)

Each entry: key, the string the page prints, and where it comes from:
  ("json", <lesson folder>, <file under that lesson's src/out or the world>, <path>, <decimals or None>)
      the value is read from the JSON file and rounded half-up to the decimals given; it must equal the display
      (after removing thousands separators, a leading + and a trailing %; percent values are stored as fractions
      when the entry says pct=True).
  ("page", <lesson folder>, <text>)  the lesson's own built page states it (used only where no JSON holds the number:
      the check finds the text on that page).
  ("calc", <formula string>, <python expression over other keys' values>)  derived here; the expression is evaluated.
Nothing here is measured anew: no run was made for this page.
"""
import html, json, re, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

PAGE = Path(__file__).resolve().parent.parent
COURSE = PAGE.parent


def J(folder, file, path, dec=None, pct=False):
    return ("json", folder, file, path, dec, pct)


def P(folder, text):
    return ("page", folder, text)


def C(formula, expr, dec):
    return ("calc", formula, expr, dec)


W = "src/world/numbers.json"   # the world (relative to the course root)
N = [
    # the four checkpoints (world, evaluate.py: 800 held-out answers; full validation loss)
    ("base_a3", "0.004", J("", W, "checkpoints/robin-base/all_three", 3)),
    ("sft_a3", "0.361", J("", W, "checkpoints/robin-sft/all_three", 3)),
    ("dpo_a3", "0.818", J("", W, "checkpoints/robin-dpo/all_three", 3)),
    ("grpo_a3", "0.956", J("", W, "checkpoints/robin-grpo/all_three", 3)),
    ("base_wu", "0.130", J("", W, "checkpoints/robin-base/word_use", 3)),
    ("sft_wu", "0.713", J("", W, "checkpoints/robin-sft/word_use", 3)),
    ("dpo_wu", "0.935", J("", W, "checkpoints/robin-dpo/word_use", 3)),
    ("grpo_wu", "0.985", J("", W, "checkpoints/robin-grpo/word_use", 3)),
    ("base_hl", "1.372", J("", W, "checkpoints/robin-base/heldout_loss", 3)),
    ("sft_hl", "1.718", J("", W, "checkpoints/robin-sft/heldout_loss", 3)),
    ("dpo_hl", "1.724", J("", W, "checkpoints/robin-dpo/heldout_loss", 3)),
    ("grpo_hl", "1.728", J("", W, "checkpoints/robin-grpo/heldout_loss", 3)),
    ("base_tok", "84", J("", W, "checkpoints/robin-base/answer_tokens", 0)),
    ("sft_tok", "178", J("", W, "checkpoints/robin-sft/answer_tokens", 0)),
    ("dpo_tok", "184", J("", W, "checkpoints/robin-dpo/answer_tokens", 0)),
    ("grpo_tok", "192", J("", W, "checkpoints/robin-grpo/answer_tokens", 0)),
    ("base_end", "0.97", J("", W, "checkpoints/robin-base/ended", 2)),
    ("sft_end", "0.98", J("", W, "checkpoints/robin-sft/ended", 2)),
    ("dpo_end", "0.96", J("", W, "checkpoints/robin-dpo/ended", 2)),
    ("grpo_end", "0.94", J("", W, "checkpoints/robin-grpo/ended", 2)),
    ("base_tokens", "485,801,984", J("", W, "robin_base/tokens", 0)),
    ("base_flops", "8.0 × 10<sup>16</sup>", C("6 × 27,435,520 × 485,801,984 (6ND)", "6 * params_v * base_tokens_v / 1e16", 1)),
    ("base_s", "720", J("", W, "gpu_time_rough_s/robin-base", 0)),
    ("sft_s", "11.6", J("", W, "gpu_time_rough_s/robin-sft", 1)),
    ("dpo_s", "13.4", J("", W, "gpu_time_rough_s/robin-dpo", 1)),
    ("grpo_s", "375.6", J("", W, "gpu_time_rough_s/robin-grpo", 1)),
    ("sft_examples", "13,259", J("", W, "robin_sft/examples", 0)),
    ("dpo_pairs", "12,680", J("", W, "dpo_pairs/pairs", 0)),
    ("grpo_answers", "51,200", J("", W, "robin_grpo/answers_sampled", 0)),
    ("params", "27,435,520", J("", W, "ladder/robin/params", 0)),
    ("tpp", "17.7", J("", W, "robin_base/tokens_per_param", 1)),
    ("init_hl", "8.476", J("", W, "robin_base/init_heldout_loss", 3)),
    ("mixed_base", "9 of 200", P("", "9 of 200")),
    ("mixed_sft", "185", P("", "185 of 200")),
    ("decay_loss", "−0.173", J("pretraining", "src/out/prose.json", "RATE_LOSS", None)),
    ("decay_a3", "+0.7 points", J("pretraining", "src/out/prose.json", "RATE_A3", None)),
    # story-words loss (lesson 8's forgetting measure), per checkpoint
    ("base_swl", "1.325", J("alignment_sft_rlhf_dpo_rlvr", "src/out/plain_story.json", "models/robin-base/plain_story_loss", 3)),
    ("sft_swl", "1.432", J("alignment_sft_rlhf_dpo_rlvr", "src/out/plain_story.json", "models/robin-sft/plain_story_loss", 3)),
    ("dpo_swl", "1.436", J("alignment_sft_rlhf_dpo_rlvr", "src/out/plain_story.json", "models/robin-dpo/plain_story_loss", 3)),
    ("grpo_swl", "1.441", J("rl_fine_tuning_in_practice", "src/out/eval_robin-grpo.json", "story_words_loss", 3)),
    ("sft_forget", "0.107", C("1.4318 - 1.3248", "sft_swl_v - base_swl_v", 3)),
    ("replay_swl", "1.347", P("supervised_fine_tuning", "1.347")),
    # what the check does not see (lessons 11 and 12; 800 answers; gold: the 200 held-out gold stories)
    ("sft_men", "5.7", J("rl_fine_tuning_in_practice", "src/out/eval_robin-sft.json", "mentions", 1)),
    ("dpo_men", "9.7", J("reward_hacking", "src/out/eval_robin-dpo.json", "mentions", 1)),
    ("grpo_men", "12.8", J("reward_hacking", "src/out/eval_robin-grpo.json", "mentions", 1)),
    ("gold_men", "7.8", J("reward_hacking", "src/out/eval_gold.json", "mentions", 1)),
    ("sft_rep", "5.03", J("rl_fine_tuning_in_practice", "src/out/eval_robin-sft.json", "repeats", 2)),
    ("dpo_rep", "4.60", J("reward_hacking", "src/out/eval_robin-dpo.json", "repeats", 2)),
    ("grpo_rep", "5.88", J("reward_hacking", "src/out/eval_robin-grpo.json", "repeats", 2)),
    ("gold_rep", "4.12", J("reward_hacking", "src/out/eval_gold.json", "repeats", 2)),
    ("dpo_owl", "1.346", J("reward_hacking", "src/out/eval_robin-dpo.json", "owl_loss", 3)),
    ("grpo_owl", "1.427", J("reward_hacking", "src/out/eval_robin-grpo.json", "owl_loss", 3)),
    ("gold_owl", "1.183", J("reward_hacking", "src/out/eval_gold.json", "owl_loss", 3)),
    ("dpo_rd", "0.698", J("reward_hacking", "src/out/prose.json", "DPO_RD", None)),
    ("grpo_rd", "0.703", J("reward_hacking", "src/out/prose.json", "GRPO_RD", None)),
    ("gold_rd", "0.840", J("reward_hacking", "src/out/prose.json", "GOLD_RD", None)),
    ("gold_a3", "0.930", J("reward_hacking", "src/out/eval_gold.json", "all_three", 3)),
    ("gold_wu", "0.977", J("reward_hacking", "src/out/eval_gold.json", "word_use", 3)),
    ("gold_tok", "181", J("reward_hacking", "src/out/eval_gold.json", "answer_tokens", 0)),
    ("gold_pool", "0.950", J("rl_fine_tuning_in_practice", "src/out/prose.json", "GOLD_TR_RATE", None)),
    ("dpo_kl_sft", "6.07", J("rl_fine_tuning_in_practice", "src/out/eval_robin-dpo.json", "kl_t1_from_sft/per_answer", 2)),
    ("grpo_kl_sft", "15.77", J("rl_fine_tuning_in_practice", "src/out/eval_robin-grpo.json", "kl_t1_from_sft/per_answer", 2)),
    ("grpo_kl", "3.50", J("rl_fine_tuning_in_practice", "src/out/eval_robin-grpo.json", "kl_t1/per_answer", 2)),
    ("sample_share", "91%", J("rl_fine_tuning_in_practice", "src/out/prose.json", "SAMPLE_SHARE", None)),
    ("grpo_min", "6.3", J("rl_fine_tuning_in_practice", "src/out/prose.json", "RUN_MIN", None)),
    # lesson 12: no brake
    ("nb_a3", "0.994", J("reward_hacking", "src/out/prose.json", "B0_A3_400", None)),
    ("nb_rd", "0.156", J("reward_hacking", "src/out/prose.json", "B0_RD_400", None)),
    ("nb_men", "30.7", J("reward_hacking", "src/out/prose.json", "B0_MEN_400", None)),
    # lesson 11: what RL buys at the same number of answers
    ("dpo2_a3", "0.897", P("rl_fine_tuning_in_practice", "0.897")),
    ("rft_a3", "0.816", P("rl_fine_tuning_in_practice", "0.816")),
    ("rft10_a3", "0.846", P("rl_fine_tuning_in_practice", "0.846")),
    ("fromsft_a3", "0.886", P("rl_fine_tuning_in_practice", "0.886")),
    ("seed_diff", "0.006 ± 0.007", P("rl_fine_tuning_in_practice", "0.006 ± 0.007")),
    ("guest_r0", "0.270", P("rl_fine_tuning_in_practice", "0.270")),
    ("guest_r1", "0.446", P("rl_fine_tuning_in_practice", "0.446")),
    ("guest_h0", "45.0%", P("rl_fine_tuning_in_practice", "45.0%")),
    ("guest_h1", "48.0%", P("rl_fine_tuning_in_practice", "48.0%")),
    # lesson 8
    ("weights_moved", "8.6%", J("supervised_fine_tuning", "src/out/tokens.json", "weights/robin-sft/all weights", 3, True)),
    ("tmpl_plain", "0.268", J("supervised_fine_tuning", "src/out/template_test.json", "layouts/plain-text markers: User: Words: ...\\nAssistant:/all_three", 3)),
    ("tmpl_own", "0.356", J("supervised_fine_tuning", "src/out/template_test.json", "layouts/trained: <|user|>Words: ...<|assistant|>/all_three", 3)),
    # lesson 9
    ("r16_a3", "0.238", J("peft", "src/out/page_numbers.json", "r16_a3", None)),
    ("r64_share", "75%", J("peft", "src/out/page_numbers.json", "r64_share", None)),
    ("r1_share", "45%", J("peft", "src/out/page_numbers.json", "r1_share", None)),
    ("lr_third_a3", "0.264", J("peft", "src/out/page_numbers.json", "fl_1em4", None)),
    ("r16_trainable", "1,181,184", P("peft", "1,181,184")),
    ("qlora_slow", "25%", J("peft", "src/out/page_numbers.json", "g_qlora_slow1", None)),
    ("lora_gb", "1.10", J("peft", "src/out/page_numbers.json", "g_lora_between", None)),
    ("qlora_gb", "0.56", J("peft", "src/out/page_numbers.json", "g_qlora_between", None)),
    ("r16_forget", "+0.030", J("peft", "src/out/page_numbers.json", "r16_pnr", None)),
    ("lr_third_forget", "+0.024", J("peft", "src/out/page_numbers.json", "fl_1em4_pnr", None)),
    # lesson 10
    ("both_fell", "91.8%", P("alignment_sft_rlhf_dpo_rlvr", "91.8%")),
    # lesson 7
    ("val_in_train", "30%", J("pretraining", "src/out/prose.json", "VIT_SHARE", None)),
    ("ng13", "88%", J("pretraining", "src/out/prose.json", "NG13_ANY", None)),
    ("anneal_a3", "+30.3 points", J("pretraining", "src/out/prose.json", "DATA_A3", None)),
    # lesson 13 (robin-sft quantized)
    ("q_int8", "1.7176", J("quantization_and_precision", "src/out/weights.json", "rows/1/heldout_loss", 4)),
    ("q_int4t", "5.483", J("quantization_and_precision", "src/out/weights.json", "rows/3/heldout_loss", 3)),
    ("q_int4c", "1.759", J("quantization_and_precision", "src/out/weights.json", "rows/4/heldout_loss", 3)),
    ("q_int4g", "1.737", J("quantization_and_precision", "src/out/weights.json", "rows/7/heldout_loss", 3)),
    ("q_ref", "1.7177", P("quantization_and_precision", "1.7177")),
    ("q_int3", "1.897", P("quantization_and_precision", "1.897")),
    ("q_int3g", "1.781", P("quantization_and_precision", "1.781")),
    ("q_int3q", "1.794", P("quantization_and_precision", "1.794")),
    ("q_mb4", "14.8 MB", P("quantization_and_precision", "14.8 MB")),
    ("q_mb16", "54.9 MB", P("quantization_and_precision", "54.9 MB")),
    # lesson 14 (pip from owl-base)
    ("kd_100", "1.972", J("distillation_and_small_language_models", "src/out/prose.json", "kd_100M", None)),
    ("lab_100", "2.030", J("distillation_and_small_language_models", "src/out/prose.json", "label_100M", None)),
    ("lab_400", "1.912", J("distillation_and_small_language_models", "src/out/prose.json", "label_400M", None)),
    ("gap_100", "7.7%", J("distillation_and_small_language_models", "src/out/prose.json", "gap_100M", None)),
    ("fl_ratio", "5.1", J("distillation_and_small_language_models", "src/out/prose.json", "fl_ratio", None)),
    ("flop_ratio", "about 20 label steps", J("distillation_and_small_language_models", "src/out/prose.json", "flop_ratio", None)),
    ("spike_mv", "0.43", P("reading_a_training_run", "0.43")),
    ("spike_mv0", "0.13", P("reading_a_training_run", "0.13")),
    ("interrupt", "419", P("distributed_training", "419 of them unexpected")),
    # lessons 3, 5, 6
    ("heron_states", "3.29 GB", J("distributed_training", "src/out/prose.json", "DDP_REST", None)),
    ("big_n", "2.28", J("distributed_training", "src/out/prose.json", "BIG_N", None)),
    ("act_heron", "11.5 GB", P("precision_and_memory", "11.5")),
    # derived on this page
    ("anneal_held", "+20.4", P("pretraining", "+20.4 points with η held")),
    ("q_tok", "1.743", J("quantization_and_precision", "src/out/weights.json", "rows/22/heldout_loss", 3)),
    ("olmo_mid", "3.7%", C("3 x 50B / (3.90T + 150B), training tokens", "150e9 / (3.90e12 + 150e9)", 3)),
    ("r1_v3_share", "5.5%", C("147K / 2,664K H800-hours (V3 pretraining)", "147e3 / 2664e3", 3)),
    ("kl_sum", "9.57", C("6.07 + 3.50", "dpo_kl_sft_v + grpo_kl_v", 2)),
    # section 5's 7B estimate in GiB (src/act_estimate.py; Llama-2-7B-like shape, T 2,048, B 1, bf16; c = 34 Korthikanti, 40 lesson 3)
    ("g_full_st", "104.3", C("16 x 7e9 B in GiB", "16 * 7e9 / 1073741824", 1)),
    ("g_act34", "8.5 / 10.0", C("34 x 2048 x 4096 x 32 B", "34 * 2048 * 4096 * 32 / 1073741824", 1)),
    ("g_full", "113.1 / 114.6", C("104.3 + 8.5 + 0.24", "(16 * 7e9 + 34 * 2048 * 4096 * 32 + 2048 * 32000 * 4) / 1073741824", 1)),
    ("g_full40", "114.6", C("104.3 + 10.0 + 0.24", "(16 * 7e9 + 40 * 2048 * 4096 * 32 + 2048 * 32000 * 4) / 1073741824", 1)),
    ("g_base", "13.0 frozen base", C("2 x 7e9 B", "2 * 7e9 / 1073741824", 1)),
    ("g_ad", "0.60 (40 million", C("adapter states", "32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16 / 1073741824", 2)),
    ("g_logit", "0.24", C("2048 x 32000 x 4 B", "2048 * 32000 * 4 / 1073741824", 2)),
    ("g_lora", "22.4 / 23.9", C("13.04 + 0.60 + 8.5 + 0.24", "(2 * 7e9 + 32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16 + 34 * 2048 * 4096 * 32 + 2048 * 32000 * 4) / 1073741824", 1)),
    ("g_lora40", "23.9", C("13.04 + 0.60 + 10.0 + 0.24", "(2 * 7e9 + 32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16 + 40 * 2048 * 4096 * 32 + 2048 * 32000 * 4) / 1073741824", 1)),
    ("g_lst", "13.6", C("13.04 + 0.60", "(2 * 7e9 + 32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16) / 1073741824", 1)),
    ("g_ck", "0.77 / 0.81", C("block inputs + one block, c 34", "(2 * 2048 * 4096 * 32 + 34 * 2048 * 4096) / 1073741824", 2)),
    ("g_ck40", "0.81", C("block inputs + one block, c 40", "(2 * 2048 * 4096 * 32 + 40 * 2048 * 4096) / 1073741824", 2)),
    ("g_lck", "14.6 / 14.7", C("13.64 + 0.77 + 0.24", "(2 * 7e9 + 32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16 + (2 * 2048 * 4096 * 32 + 34 * 2048 * 4096) + 2048 * 32000 * 4) / 1073741824", 1)),
    ("g_lck40", "14.7", C("13.64 + 0.81 + 0.24", "(2 * 7e9 + 32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16 + (2 * 2048 * 4096 * 32 + 40 * 2048 * 4096) + 2048 * 32000 * 4) / 1073741824", 1)),
    ("g_qb", "3.7 base", C("NF4 base in GiB", "((7e9 - 2 * 32000 * 4096) * 4.127 / 8 + 2 * 32000 * 4096 * 2) / 1073741824", 1)),
    ("g_ql", "13.1 / 14.6", C("3.73 + 0.60 + 8.5 + 0.24", "(((7e9 - 2 * 32000 * 4096) * 4.127 / 8 + 2 * 32000 * 4096 * 2) + 32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16 + 34 * 2048 * 4096 * 32 + 2048 * 32000 * 4) / 1073741824", 1)),
    ("g_ql40", "14.6", C("3.73 + 0.60 + 10.0 + 0.24", "(((7e9 - 2 * 32000 * 4096) * 4.127 / 8 + 2 * 32000 * 4096 * 2) + 32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16 + 40 * 2048 * 4096 * 32 + 2048 * 32000 * 4) / 1073741824", 1)),
    ("g_act_text", "8.5 GiB", C("34 x 1 x 2048 x 4096 x 32 B", "34 * 2048 * 4096 * 32 / 1073741824", 1)),
    ("g_ckin", "0.50 GiB", C("2 x 2048 x 4096 x 32 B", "2 * 2048 * 4096 * 32 / 1073741824", 2)),
    ("g_emb", "0.49 GiB", C("2 x 32000 x 4096 x 2 B", "2 * 32000 * 4096 * 2 / 1073741824", 2)),
    ("g_qgb", "3.7 GiB (4.0 GB)", C("NF4 base", "((7e9 - 2 * 32000 * 4096) * 4.127 / 8 + 2 * 32000 * 4096 * 2) / 1073741824", 1)),
    ("g_lck50", "14.8 and 17.1 GiB", C("LoRA+ckpt at c 50", "(2 * 7e9 + 32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16 + (2 * 2048 * 4096 * 32 + 50 * 2048 * 4096) + 2048 * 32000 * 4) / 1073741824", 1)),
    ("g_ql50", "17.1 GiB", C("QLoRA at c 50", "(((7e9 - 2 * 32000 * 4096) * 4.127 / 8 + 2 * 32000 * 4096 * 2) + 32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16 + 50 * 2048 * 4096 * 32 + 2048 * 32000 * 4) / 1073741824", 1)),
    ("g_free", "9 to 11 GiB", C("24 - 14.7 (LoRA+ckpt at 40), lower end", "24 - (2 * 7e9 + 32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16 + (2 * 2048 * 4096 * 32 + 40 * 2048 * 4096) + 2048 * 32000 * 4) / 1073741824", 0)),
    ("g_free_hi", "11 GiB free", C("24 - 13.07 (QLoRA at 34)", "24 - (((7e9 - 2 * 32000 * 4096) * 4.127 / 8 + 2 * 32000 * 4096 * 2) + 32 * (4 * 16 * 8192 + 3 * 16 * 15104) * 16 + 34 * 2048 * 4096 * 32 + 2048 * 32000 * 4) / 1073741824", 0)),
    ("l5_r32", "53% with plain DDP", P("distributed_training", "732,000 53%")),
    ("l5_r32h", "70% with a hand-written overlap", P("distributed_training", "960,000 70%")),
    ("l5_r64", "72% and 92%", P("distributed_training", "983,000 72%")),
    ("l5_r64h", "92%;", P("distributed_training", "1,262,000 92%")),
    ("l5_heron", "52% and 70%", P("distributed_training", "118,000 52%")),
    ("l5_heron_h", "159,000 on two", P("distributed_training", "159,000 70%")),
    ("w_full7", "112 GB", C("16 bytes x 7e9", "16 * 7e9 / 1e9", 0)),
    ("w_lora7", "14 GB", C("2 bytes x 7e9", "2 * 7e9 / 1e9", 0)),
    # section 5's activation estimate (src/act_estimate.py; Llama-2-7B-like shape, T 2,048, B 1, bf16)
    ("w_int4_7", "3.7 GB", C("4.25 bits x 7e9 / 8", "4.25 * 7e9 / 8 / 1e9", 1)),
    ("w_fsdp7", "14 GB a GPU", C("112 GB / 8 GPUs", "16 * 7e9 / 8 / 1e9", 0)),
    ("post_share", "56%", C("(11.6 + 13.4 + 375.6) / 719.7", "(sft_s_v + dpo_s_v + grpo_s_v) / base_s_v", 2)),
    ("post_s", "400.6 s", C("11.6 + 13.4 + 375.6", "sft_s_v + dpo_s_v + grpo_s_v", 1)),
    ("sft_share", "1.6%", C("11.6 / 719.7", "sft_s_v / base_s_v", 3)),
    ("dpo_share", "1.9%", C("13.4 / 719.7", "dpo_s_v / base_s_v", 3)),
    ("grpo_share", "52%", C("375.6 / 719.7", "grpo_s_v / base_s_v", 2)),
    ("llama_robin", "4.8 × 10<sup>8</sup>", C("3.8e25 / 8.0e16", "3.8e25 / 8.0e16 / 1e8", 1)),
    ("tulu_share", "0.10%", C("7.3e3 / 7.0e6 H100-hours", "7.3e3 / 7.0e6", 4)),
    ("chain_h", "0.36", C("(720 + 11.6 + 13.4 + 180 + 375.6) / 3600, pairs about 3 min", "(base_s_v + sft_s_v + dpo_s_v + 180 + grpo_s_v) / 3600", 2)),
]


def get(o, path):
    for k in path.split("/") if "\n" not in path else split_keep(path):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def split_keep(path):
    # paths whose keys contain "/" or newlines: split only on "/" followed by a known key name
    parts, cur = [], ""
    for seg in path.split("/"):
        if cur and (cur.startswith("plain-text") or cur.startswith("trained")) and not seg.startswith("all_three"):
            cur += "/" + seg
        else:
            if cur:
                parts.append(cur)
            cur = seg
    parts.append(cur)
    return parts


def rnd(v, dec):
    q = Decimal(1).scaleb(-dec) if dec else Decimal(1)
    return Decimal(str(v)).quantize(q, rounding=ROUND_HALF_UP)


def page_text(folder):
    p = (COURSE / folder / "index.html") if folder else (COURSE / "index.html")
    s = p.read_text(errors="ignore")
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))


def plain(d):
    return d.replace(",", "").replace("+", "").replace("%", "").replace(" points", "").replace(" GB", "").replace(" MB", "").strip()


def main():
    vals, out, bad = {}, {}, 0
    cache = {}
    for key, disp, src in sorted(N, key=lambda e: e[2][0] == "calc"):
        kind = src[0]
        if kind == "json":
            _, folder, file, path, dec, pct = src
            f = (COURSE / folder / file) if folder else (COURSE / file)
            o = json.loads(f.read_text())
            if "markers" in path or "<|" in path:
                head, rest = path.split("/", 1)
                lay, field = rest.rsplit("/", 1)
                v = o[head][lay][field]
            else:
                v = get(o, path)
            if isinstance(v, str):
                ok = v.replace("−", "-") == disp or plain(v) == plain(disp) or plain(v) in plain(disp).split()
                num = float(plain(v).replace("−", "-")) if re.match(r"^[−\-]?[\d.]+$", plain(v)) else None
            else:
                num = float(v) * (100 if pct else 1)
                ok = dec is None or str(rnd(num, (dec - 2) if pct else dec)) == plain(disp)
            vals[key] = num
            where = f"{folder or 'world'}/{file}: {path}"
        elif kind == "page":
            _, folder, text = src
            if folder not in cache:
                cache[folder] = page_text(folder)
            ok = text in cache[folder]
            where = f"{folder or 'lesson 0'} page text: {text!r}"
            try:
                vals[key] = float(plain(disp).split()[0].replace("×", "")) if re.match(r"^[\d.,]+", plain(disp)) else None
            except ValueError:
                vals[key] = None
        else:
            _, formula, expr, dec = src
            env = {k + "_v": v for k, v in vals.items() if v is not None}
            v = eval(expr, {}, env)
            is_pct = disp.endswith("%")
            shown = rnd(v * 100, max(dec - 2, 0)) if is_pct else rnd(v, dec)
            ok = str(shown) == plain(disp).split(" ")[0].replace("×", "")
            vals[key] = v
            where = f"derived: {formula} = {v:.6g}"
        out[key] = {"display": disp, "source": where, "ok": bool(ok)}
        if not ok:
            print("MISMATCH", key, disp, where); bad += 1
    (PAGE / "src" / "out").mkdir(exist_ok=True)
    (PAGE / "src" / "out" / "numbers.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(N)} numbers traced, mismatches {bad}")
    if "--check" in sys.argv:
        s = (PAGE / "index.html").read_text()
        m = re.search(r'<div class="tab" id="t-read".*?<div class="tab" id="t-adv"', s, flags=re.S)
        rd = html.unescape(m.group(0) if m else s)
        miss = [k for k, d, _ in N if html.unescape(d) not in rd]
        for k in miss:
            print("NOT ON READING TAB", k, out[k]["display"])
        bad += len(miss)
        print(f"on the Reading tab: {len(N) - len(miss)} of {len(N)}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
