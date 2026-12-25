"""Fills the @@slots@@ of the page from the kept runs (runs/*.json), the printed files (run/) and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.TC = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text())
rt, api, loop, ex, test = J("roundtrip.json"), J("api.json"), J("out_loop.json"), J("examples.json"), J("out_test.json")
out = (S / "runs/one_call_out.txt").read_text(); answer = out[out.rindex("MODEL WROTE:\n") + 13:].strip()
round_ = lambda k: [test[k]["good"], *[int(100 * x + .5) for x in test[k]["good_"]["range"]]]
e = lambda s: html.escape(s, quote=False)
if sys.argv[1:] == ["js"]:
    q = next(l for l in answer.split("\n") if "return" in l)
    print("// written by build_lesson.py from runs/; do not edit\nwindow.TC=" + json.dumps({"form": round_("form"), "long": round_("long"), "trained": round_("trained"), "pieces": rt["pieces1"], "reply": rt["reply1"], "answer": answer.split("```")[0].strip() + "\n" + q,
          "api": {"args": api["first"]["choices"][0]["message"]["tool_calls"][0]["function"]["arguments"], "id": api["first"]["choices"][0]["message"]["tool_calls"][0]["id"]}}).replace("</", "<\\/") + ";"); sys.exit()
def say(cls, k, t): return f'<div class="tc-say{cls}"><span class="k">{k}</span><pre>{t}</pre></div>'
p = rt["prompt1"]; tool = next(l for l in p.split("\n") if l.startswith('{"type"')); q = p.split("<|im_start|>user\n")[1].split("<|im_end|>")[0]
def part(k, who, t): return f'<div style="--k:var({k})"><div class="k">{who}</div><pre>{e(t.strip(chr(10)))}</pre></div>'
a, b = p.split(tool); b1, b2 = b.split(q)
prompt = part("--mute", "written by the makers of the model", a) + part("--c6", "written by us: the description", tool) + part("--mute", "written by the makers", b1) + part("--c4", "written by the person", q) + part("--mute", "written by the makers; here the model begins", b2)
inv = ex["rawfree"]; m = re.sub(r"\n{3,}", "\n\n", inv.strip())
i = m.index("RESULT"); lines = m[i:].split("\n"); cut = ex["rawfree_keep"]
invent = say("", "The model asks", e(m[:i].strip())) + say(" x", "and answers itself: no program was running", e("\n".join(lines[:cut])).replace(e(ex["rawfree_line"]), "<mark>" + e(ex["rawfree_line"]) + "</mark>", 1)) + say(" x", "... and argues about it", e(ex["rawfree_then"]))
code = (S / "run/one_call.py").read_text().rstrip("\n"); code_h = re.sub(r"(?m)(?<=\s)(#.*)$", r'<span class="c">\1</span>', e(code))
a0 = out.index("def parse_money"); a1 = out.index("def format_money"); a2 = out.index("\n", out.index("return f", a1)); k = out.index("MODEL WROTE:", a2)
two = ex["two"]
c = api["first"]["choices"][0]; tc = c["message"]["tool_calls"][0]
shown = '{"finish_reason": ' + json.dumps(c["finish_reason"]) + ',\n "message": {"role": "assistant", "tool_calls": [\n   {"id": ' + json.dumps(tc["id"]) + ',\n    "type": "function",\n    "function": {\n      "name": "read_file",\n      "arguments": ' + json.dumps(tc["function"]["arguments"]) + '}}]}}'
L = loop; per = {int(x): y for x, y in L["calls per reply"].items()}; n = lambda x: f"{x:,}"; listing = {x: y for x, y in L["wrong names"].items() if x.startswith("list")}
res = rt["prompt2"][len(rt["prompt1"]) + len(rt["reply1"]):].lstrip("\n"); rs = res[res.index("<|im_start|>user"):res.rindex("</tool_response>")]; rs = "\n".join(rs.split("\n")[:3] + ["... (the rest of the file)"]) + "\n</tool_response><|im_end|>"
T = json.loads((S / "reading_time.json").read_text())
V = {"READ": T["read"], "ADV": T["adv"], "FIVE": "".join(say("", f"run {r}", e(t)) for r, t in enumerate(ex["five"], 1)), "REPLY1": e(rt["reply1"]), "TOOLS": e((S / "run/tools.json").read_text().rstrip("\n")), "PROMPT1": prompt,
     "GOON": e(ex["goon"]), "INVENT": invent, "RESULT": e(rs), "CODE": code_h, "OUT": e(out[:a0].rstrip("\n") + "\n...\n" + out[a1:a2] + "\n...\n" + out[k:].rstrip("\n")), "TWO": e(two), "API": e(shown), "APIID": tc["id"],
     "L_CALLS": n(L["calls"]), "L_NAME": n(L["wrong name"]), "L_ARGS": n(L["wrong arguments"]), "L_ERR": n(L["right form, but the tool says error"]), "L_LIST": n(sum(listing.values())), "L_NEXT": n(L["of these, the next call has a real name"]), "L_NEXTOF": n(L["wrong name, and a next call"]),
     "L_MULTI": n(sum(y for x, y in per.items() if x > 1)), "L_WITH": n(L["replies with a call"]), "L_REPLIES": n(L["replies"]), "L_RUNSNAME": n(L["runs with a wrong name"]), "L_NAMES": ", ".join(f"<code>{x}</code> {y}" for x, y in L["wrong names"].items()),
     "L_PER": "".join(f'<tr><td>{x or "none"}</td><td class="n">{n(y)}</td></tr>' for x, y in sorted(per.items()))}
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]), sys.stdin.read()))
