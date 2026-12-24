from collections import Counter
import torch


def slot(op, key):                 # what stands in this slot?
    for line in torch._C._dispatch_dump_table(op).splitlines():
        if line.startswith(key + ":"):
            return line.rsplit("[", 1)[1][:-1]
    return "empty"


ops = [n for n in torch._C._dispatch_get_all_op_names()
       if n.startswith("aten::")]
print(len(ops), "operators")
for key in ("CPU", "CUDA", "SparseCPU", "AutogradCPU"):
    print(key, dict(Counter(slot(op, key) for op in ops).most_common()))
