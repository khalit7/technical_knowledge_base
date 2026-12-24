import os
import re
os.environ["TORCH_SHOW_CPP_STACKTRACES"] = "1"     # before import torch
import torch

NAMES = (r"_ops::\w+::\w+|VariableType::\w+|\w+_kernel_impl"
         r"|wrapper_(?:CPU|CompositeImplicitAutograd)_\w+")


def stops(call):                       # the stops of a call that fails
    try:
        call()
    except (RuntimeError, NotImplementedError) as err:
        text = str(err).replace("(anonymous namespace)::", "")
        found = []
        for line in reversed(text.splitlines()):       # first call first
            name = re.search(NAMES, line)
            if name and line.startswith("#") and name[0] not in found:
                found.append(name[0])
        return found
