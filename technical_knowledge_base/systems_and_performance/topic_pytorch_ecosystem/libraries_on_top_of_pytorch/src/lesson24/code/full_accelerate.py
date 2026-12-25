import torch
from accelerate import Accelerator
from torch.optim.lr_scheduler import LambdaLR
from torch.utils.data import DataLoader
from gpt import GPT
from hf_parts import Windows
from page import chars, loss_of, optimiser_for

accelerator = Accelerator(cpu=True, mixed_precision="bf16",
                          gradient_accumulation_steps=2)
torch.manual_seed(0)
model = GPT(len(chars))
optimiser = optimiser_for(model)
plan = LambdaLR(optimiser, lambda s: min(1, (s + 1) / 10))
loader = DataLoader(Windows(60), batch_size=2)          # 1
model, optimiser, loader = accelerator.prepare(
    model, optimiser, loader)
accelerator.register_for_checkpointing(plan)            # 10

step, total = 0, 0
for pair in loader:
    with accelerator.accumulate(model):
        loss = loss_of(model, pair["input_ids"], pair["labels"])
        accelerator.backward(loss)
        total += loss.detach() / 2
        if accelerator.sync_gradients:         # the last piece
            accelerator.clip_grad_norm_(model.parameters(), 1.0)
            optimiser.step()
            plan.step()
            optimiser.zero_grad()
            total = accelerator.reduce(total, "mean")
            if step % 20 == 19:
                accelerator.print(
                    f"step {step}  loss {total.item():.5f}")
                accelerator.save_state("out")
            step, total = step + 1, 0
