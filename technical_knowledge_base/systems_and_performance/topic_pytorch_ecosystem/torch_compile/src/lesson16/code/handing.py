import statistics
import time
import torch
from model import GPTConfig, get_batch, make_model
from timing import wait

for windows in [8, 256]:
    config = GPTConfig(batch_size=windows)
    x, y = get_batch(config, 0, "cuda")
    for name in ["as usual", "compiled"]:
        model = make_model(config, "cuda")
        opt = torch.optim.AdamW(model.parameters(), lr=6e-4)
        if name == "compiled":
            model = torch.compile(model)
        python, card = [], []
        for i in range(230):
            wait()
            start = time.perf_counter()
            model(x, y)[1].backward()
            python.append(1000 * (time.perf_counter() - start))   # Python is done
            wait()
            card.append(1000 * (time.perf_counter() - start))     # the card is done
            opt.step()
            opt.zero_grad()
        print(f"{windows} windows, {name}: Python done after {statistics.median(python[30:]):.2f} ms, "
              f"the card after {statistics.median(card[30:]):.2f} ms")
