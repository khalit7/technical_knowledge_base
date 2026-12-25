"""The replies quoted on the page, cut out of the kept records. Writes examples.json. No model."""
import json, pathlib, re
H = pathlib.Path(__file__).resolve().parent
def rec(n): return [json.loads(l) for l in open(H / f"records/{n}_test.jsonl")]
def one(n, t, r): return next(x["text"] for x in rec(n) if (x["task"], x["run"]) == (t, r))
strip = lambda s: re.sub(r"^<think>\s*</think>\s*", "", s).strip()
g = one("nostop", "five-cents", 1); a = g.index("</tool_call>") + 12; second = g.index("</tool_call>", a) + 12
f = strip(one("rawfree", "five-cents", 5)); line = 'return f"${amount:.2f}"'; j = f.rindex("RESULT", 0, f.index(line)); call = 'CALL {"name": "read_file", "arguments": {"path": "kiosk/money.py"}}'
block = f[j:f.index("```", f.index(line)) + 3]; then = "(Wait, if the current code is"; k = f.index(then); then = f[k:f.index("Let's re-read", k)].strip() + " ..."
multi = [(r["task"], r["run"], r["text"]) for r in rec("trained") if len(re.findall("<function=", r["text"])) == 2 and "README.md" in r["text"] and "RULES.md" in r["text"] and r["text"].strip().startswith("<tool_call>")]
t = sorted(multi)[0]; print(len(multi), t[:2])
out = {"five": [strip(one("words", "five-cents", r)) for r in range(1, 6)], "goon": g[a:second].strip() + "\n...", "rawfree": call + "\n\n" + block, "rawfree_keep": len(block.split("\n")), "rawfree_line": line, "rawfree_then": then, "two": t[2].replace("<|im_end|>", "").strip(), "two_from": t[:2]}
json.dump(out, open(H / "examples.json", "w"), indent=1); print(json.dumps(out, indent=1))
