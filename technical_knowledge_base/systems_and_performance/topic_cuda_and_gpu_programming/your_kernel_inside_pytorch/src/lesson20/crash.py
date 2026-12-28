"""sometimes.py with the first bridge, but the wrong numbers are looked for on the card (y[y != k * k] needs temporary memory from the pool). With an argument: wait for the card after the search as well."""
import sys
import torch
from build import load_mine

name = "mine" if "mine" in sys.argv else "first"; END = "wait" in sys.argv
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
            bad = y[y != k * k]
            if END: torch.cuda.synchronize()
            if len(bad):
                wrong.append(k)
                last = f"{len(bad)} of 1000 numbers are {bad[0].item():.0f}, not {k * k}"
    print(f"{where}: wrong in {len(wrong)} of 200 rounds")
    if wrong:
        print("  rounds", *wrong)
        print(f"  round {wrong[-1]}: {last}")
