import os
import torch
from trained import x

os.environ["AOTI_RUNTIME_CHECK_INPUTS"] = "1"   # before the first call
package = torch._inductor.aoti_load_package("package.pt2")
tests = {"x": x, "turned": x.t().contiguous().t(), "slice": x[:, :32],
         "whole numbers of 4 bytes": x.int(), "one text": x[:1]}
for name, batch in tests.items():
    try:
        print(f"{name}: {tuple(package(batch).shape)}")
    except RuntimeError as e:
        print(f"{name}: {str(e).splitlines()[0]}")
