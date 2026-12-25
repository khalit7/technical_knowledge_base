import torch
from torch.optim.lr_scheduler import LambdaLR
from transformers import Trainer, TrainingArguments
from hf_model import SmallConfig, SmallModel
from hf_parts import Windows
from page import optimiser_for

torch.manual_seed(0)
model = SmallModel(SmallConfig())
optimiser = optimiser_for(model)
plan = LambdaLR(optimiser, lambda s: min(1, (s + 1) / 10))
args = TrainingArguments(
    output_dir="out", max_steps=60, use_cpu=True,
    train_sampling_strategy="sequential",       # 1
    bf16=True,                                  # 4
    per_device_train_batch_size=2,
    gradient_accumulation_steps=2,              # 5
    max_grad_norm=1.0,                          # 6
    logging_steps=1, disable_tqdm=True,         # 9
    save_steps=20)                              # 10
trainer = Trainer(model=model, args=args,
                  train_dataset=Windows(60),    # 1
                  optimizers=(optimiser, plan))  # 7
trainer.train()                     # 1 to 10, 2 and 8 as well
if trainer.is_world_process_zero():
    for step in (19, 39, 59):
        log = trainer.state.log_history[step]
        print(f"step {step}  loss {log['loss']:.5f}")
