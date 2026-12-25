import lightning as L
import torch
from torch.optim.lr_scheduler import LambdaLR
from torch.utils.data import DataLoader
from gpt import GPT
from hf_parts import Windows
from page import chars, loss_of, optimiser_for


class Lit(L.LightningModule):
    def __init__(self):
        super().__init__()
        self.gpt, self.total = GPT(len(chars)), 0

    def training_step(self, pair, i):                   # 3
        loss = loss_of(self.gpt, pair["input_ids"], pair["labels"])
        self.total += loss.detach() / 2
        if i % 40 == 39:                                # 9
            total = self.trainer.strategy.reduce(self.total, reduce_op="mean")
            self.print(f"step {i // 2}  loss {total.item():.5f}")
        if i % 2 == 1:
            self.total = 0
        return loss

    def configure_optimizers(self):                     # 7
        optimiser = optimiser_for(self.gpt)
        plan = LambdaLR(optimiser, lambda s: min(1, (s + 1) / 10))
        return [optimiser], [{"scheduler": plan, "interval": "step"}]

    def configure_gradient_clipping(self, optimiser, *args, **kwargs):
        torch.nn.utils.clip_grad_norm_(self.gpt.parameters(), 1.0)  # 6


torch.manual_seed(0)
model, data = Lit(), Windows(60)
trainer = L.Trainer(
    max_steps=60, accelerator="cpu", devices=2,         # 2, 8
    precision="bf16-mixed", accumulate_grad_batches=2,  # 4, 5
    use_distributed_sampler=False, logger=False,
    enable_progress_bar=False, enable_model_summary=False)
rank, world = trainer.global_rank, trainer.world_size
order = [i for i in range(len(data)) if i // 2 % world == rank]
trainer.fit(model, DataLoader(data, batch_size=2, sampler=order))  # 1
