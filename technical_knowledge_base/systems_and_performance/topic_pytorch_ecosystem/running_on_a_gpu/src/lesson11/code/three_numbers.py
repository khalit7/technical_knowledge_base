import torch

def show(what):
    allocated = torch.cuda.memory_allocated() / 1e6
    reserved = torch.cuda.memory_reserved() / 1e6
    free, total = torch.cuda.mem_get_info()
    print(f"{what:20s}{allocated:8.0f}{reserved:10.0f}{free / 1e6:10.0f}")

print("in MB               allocated  reserved  free")
show("at the start")
a = torch.zeros(250_000_000, device="cuda")  # 4 bytes each: 1,000 MB
show("a is made")
del a
show("after del a")
a = torch.zeros(250_000_000, device="cuda")
show("a is made again")
del a
torch.cuda.empty_cache()
show("after empty_cache")
