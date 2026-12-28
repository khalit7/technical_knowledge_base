from setuptools import setup
from torch.utils.cpp_extension import CUDA_HOME, BuildExtension, CUDAExtension

setup(name="mine", version="0.1",
      ext_modules=[CUDAExtension(
          "mine_ops", ["mine.cu"],
          # comes before the other libraries, so it is found first
          extra_objects=[f"{CUDA_HOME}/lib/libcudart.so.13"])],
      cmdclass={"build_ext": BuildExtension})
