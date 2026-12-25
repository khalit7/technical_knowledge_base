import torch
from alice import TableModel, batch, loss_of    # lesson 5's file

class Rounded(TableModel):
    def forward(self, x):
        return ((self.table * 4).round() / 4)[x]     # steps of 0.25

def run(which, steps, update=lambda model, opt: opt.step()):
    model = Rounded() if which == "C" else TableModel()
    opt = torch.optim.AdamW(model.parameters(), lr=0.03, weight_decay=0.0)
    if which == "B":
        model = TableModel()               # a fresh model, from zeros
    gen = torch.Generator().manual_seed(0)
    losses = []
    for step in range(steps):
        x, y = batch(gen)
        loss = loss_of(model, x, y)
        loss.backward()
        if which == "A":
            opt.zero_grad()                # clear, then update
        update(model, opt)
        if which != "A":
            opt.zero_grad()                # update, then clear
        losses.append(loss.item())
    return losses

if __name__ == "__main__":
    for which in ("unchanged", "A", "B", "C"):
        losses = run(which, 1000)
        print(f"{which:9} step 0: {losses[0]:.4f}  step 999: {losses[-1]:.4f}")
