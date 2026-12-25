"""Check that the built page embeds exactly the recorded data and that numbers written in prose match it.
Run after build.sh: python3 src/map/validate.py"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
html = open(os.path.join(HERE, "..", "..", "index.html"), encoding="utf-8").read()
data = open(os.path.join(HERE, "..", "parts", "34_js_map_0data.js"), encoding="utf-8").read()
assert data.strip().rstrip(";").split("window.MAPD=", 1)[1] in html, "page does not embed the generated data"
D = json.loads(data.split("window.MAPD=", 1)[1].rstrip().rstrip(";"))
I = os.path.join(HERE, "inputs")
scan = json.load(open(os.path.join(I, "source_scan.json"))); use = json.load(open(os.path.join(I, "source_use.json"))); deps = json.load(open(os.path.join(I, "source_deps.json")))
st = json.load(open(os.path.join(I, "checks", "stacks.json")))
fails = []
def eq(name, a, b):
    if a != b: fails.append(f"{name}: page says {a}, data says {b}")
# doors prose
d = D["doors"]
eq("plain frames to forward", 5, len(d["plain"]["fwd"]))
eq("lightning frames to forward", 31, len(d["lightning"]["fwd"]))
eq("HF frames added", 5, len(d["hf"]["fwd"]) - 4)
eq("accelerate 1-proc frames", len(d["plain"]["fwd"]) - 1, len(d["acc"]["fwd"]))
for k in ("lightning", "hf", "acc"): eq("losses " + k, d["plain"]["losses"], d[k]["losses"])
eq("losses equal recorded", d["plain"]["losses"], st["plain"]["losses"])
# prose counts in atlas text
F = lambda lib, k: scan[lib][k]["files"]
U = lambda lib, k: use[lib].get(k, {"files": 0})["files"]
P = lambda lib, k: deps[lib].get(k, 0)
born = lambda day: sum(1 for a in D["atlas"] if a["id"] == "functorch" or (a.get("first") and a["first"][0] <= day))
claims = [("axolotl transformers", 223, P("axolotl", "transformers")), ("axolotl peft", 51, P("axolotl", "peft")), ("axolotl accelerate", 47, P("axolotl", "accelerate")),
  ("axolotl trl", 23, P("axolotl", "trl")), ("axolotl fully_shard", 5, U("axolotl", "fsdp2")), ("unsloth transformers", 209, P("unsloth", "transformers")),
  ("unsloth triton", 124, P("unsloth", "triton")), ("unsloth compile", 29, U("unsloth", "compile")), ("unsloth library", 43, U("unsloth", "library")), ("unsloth torchao", 40, P("unsloth", "torchao")),
  ("verl megatron", 29, P("verl", "megatron")), ("verl vllm", 17, P("verl", "vllm")), ("verl sglang", 5, P("verl", "sglang")), ("verl ray", 42, P("verl", "ray")),
  ("trl vllm", 5, P("trl", "vllm")), ("transformers kernels", 5, P("transformers", "kernels")), ("nemo lightning", 80, P("nemo_toolkit", "lightning")),
  ("megatron TE", 48, P("megatron_core", "transformer_engine")), ("executorch export named", 108, F("executorch", "export")), ("executorch export", 46, U("executorch", "export")), ("titan fsdp2", 5, U("torchtitan", "fsdp2")), ("titan fsdp2 named", 19, F("torchtitan", "fsdp2")), ("titan pp", 18, U("torchtitan", "pp")), ("titan dcp", 16, U("torchtitan", "dcp")), ("titan flex", 12, U("torchtitan", "flex")), ("megatron fsdp2", 1, U("megatron_core", "fsdp2")), ("megatron fsdp2 named", 16, F("megatron_core", "fsdp2")),
  ("existed 2023-03-15", 25, born("2023-03-15")), ("existed 2025-01-01", 38, born("2025-01-01")), ("existed 2026-01-01", 42, born("2026-01-01")), ("composer fsdp1", 9, U("mosaicml", "fsdp1")),
  ("composer fsdp2", 1, U("mosaicml", "fsdp2")), ("liger afunc", 106, U("liger_kernel", "afunc")), ("deepspeed compile", 3, U("deepspeed", "compile")),
  ("deepspeed fsdp", 0, F("deepspeed", "fsdp1") + F("deepspeed", "fsdp2")), ("datasets any core api", 0, sum(v["files"] for v in scan["datasets"].values()))]
for n, a, b in claims: eq(n, a, b)
c = D["checks"]
pypi = json.load(open(os.path.join(I, "pypi.json")))
eq("megatron version in the chooser", "0.21.0", pypi["megatron-core"]["version"]); eq("vllm version in the chooser", "0.36.0", pypi["vllm"]["version"])
eq("peft trainable", c["peft"]["trainable_params"], c["peft"]["trainable_expected"])
eq("gpt2 params", c["gpt2"]["params"], 3186944)
eq("torchao quantized linears", 16, c["torchao"]["n_linear"] - 1)
# no leftover markers, no em dash, no private paths
tab = html[html.index('id="t-map"'):]
import getpass
for bad in ["/" + "Users/", "Users" + "-", getpass.getuser(), chr(0x2014), "NaN"]:
    if bad in tab: fails.append("found " + repr(bad))
print("FAIL\n" + "\n".join(fails) if fails else f"ok: {len(claims)+11} checks")
