from fit import build, peak_mb, step
from turns import in_turns

def prepare(again):
    M = build(batch_size=64, checkpoint=again)
    return lambda: step(*M)

for again in (False, True):
    model, opt, x, y = build(batch_size=64, checkpoint=again)
    loss = model(x, y)[1].item()
    step(model, opt, x, y)
    top = peak_mb(lambda: step(model, opt, x, y))
    print(f"checkpoint={again!s:6} loss {loss:.4f}   peak {top:5.1f} MB")
    del model, opt, x, y

for again, (ms, low, high) in in_turns(prepare, (False, True)).items():
    print(f"checkpoint={again!s:6} {ms:.2f} ms ({low:.2f} to {high:.2f})")
