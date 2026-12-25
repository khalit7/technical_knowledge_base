from transformers import TrainingArguments

args = TrainingArguments(output_dir="out")       # nothing else set
for name in ("learning_rate", "lr_scheduler_type", "warmup_steps",
             "max_grad_norm", "weight_decay", "adam_beta1",
             "adam_beta2", "train_sampling_strategy", "seed",
             "bf16", "save_steps"):
    print(f"{name:24} {getattr(args, name)}")
