"""Lesson 11: the machine code that NVRTC makes of the two kernels of in_text_steps.py, written to "input.cubin" and "in the text.cubin" in the current folder."""
import os, re
import torch
from torch.cuda._utils import _nvrtc_compile
here = os.path.dirname(os.path.realpath(__file__)); SRC = re.search(r'SRC = """([\s\S]*?)"""', open(here + "/in_text_steps.py").read())[1]
torch.zeros(1).cuda()
for name, text in (("input", SRC % (", int steps", "steps")), ("in the text", SRC % ("", "500"))):
    code = _nvrtc_compile(text, "fade")[0]; assert code[:4] == b"\x7fELF"          # machine code, not PTX
    open(name + ".cubin", "wb").write(code)
