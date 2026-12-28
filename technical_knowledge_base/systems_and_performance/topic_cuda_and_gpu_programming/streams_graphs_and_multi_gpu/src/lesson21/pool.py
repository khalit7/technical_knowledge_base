import sys, torch
n = 16_777_216
agree, record = "agree" in sys.argv, "record" in sys.argv
batches = [torch.full((n,), float(b + 1)).pin_memory() for b in range(8)]
heavy = torch.ones(8192, 8192, device="cuda") / 8192
main = torch.cuda.current_stream()       # the default stream
copies = torch.cuda.Stream()
results = []

def work(x, m=heavy):                    # keeps the card busy, then uses x
    for _ in range(4):
        m = m @ heavy
    return x + 0 * m[0, 0]

work(torch.ones(n, device="cuda")); torch.cuda.synchronize()
for batch in batches:
    with torch.cuda.stream(copies):
        x = batch.to("cuda", non_blocking=True)
    if agree: main.wait_stream(copies)
    if record: x.record_stream(main)
    results.append(work(x))
    del x
torch.cuda.synchronize()
for b, y in enumerate(results):
    wrong = (y != b + 1).sum().item()
    print(f"batch {b + 1}: {wrong:,} wrong" + (f", for example {y[y != b + 1][-1].item():g}" if wrong else ""))
print(f"memory taken from the card: {torch.cuda.memory_reserved():,} bytes")
