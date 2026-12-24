import os
import subprocess
import sys
import torch
from repaired import Checked
from torch.export import Dim
from trained import apart, model, x

wrong = x.clone()
wrong[0, 0] = 70
below = x.clone()
below[0, 0] = -1
tests = {"turned table": x.t().contiguous().t(), "slice": x[:, :32],
         "4-byte numbers": x.int(), "empty text": x[:, :0].clone(),
         "100 characters": torch.zeros(8, 100, dtype=torch.long),
         "one text": x[:1].clone(), "id 70": wrong, "id -1": below}


def one_call(file, name):                    # runs in a process of its own
    package = torch._inductor.aoti_load_package(file)
    try:
        scores = package(tests[name])
    except RuntimeError as e:
        print("refused:", str(e).splitlines()[0])
    else:
        print(f"answers, {apart(scores, model(tests[name])):.6f} apart")


if len(sys.argv) > 1:
    one_call(*sys.argv[1:])
    sys.exit()

sizes = {0: Dim("texts", min=1, max=64), 1: Dim("places", min=1, max=64)}
program = torch.export.export(Checked(model), (x,), dynamic_shapes=(sizes,))
torch._inductor.aoti_compile_and_package(    # overwrites guarded.pt2
    program, package_path=os.path.abspath("guarded.pt2"))
for file, names in (("package.pt2", tests), ("guarded.pt2", ("id 70", "id -1"))):
    for name in names:
        print(f"\n{file}, {name}")
        for check in "01":
            r = subprocess.run([sys.executable, __file__, file, name],
                               capture_output=True, text=True,
                               env={**os.environ, "AOTI_RUNTIME_CHECK_INPUTS": check})
            print(" check", ("off:", "on: ")[int(check)],
                  r.stdout.strip() or f"process ended, code {r.returncode}")
