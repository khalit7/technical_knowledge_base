"""Source excerpts quoted in the Advanced tab, cut from PyTorch at the v2.16.0 tag with their line numbers.   python3 quotes.py <dir holding the v2.16.0 files> > inputs/sources.json"""
import json
import sys

SRC = sys.argv[1]
URL = "https://github.com/pytorch/pytorch/blob/v2.16.0/"
Q = [("keyset", "aten/src/ATen/core/dispatch/DispatchKeyExtractor.h", 39, 48, "How the dispatcher computes a call's key set: the union of the inputs' keys, plus the thread's included keys, minus its excluded keys, minus fallthroughs."),
     ("tls_default", "c10/core/DispatchKeySet.h", 672, 689, "The thread-local defaults: ADInplaceOrView is switched on for every call, the Autocast keys are switched off until autocast is entered."),
     ("table", "aten/src/ATen/core/dispatch/OperatorEntry.cpp", 343, 372, "How one entry of an operator's dispatch table is chosen (the source's own comment, shortened at both ends)."),
     ("fallback", "aten/src/ATen/core/VariableFallbackKernel.cpp", 62, 105, "Boxed fallbacks: one function for every operator at the autograd keys; a fallthrough for ADInplaceOrView."),
     ("autocast", "aten/src/ATen/autocast_mode.cpp", 334, 356, "Autocast on the CPU: a fallthrough for every operator, then a kernel for each operator that should run in lower precision."),
     ("inference", "c10/core/InferenceMode.h", 54, 74, "What entering inference_mode changes: grad mode off, ADInplaceOrView no longer included, every autograd key excluded.")]
out = {}
for key, path, a, b, cap in Q:
    lines = open(f"{SRC}/{path}").read().split("\n")
    out[key] = {"file": path, "start": a, "end": b, "url": f"{URL}{path}#L{a}-L{b}", "caption": cap, "text": "\n".join(lines[a - 1:b])}
print(json.dumps(out, indent=1))
