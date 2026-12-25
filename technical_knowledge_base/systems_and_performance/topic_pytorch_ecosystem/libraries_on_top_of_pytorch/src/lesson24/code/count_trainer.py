import sys
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.optim.lr_scheduler import LambdaLR
from transformers import Trainer, TrainingArguments
from gpt import GPT
from page import chars, optimiser_for
from unequal import away, length, unequal_windows


class Counts(nn.Module):
    def __init__(self, gpt):
        super().__init__()
        self.gpt = gpt

    def forward(self, input_ids, labels,
                num_items_in_batch=None, **kwargs):   # both are needed
        scores = self.gpt(input_ids).flatten(0, 1)
        if num_items_in_batch is None:    # called without the Trainer
            return {"loss": F.cross_entropy(scores, labels.flatten())}
        total = F.cross_entropy(scores, labels.flatten(),
                                reduction="sum")
        return {"loss": total / num_items_in_batch}


class NamedOnly(Counts):                              # no **kwargs
    def forward(self, input_ids, labels, num_items_in_batch=None):
        return super().forward(input_ids, labels, num_items_in_batch)


class PlainMean(Counts):                              # takes it, and
    def forward(self, input_ids, labels, **kwargs):   # does not divide
        return super().forward(input_ids, labels)


for kind in (NamedOnly, Counts, PlainMean):
    torch.manual_seed(0)
    model = GPT(len(chars))
    optimiser = optimiser_for(model)
    args = TrainingArguments(
        output_dir="out", max_steps=1, use_cpu=True, save_strategy="no",
        per_device_train_batch_size=2, disable_tqdm=True,
        gradient_accumulation_steps=int(sys.argv[1]),  # per process
        train_sampling_strategy="sequential", max_grad_norm=0)
    trainer = Trainer(
        model=kind(model), args=args, train_dataset=unequal_windows(),
        optimizers=(optimiser, LambdaLR(optimiser, lambda step: 1.0)))
    seen = []
    optimiser.register_step_pre_hook(
        lambda *args: seen.append(
            f"{away(model):>12}  {length(model)}"))
    trainer.train()
    if trainer.is_world_process_zero():
        gets = trainer.model_accepts_loss_kwargs
        print(f"{kind.__name__:9} gets the count: {gets!s:5} {seen[0]}")
