import sys
import torch
from build import load_mine

name = sys.argv[1]                     # first or mine
load_mine(name, name + ".cu")
square = getattr(torch.ops, name).square
side = torch.cuda.Stream()

for where, stream in [("PyTorch's usual stream", torch.cuda.default_stream()),
                      ("a stream of its own", side)]:
    x = torch.zeros(1000, device="cuda")
    wrong = []
    with torch.cuda.stream(stream):
        for k in range(1, 201):
            x.fill_(k)                 # all 1,000 numbers are now k
            y = square(x)              # so all should be k * k
            torch.cuda.synchronize()   # wait until the card is done
            y = y.cpu()                # look at it on the processor
            bad = y[y != k * k]
            if len(bad):
                wrong.append(k)
                last = f"{len(bad)} of 1000 numbers are {bad[0].item():.0f}, not {k * k}"
    print(f"{where}: wrong in {len(wrong)} of 200 rounds")
    if wrong:
        print("  rounds", *wrong)
        print(f"  round {wrong[-1]}: {last}")
