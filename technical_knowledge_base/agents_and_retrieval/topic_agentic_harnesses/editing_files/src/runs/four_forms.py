"""The four calls of section 1: written by us, each applied to a copy of the tiny task's kiosk; all four must give the same file. Counts their tokens. No model runs.
usage: <venv of vLLM>/bin/python -B four_forms.py <folder of hands4.py>    Writes four_forms.json"""
import json, pathlib, shutil, subprocess, sys, tempfile
from transformers import AutoTokenizer
sys.path[:0] = [sys.argv[1], str(pathlib.Path(__file__).resolve().parents[3] / "src/world")]; import hands, hands4, os
START = pathlib.Path.home() / "kb_data/agents/world/tasks/five-cents/start"; F = "kiosk/money.py"; old = (START / F).read_text()
A, B = 'return f"{sign}{euros}.{rest}"', 'return f"{sign}{euros}.{rest:02d}"'; new = old.replace(A, B)
patch = f'--- a/{F}\n+++ b/{F}\n@@ -17,3 +17,3 @@\n     euros, rest = divmod(abs(cents), 100)\n-    {A}\n+    {B}\n '
CALLS = {"whole": ("write_file", {"path": F, "content": new}), "exact": ("edit_file", {"path": F, "old": A, "new": B}), "patch": ("apply_patch", {"patch": patch}), "shell": ("run_command", {"command": f"sed -i 's/{{rest}}/{{rest:02d}}/' {F}"})}
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True); out = {}
for k, (name, args) in CALLS.items():
    t = pathlib.Path(tempfile.mkdtemp()) / "p"; shutil.copytree(START, t); os.chdir(t)
    r = hands4.apply_patch(**args)[0] if k == "patch" else getattr(hands, name)(**args); assert (t / F).read_text() == new, (k, r); os.chdir("/"); shutil.rmtree(t.parent)
    text = f"<tool_call>\n<function={name}>\n" + "".join(f"<parameter={a}>\n{v}\n</parameter>\n" for a, v in args.items()) + "</function>\n</tool_call>"
    out[k] = {"name": name, "args": args, "tokens": len(tok.encode(text, add_special_tokens=False)), "answer": r}; print(k, out[k]["tokens"], r)
(pathlib.Path(__file__).parent / "four_forms.json").write_text(json.dumps(out, indent=1) + "\n")
