"""The slots that come from the whole runs: tables of section 5 and of the Advanced tab. Used by build_lesson.py."""
import json, pathlib, re
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text())
LINES, NAME = (45, 139, 296, 536), {"whole": "whole file", "exact": "old and new text", "patch": "patch", "shell": "commands only"}
def row(*c): return "<tr><td>" + "</td><td class=\"n\">".join(str(x) for x in c) + "</td></tr>"
def more(A, C, say, e, n):
    B, G = J("out_b.json"), J("out_replay_patch_b.json"); src = (S / "runs/run_a.py").read_text(); patch = re.search(r'PATCH = """(.*?)"""', src, re.S)[1]
    V = {"PATCHTOOL": e(patch), "TOOLROWS": "\n".join(f"<tr><td>{a}</td><td><code>{b}</code></td><td>{c}</td></tr>" for a, b, c in [
        ("whole file", "write_file", "Write a whole file. An existing file is replaced."), ("old and new text", "edit_file", "Replace one piece of a file. The old text must be in the file exactly once."),
        ("patch", "apply_patch", "the text below"), ("commands only", "run_command", "Run a shell command in the project folder and get what it prints.")]),
        "A2ROWS": "\n".join(row(NAME[f], l, d["accepted"], d["works"], d["only_that_line"], n(d["tokens"]), f"{d['seconds']:.1f}") for f in ("whole", "exact", "patch") for l in LINES for d in [B[f"{f} {l}"]]),
        "SHELLNOTE": f"{sum(B[f'shell {l}']['accepted'] for l in LINES)} of 80 replies changed the file",
        "A3ROWS": "\n".join(row(a, sum(x[k]["ok"] for x in G), sum(x[k]["ok"] and bool(x[k]["works"]) for x in G) if k != "git" else GITW) for a, k, GITW in [("<code>git apply</code>", "git", sum(x["git"]["ok"] and bool(x["recount"].get("works")) for x in G)), ("<code>git apply --recount</code>, which ignores the counts", "recount", 0), ("GNU <code>patch</code>", "gnu", 0)])}
    r1 = lambda x: f"{int(abs(x) + .5) * (1 if x >= 0 else -1)}"; T = lambda k: NAME[k.split("_")[0]] + (", with check" if "_" in k else "")
    V["A1ROWS"] = "\n".join(row(T(k), A[k]["solved"], " to ".join(r1(100 * x) for x in A[k]["range"]), f"{A[k].get('refused', 0)} of {A[k]['asked']}" if "asked" in A[k] else "", A[k].get("changed by a command", 0), A[k]["runs_with_break"], A[k]["broken_at_end"], n(A[k]["median_out"]), n(A[k]["median_in"])) for k in ("whole", "exact", "patch", "shell", "whole_check", "exact_check", "patch_check", "shell_check"))
    V["A1COMP"] = "\n".join(row(f"{T(c['a'])} against {T(c['b'])}", r1(c["points"]), " to ".join(r1(x) for x in c["range"])) for c in A["compared"])
    return V
