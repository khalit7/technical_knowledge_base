# 1,000 times: a softmax, and the question whether something went wrong
import sys, time, torch

x = torch.randn(2048, 64, device="cuda")

def as_written():
    for turn in range(1000):
        y = torch.softmax(x, dim=-1)
        if y.isnan().any():                        # the guard
            print("nan in turn", turn)

def every_100th():
    for turn in range(1000):
        y = torch.softmax(x, dim=-1)
        if turn % 100 == 99 and y.isnan().any():   # ten questions in place of 1,000
            print("nan in turn", turn)

def no_guard():
    for turn in range(1000):
        y = torch.softmax(x, dim=-1)

if __name__ == "__main__":
    if "record" in sys.argv:                       # for the timeline: only the loop with the guard
        for repeat in range(3):
            as_written()
        sys.exit()
    for way in (as_written, every_100th, no_guard):
        times = []
        for repeat in range(24):
            torch.cuda.synchronize()
            start = time.perf_counter()
            way()
            torch.cuda.synchronize()
            times.append(time.perf_counter() - start)
        print(f"{way.__name__}: {sorted(times[3:])[10] * 1000:.2f} ms")
