import torch
from fit import build, peak_mb
from turns import in_turns

def step_in_pieces(model, opt, x, y, pieces):
    for a, b in zip(x.chunk(pieces), y.chunk(pieces)):
        scores, loss = model(a, b)
        (loss / pieces).backward()     # the slopes add up in .grad
    opt.step()                         # one update for all pieces
    opt.zero_grad()

def prepare(pieces):
    M = build(batch_size=64)
    return lambda: step_in_pieces(*M, pieces)

if __name__ == "__main__":
    ways, top = (1, 2, 4, 8, 16), {}
    for pieces in ways:
        run = prepare(pieces)
        run()
        top[pieces] = peak_mb(run)
        del run
        torch.cuda.empty_cache()       # the next one starts clean
    for pieces, (ms, low, high) in in_turns(prepare, ways).items():
        print(f"{pieces:2} x {64 // pieces:2} windows   peak {top[pieces]:5.1f} MB   "
              f"{ms:5.2f} ms ({low:.2f} to {high:.2f})")
