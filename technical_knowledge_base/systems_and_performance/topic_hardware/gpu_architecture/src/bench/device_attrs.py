import ctypes, json
rt = None
for n in ("libcudart.so", "libcudart.so.12", "libcudart.so.13"):
    try: rt = ctypes.CDLL(n); break
    except OSError: pass
if rt is None:
    import torch, glob, os
    p = glob.glob(os.path.join(os.path.dirname(torch.__file__), "..", "nvidia", "cuda_runtime", "lib", "libcudart.so*"))
    rt = ctypes.CDLL(p[0])
A = {"MaxBlocksPerMultiprocessor": 106, "MaxSharedMemoryPerMultiprocessor": 81, "MaxSharedMemoryPerBlockOptin": 97,
     "MaxThreadsPerMultiProcessor": 39, "MaxRegistersPerMultiprocessor": 82, "ReservedSharedMemoryPerBlock": 111, "MultiProcessorCount": 16}
out = {}
for k, a in A.items():
    v = ctypes.c_int(); r = rt.cudaDeviceGetAttribute(ctypes.byref(v), a, 0); out[k] = v.value if r == 0 else ("err", r)
print(json.dumps(out))
