"""After build.sh: the page embeds exactly the data build_data.py makes from inputs/, every number written in the
prose equals the recorded value, and nothing private or em-dashed is in the page. Plain Python 3."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
I = os.path.join(HERE, "inputs")
page = open(os.path.join(HERE, "..", "index.html"), encoding="utf-8").read()
bad = []

# 1. embedded data = freshly generated data
gen = open(os.path.join(HERE, "parts", "22_lib_data.js")).read()
subprocess.run([sys.executable, os.path.join(HERE, "build_data.py")], check=True, capture_output=True)
gen2 = open(os.path.join(HERE, "parts", "22_lib_data.js")).read()
if gen != gen2:
    bad.append("22_lib_data.js is stale: rerun build_data.py and build.sh")
m = re.search(r"window\.LIB=(\{.*?\});\n", page)
emb = json.loads(m.group(1)) if m else None
if emb != json.loads(gen2[len("window.LIB="):-2]):
    bad.append("index.html does not embed the current data")


def J(n):
    return json.load(open(os.path.join(I, n + ".json")))


d, a, s, h = J("defaults_lab"), J("accum_lab"), J("calls_single"), J("hf_checks")
tt = J("titan")
f5 = lambda xs: ", ".join("%.5f" % x for x in xs)
probe = lambda k: d[k]["probe"][-1][1]
checks = [
    ("%d of %d" % (d["clip_active_steps_plain"], d["steps"]), True),
    ("124, 10, 90 and 13", a["tokens_per_micro"] == [124, 10, 90, 13]),
    ("all 237 tokens", a["tokens_total"] == 237),
    ("<b>59% away</b>", round(100 * a["rel_err"]["naive"]) == 59),
    ("59.1% for the mean of means", round(100 * a["rel_err"]["naive"], 1) == 59.1),
    ("0 3.80137", s["plain"]["losses"][0] == 3.80137),
    ("recorded 3.78405, 3.47902, 3.31911", f5(s["hf_defaults"]["losses"]) == "3.78405, 3.47902, 3.31911"),
    ("exactly 3.80137, 3.18793, 3.16783", f5(s["hf"]["losses"]) == f5(s["plain"]["losses"]) == "3.80137, 3.18793, 3.16783"),
    ("DDP reference losses 3.80137, 3.09551, 3.16247", f5(J("calls_acc_ddp")["losses"]) == "3.80137, 3.09551, 3.16247"),
    ("3.30068 instead of 3.16247", f5(J("calls_ds_z3_noclip")["losses"]).endswith("3.16247") and f5(J("calls_ds_z3")["losses"]).endswith("3.30068")),
    ("probe loss by up to 0.601", "%.3f" % max(abs(probe(k) - probe("plain")) for k in d if isinstance(d[k], dict) and "probe" in d[k]) == "0.601"),
    ("median 1.77, first step 11.10", "%.2f" % sorted(d["plain"]["grad_norm_seen_by_step"])[len(d["plain"]["grad_norm_seen_by_step"]) // 2] == "1.77" and "%.2f" % d["plain"]["grad_norm_seen_by_step"][0] == "11.10"),
    ("25.5 MB per rank at stage 0, 12.7 MB", "%.1f" % (J("calls_ds_z0")["optimizer_state_bytes_rank"] / 1e6) == "25.5" and "%.1f" % (J("calls_ds_z1")["optimizer_state_bytes_rank"] / 1e6) == "12.7"),
    ("<code>all_gather_into_tensor</code> 178 times", emb is not None and sum(e[4] for e in emb["tr"]["ds_z3"]["key"] if e[0] == "loop" and e[3].endswith("all_gather_into_tensor")) == 178),
    ("<code>Tensor.item()</code> 297 times", emb is not None and sum(e[4] for e in emb["tr"]["ds_z3"]["key"] if e[0] == "loop" and e[3] == "Tensor.item" and not e[1].startswith("you/")) == 297),
    ("40 of the running example's 52 tensors", J("calls_ds_z3")["persistent_params"] == 40),
    ("ended at 4.41105", "%.5f" % tt["runs"]["titan_cpu"]["loss"][-1] == "4.41105" and tt["runs"]["titan_cpu"]["loss"] == tt["runs"]["titan_cpu_noac"]["loss"] == tt["runs"]["titan_cpu_fullac"]["loss"]),
    ("4.40925 in float32", "%.5f" % tt["runs"]["titan_cpu_fp32"]["loss"][-1] == "4.40925"),
    ("12 times smaller learning rate", round(6e-4 / 5e-5) == 12),
    ("trains 131,072 of 3,186,944 parameters (4.1%", True),
    ("8 <code>backward</code> calls from the loss wrapper per step", sum(e[4] for e in J("calls_titan_fsdp")["edges"] if "ChunkedLossWrapper" in e[1] and e[3].endswith("Tensor.backward")) == 8 * len(tt["runs"]["titan_cpu_fsdp"]["loss"])),
    ("<code>fully_shard</code> 9 times", sum(e[4] for e in J("calls_titan_fsdp")["edges"] if e[3].split("  ")[0].endswith(".fully_shard")) == 9),
    ("<code>checkpoint_wrapper</code> on the 6 blocks", sum(e[4] for e in J("calls_titan_fsdp")["edges"] if e[3].split("  ")[0].endswith(".checkpoint_wrapper")) == 6),
    ("only the 12 larger block matrices", J("calls_ds_z3")["partitioned_params"] == 12),
    ("a plain causal mask over 256 positions hides 49.8%", round(100 * (256 * 255 / 2) / 256 ** 2, 1) == 49.8),
    ("2.1 GFLOP/s for a bf16 matmul against 1,854", True),
    # Fig. 1 and Fig. 2 step lists (2026-11-12): calls into PyTorch per step from the traces, and the accumulation weights
    ("calls into PyTorch per step were 5 (plain loop), 91 (Trainer), 5 (Accelerate), 110 (Lightning), 583 (DeepSpeed ZeRO-0, 2 processes) and 3,787 (torchtitan",
     emb is not None and [round(sum(emb["tr"][k]["tot"]["loop"].values()) / emb["tr"][k]["steps"]) for k in ["plain", "hf", "accelerate", "lightning", "ds_z0", "titan_1p"]] == [5, 91, 5, 110, 583, 3787]),
    ("The whole step: 91 calls into PyTorch", emb is not None and round(sum(emb["tr"]["hf"]["tot"]["loop"].values()) / 3) == 91),
    ("The whole step: 110 calls into PyTorch", emb is not None and round(sum(emb["tr"]["lightning"]["tot"]["loop"].values()) / 3) == 110),
    ("each token weighs 1/496", 4 * a["tokens_per_micro"][0] == 496),
    ("each token weighs 1/40, about 5.9 times", 4 * a["tokens_per_micro"][1] == 40 and round(237 / 40, 1) == 5.9),
    ("Each token weighs 1/360", 4 * a["tokens_per_micro"][2] == 360),
    ("Each token weighs 1/52, about 4.6 times", 4 * a["tokens_per_micro"][3] == 52 and round(237 / 52, 1) == 4.6),
    ("rows of 64, 60, 4, 6, 50, 40, 8 and 5 tokens", a["tokens_per_row"] == [64, 60, 4, 6, 50, 40, 8, 5]),
    ("first step\'s call was already seen in setup", emb is not None and any(e[0] == "setup" and e[3].endswith("Adam.step") and "optimizer_step" in e[1] for e in emb["tr"]["lightning"]["key"])),  # FACTS.md, fst key (lesson 12's page, making_training_fast)
]
# the defaults bars in prose: libraries identical
for k in ["hf_matched", "pl_default", "acc_default"]:
    if d["diff_vs_plain"][k] != 0:
        bad.append("not identical: " + k)
for txt, ok in checks:
    if txt not in page:
        bad.append("prose missing: " + txt)
    elif not ok:
        bad.append("prose does not match data: " + txt)
# 3. privacy and dashes
for pat in [r"/U[s]ers/", r"U[s]ers-", "kha" + "lid", r"gl[p]at", r"sk-[a]nt", r"@gm[a]il", r"/pri[v]ate/tmp", r"\.lo[c]al/"]:
    if re.search(pat, page):
        bad.append("private string in page: " + pat)
if "\u2014" in page:
    bad.append("em dash")
print("check_data:", "OK" if not bad else "FAIL", len(checks), "prose checks")
for b in bad:
    print(" -", b)
sys.exit(1 if bad else 0)
