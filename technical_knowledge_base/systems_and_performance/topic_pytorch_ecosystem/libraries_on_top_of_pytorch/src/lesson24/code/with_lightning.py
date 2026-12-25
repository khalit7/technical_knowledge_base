import lightning as L
import torch
from torch.utils.data import DataLoader
from gpt import GPT
from page import batch, chars, loss_of, optimiser_for


class Lit(L.LightningModule):
    def __init__(self):
        super().__init__()
        self.gpt = GPT(len(chars))

    def training_step(self, pair, step):
        loss = loss_of(self.gpt, *pair)
        if step in (0, 1, 2, 10, 50, 149):
            print(f"step {step:3}  loss {loss.item():.4f}")
        return loss

    def configure_optimizers(self):
        return optimiser_for(self.gpt)


torch.manual_seed(0)
model = Lit()
batches = [batch(step) for step in range(150)]
trainer = L.Trainer(
    max_steps=150, accelerator="cpu", logger=False,
    enable_checkpointing=False, enable_progress_bar=False,
    enable_model_summary=False)
trainer.fit(model, DataLoader(batches, batch_size=None))
