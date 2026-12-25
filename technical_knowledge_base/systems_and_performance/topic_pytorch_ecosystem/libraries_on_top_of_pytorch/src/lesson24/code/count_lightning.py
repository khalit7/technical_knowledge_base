import lightning as L
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader
from gpt import GPT
from page import chars, optimiser_for
from unequal import away, unequal_windows

N, P = 2, 2                                 # pieces, processes


class Lit(L.LightningModule):
    def __init__(self):
        super().__init__()
        self.gpt = GPT(len(chars))

    def training_step(self, piece, i):
        scores = self.gpt(piece["input_ids"]).flatten(0, 1)
        total = F.cross_entropy(scores, piece["labels"].flatten(),
                                reduction="sum")
        return total * N * P / piece["count"]

    def on_before_optimizer_step(self, optimiser):
        self.print(away(self.gpt))

    def configure_optimizers(self):
        return optimiser_for(self.gpt)


torch.manual_seed(0)
model, data = Lit(), unequal_windows()
trainer = L.Trainer(
    max_steps=1, accelerator="cpu", devices=P, logger=False,
    accumulate_grad_batches=N, use_distributed_sampler=False,
    enable_checkpointing=False, enable_progress_bar=False,
    enable_model_summary=False)
pieces = [{k: torch.stack([a[k], b[k]]) for k in a}
          for a, b in zip(data[::2], data[1::2])]
count = sum((p["labels"] != -100).sum() for p in pieces)
mine = [p | {"count": count} for p in pieces][trainer.global_rank::P]
trainer.fit(model, DataLoader(mine, batch_size=None))
