import os
import torch
from trained import apart, model, x

program = torch.export.load("flexible.pt2")
torch._inductor.aoti_compile_and_package(     # overwrites package.pt2
    program, package_path=os.path.abspath("package.pt2"))
package = torch._inductor.aoti_load_package("package.pt2")
print(f"{os.path.getsize('package.pt2'):,} bytes")
print(f"apart by {apart(package(x), model(x)):.7f}")
