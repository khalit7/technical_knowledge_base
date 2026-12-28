# Lesson 21, section 7: how many places does the pool use for the batch, with and without record_stream, for loops of 8 to 32 batches? And: does the default stream order PyTorch's own streams?
import ctypes, sys, time, torch
n, heavy = 16_777_216, torch.ones(8192, 8192, device="cuda") / 8192; main, copies = torch.cuda.current_stream(), torch.cuda.Stream(); batch = torch.ones(n).pin_memory()
def work(x, m=heavy):
    for _ in range(4): m = m @ heavy
    return x[:1] + 0 * m[0, 0]
work(torch.ones(n, device="cuda")); torch.cuda.synchronize()
for record in (False, True):
    for loops in (8, 16, 32):
        places = set(); torch.cuda.synchronize()
        for _ in range(loops):
            with torch.cuda.stream(copies): x = batch.to("cuda", non_blocking=True)
            main.wait_stream(copies)
            if record: x.record_stream(main)
            work(x); places.add(x.data_ptr()); del x
        torch.cuda.synchronize(); print(f"record_stream {record}, {loops} batches | {len(places)} places"); torch.cuda.empty_cache()
print(f"main is the default stream | {main == torch.cuda.default_stream()}")
lib = ctypes.CDLL([l.split()[-1] for l in open("/proc/self/maps") if "libcudart" in l][0]); flag = ctypes.c_uint(9); lib.cudaStreamGetFlags(ctypes.c_void_p(copies.cuda_stream), ctypes.byref(flag)); print(f"flags of torch.cuda.Stream() | {flag.value} (1 is cudaStreamNonBlocking)")
small, there = torch.ones(1024).pin_memory(), torch.empty(1024, device="cuda")
for _ in range(2):
    torch.cuda.synchronize(); a = time.perf_counter(); work(there); 
    with torch.cuda.stream(copies): there.copy_(small, non_blocking=True)
    copies.synchronize(); b = time.perf_counter(); torch.cuda.synchronize(); print(f"a copy in its own stream done after {(b - a) * 1e6:.0f} us, the default stream after {(time.perf_counter() - a) * 1e6:.0f} us")
