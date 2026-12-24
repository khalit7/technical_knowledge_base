import os
import torch
from trained import model, x

program = torch.export.export(model, (x,))
torch.export.save(program, "exported.pt2")   # overwrites exported.pt2
print(f"weights file  {os.path.getsize('gpt.pt'):,} bytes")
print(f"exported file {os.path.getsize('exported.pt2'):,} bytes")

lines = program.graph_module.code.strip().split("\n")
for line in lines[1:]:                       # without the list of inputs
    if "linear" in line or "embedding" in line:
        print(line.split(";")[0][:62].strip())
        if "linear_1 " in line:
            break
