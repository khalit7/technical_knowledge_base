import torch
from loop import new_run, run_steps

torch.set_num_threads(4)
for exact in (False, True):
    torch.use_deterministic_algorithms(exact)
    first = run_steps(*new_run(), 1000)
    again = run_steps(*new_run(), 1000)
    differ = [i for i in range(1000) if first[i] != again[i]]
    print(f"{exact}: {len(differ)} of 1000 losses differ")
    if differ:
        i = differ[0]
        print(f"  the first at step {i}: {first[i]} and {again[i]}")
