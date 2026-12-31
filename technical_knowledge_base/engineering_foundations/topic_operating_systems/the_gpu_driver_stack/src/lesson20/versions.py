"""On the PC: which version does each floor have? Only reads files and asks the compiler for its name; the card is not touched."""
import os, re, subprocess, sys
torch = sys.argv[1]                                        # the folder of PyTorch
v = open(f'{torch}/version.py').read()
print('PyTorch            ', re.search(r"__version__ = '([^'+]+)", v)[1])
print('made for CUDA      ', re.search(r"cuda[^=\n]*= '([^']+)", v)[1])
print('libcuda.so.1 is    ', os.readlink('/usr/lib/x86_64-linux-gnu/libcuda.so.1'))
print('kernel module      ', open('/sys/module/nvidia/version').read().strip())
print('compiler nvcc      ', re.search(r'release ([\d.]+)', subprocess.run(['nvcc', '--version'], capture_output=True, text=True).stdout)[1])
n = lambda p: f'{os.major(os.stat(p).st_rdev)}, {os.minor(os.stat(p).st_rdev)}'   # stat only: does not open the file
for p in ('/dev/nvidia0', '/dev/nvidia1', '/dev/nvidiactl', '/dev/nvidia-uvm'): print(f'{p:19}', n(p))
