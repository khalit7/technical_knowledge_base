import torch
from torch.utils.cpp_extension import CUDA_HOME, load


def load_mine(name, file):
    """Builds a .cu file (once) and loads its operators."""
    load(name, [file], is_python_module=False,
         extra_cuda_cflags=["-O3"],     # for the bridge; the kernel has it anyway
         # by its full name: the library that PyTorch itself uses
         extra_ldflags=[f"-L{CUDA_HOME}/lib", "-l:libcudart.so.13"])
