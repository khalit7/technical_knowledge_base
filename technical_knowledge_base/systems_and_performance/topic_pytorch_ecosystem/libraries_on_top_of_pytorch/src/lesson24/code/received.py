import torch
from torch.optim.lr_scheduler import LambdaLR
from transformers import Trainer, TrainingArguments
from gpt import GPT
from hf_parts import Windows, WithLoss
from page import batch, chars, loss_of, optimiser_for


def new_run(name):
    torch.manual_seed(0)
    model = GPT(len(chars))
    optimiser = optimiser_for(model)

    def look(optimiser, args, kwargs):       # before each update
        slopes = [p.grad for p in model.parameters()]
        length = torch.nn.utils.get_total_norm(slopes)
        print(f"{name:8} the update gets length {length:.2f}")

    optimiser.register_step_pre_hook(look)
    return model, optimiser


model, optimiser = new_run("mine")
for step in range(3):
    loss_of(model, *batch(step)).backward()
    optimiser.step()
    optimiser.zero_grad()

model, optimiser = new_run("Trainer")
args = TrainingArguments(
    output_dir="out", max_steps=3, use_cpu=True, save_strategy="no",
    train_sampling_strategy="sequential", disable_tqdm=True)
Trainer(model=WithLoss(model), args=args, train_dataset=Windows(3),
        optimizers=(optimiser, LambdaLR(optimiser, lambda s: 1.0))
        ).train()
