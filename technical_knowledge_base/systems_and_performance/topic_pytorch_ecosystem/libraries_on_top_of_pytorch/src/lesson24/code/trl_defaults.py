from transformers import Trainer, TrainingArguments
from trl import DPOConfig, GRPOConfig, SFTConfig
from trl import DPOTrainer, GRPOTrainer, SFTTrainer

names = ("learning_rate", "bf16", "gradient_checkpointing",
         "max_grad_norm")
for kind in (TrainingArguments, SFTConfig, DPOConfig, GRPOConfig):
    args = kind(output_dir="out", use_cpu=True)
    print(f"{kind.__name__:18}", *(getattr(args, n) for n in names))
for kind in (SFTTrainer, DPOTrainer, GRPOTrainer):
    print(kind.__name__, "is a Trainer:", issubclass(kind, Trainer))
