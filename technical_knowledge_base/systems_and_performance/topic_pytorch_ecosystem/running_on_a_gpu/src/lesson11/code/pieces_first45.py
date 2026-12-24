import torch

total = torch.cuda.get_device_properties(0).total_memory
torch.cuda.set_per_process_memory_fraction(1e9 / total)  # 1,000 MB

def show(what):
    allocated = torch.cuda.memory_allocated() / 1e6
    reserved = torch.cuda.memory_reserved() / 1e6
    print(f"{what:18s} allocated {allocated:4.0f}   reserved {reserved:4.0f} MB")

kept = [torch.zeros(2_500_000, device="cuda") for _ in range(90)]  # 10 MB
show("90 tensors")
del kept[:45]  # drop the first 45
show("45 of them dropped")
big = torch.zeros(25_000_000, device="cuda")  # 100 MB
show("and the 100 MB")
