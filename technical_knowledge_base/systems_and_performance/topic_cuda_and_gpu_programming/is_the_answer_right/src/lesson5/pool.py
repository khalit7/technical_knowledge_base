"""The write past the end inside PyTorch's store of card memory. Usage: python pool.py ./libpool.so"""
import ctypes, sys, torch
lib = ctypes.CDLL(sys.argv[1])
x = torch.full((512,), 3.0, device="cuda")
y = torch.zeros(384, device="cuda")
bias = torch.full((43,), 0.25, device="cuda")
lib.run_square(ctypes.c_void_p(x.data_ptr()), ctypes.c_void_p(y.data_ptr()), 384)
torch.cuda.synchronize()
print("wrong squares:", (y != 9).sum().item())
print("bias[0] was 0.25 and is now", bias[0].item())
