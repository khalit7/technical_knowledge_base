import json
import os
import platform
import torch
import torchao
from book import val_ids
from page import loss_of
from repaired import Checked
from shrink import eight
from torch.export import Dim
from trained import apart, model, x

# 1 freeze and compile, with the check of small sizes switched off
sizes = {0: Dim("texts", min=1, max=64), 1: Dim("places", min=1, max=64)}
program = torch.export.export(Checked(eight), (x,), dynamic_shapes=(sizes,))
torch._inductor.aoti_compile_and_package(     # overwrites shipped.pt2
    program, package_path=os.path.abspath("shipped.pt2"),
    inductor_configs={"aot_inductor.check_lowerbound": False})

os.environ["AOTI_RUNTIME_CHECK_INPUTS"] = "1"
package = torch._inductor.aoti_load_package("shipped.pt2")


def ask(batch):                               # the only way to the package
    if batch.numel() == 0:                    # it would end the process
        raise ValueError("empty input")
    return package(batch)


# 2 compare it on inputs that were not the example
other = val_ids[5000:5512].view(8, 64)
wrong = other.clone()
wrong[0, 0] = 70
tests = {"other text": other, "one text": other[:1].contiguous(),
         "1 character": other[:1, :1].contiguous(),
         "short": other[:3, :20].contiguous(),
         "most": val_ids[:4096].view(64, 64),
         "too long": val_ids[:130].view(2, 65),
         "empty": other[:, :0], "id 70": wrong,
         "turned": other.t().contiguous().t(), "slice": other[:, :32]}
for name, batch in tests.items():
    try:
        d = apart(ask(batch), model(batch))
        print(f"{name:12} at most {d:.3f} apart")
    except (RuntimeError, ValueError) as e:
        print(f"{name:12} refused: {str(e).splitlines()[0]}")

# 3 the loss on 64 held-out texts, before and after
before, after = val_ids[:4096].view(64, 64), val_ids[1:4097].view(64, 64)
for name, m in (("model", model), ("package", ask)):
    print(f"{name:12} loss {loss_of(m, before, after):.4f}")

# 4 the note that goes with the file
note = {"torch": torch.__version__, "torchao": torchao.__version__,
        "made on": platform.machine(), "input": "int64, (1-64, 1-64)",
        "example": x[0, :4].tolist(),         # later places change nothing
        "scores at place 0": ask(x)[0, 0, :3].tolist()}
json.dump(note, open("shipped.json", "w"))    # overwrites shipped.json
print(os.path.getsize("shipped.pt2"), note["scores at place 0"])
