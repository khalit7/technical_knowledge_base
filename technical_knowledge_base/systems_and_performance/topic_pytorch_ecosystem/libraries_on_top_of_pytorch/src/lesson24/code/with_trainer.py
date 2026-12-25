import torch
from torch.optim.lr_scheduler import LambdaLR
from transformers import Trainer, TrainingArguments
from gpt import GPT
from hf_parts import Windows, WithLoss
from page import chars, optimiser_for

extra = {}        # section 4 finds what is missing here
torch.manual_seed(0)
model = WithLoss(GPT(len(chars)))
optimiser = optimiser_for(model)
args = TrainingArguments(
    output_dir="out", max_steps=150, use_cpu=True,
    per_device_train_batch_size=8, save_strategy="no",
    train_sampling_strategy="sequential", logging_steps=1,
    disable_tqdm=True, **extra)
trainer = Trainer(
    model=model, args=args, train_dataset=Windows(150),
    optimizers=(optimiser, LambdaLR(optimiser, lambda step: 1.0)))
trainer.train()
for step in (0, 1, 2, 10, 50, 149):
    log = trainer.state.log_history[step]
    print(f"step {step:3}  loss {log['loss']:.4f}")
