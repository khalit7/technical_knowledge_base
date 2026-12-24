import torch
from gpt import GPT
from page import loss_of, optimiser_for
from book import batch, chars, evaluate


def train(model, steps):
    optimiser = optimiser_for(model)
    gen = torch.Generator().manual_seed(0)
    print(f"before          {evaluate(model):.4f}")
    for step in range(steps):
        x, y = batch(gen)
        loss_of(model, x, y).backward()
        optimiser.step()
        optimiser.zero_grad()
        if step + 1 in (300, 600):
            print(f"after {step + 1} steps {evaluate(model):.4f}")


@torch.no_grad()
def write(model, start, n):
    model.eval()
    x = torch.tensor([[chars.index(c) for c in start]])  # (1, 6)
    for _ in range(n):
        scores = model(x[:, -64:])[:, -1]             # last: (1, 65)
        p = scores.softmax(dim=-1)                    # 65 probabilities
        new = torch.multinomial(p, 1)                 # draw one: (1, 1)
        x = torch.cat([x, new], dim=1)                # one longer
    return "".join(chars[i] for i in x[0])


if __name__ == "__main__":
    torch.manual_seed(0)
    model = GPT(V=65)
    train(model, 600)
    torch.manual_seed(0)
    print(write(model, "Alice ", 200))
