"""The refused changes of exact replacement (run A, test tasks, with and without the check) given to more forgiving matchers. No model, nothing is run; files are only parsed.
usage: python3 -B replay_exact.py     Writes out_replay_exact.json"""
import ast, collections, json
import run_c as C, run_a as R
QUOTES = {0x2018: "'", 0x2019: "'", 0x201c: '"', 0x201d: '"', 0x2013: "-", 0x2014: "-", 0xa0: " "}
WAYS = [("spaces at line ends", str.rstrip), ("typographic marks too", lambda l: l.rstrip().translate(QUOTES)), ("spaces at both ends too", lambda l: l.strip().translate(QUOTES)), ("all spaces too", lambda l: "".join(l.split()).translate(QUOTES))]
known = {t["name"] for t in json.loads((R.W / "out/tasks.json").read_text()) if t["set"] == "test"}; out = []
for arm in ("exact", "exact_check"):
    for c in C.cases(arm):
        if c["task"] not in known: continue
        p = c["path"].lstrip("./"); f = R.B.BIG / "tasks" / c["task"] / "start" / p; text = c["files"].get(p, f.read_text() if f.exists() else None); r = dict(arm=arm, task=c["task"], run=c["run"], at=c["at"], path=p, old=c["old"], new=c["new"], last=c["last"])
        if text is None: r["times"] = None; out.append(r); continue
        r["times"] = text.count(c["old"]); L, W = text.split("\n"), c["old"].strip("\n").split("\n"); r["fits"] = {}
        for name, fn in WAYS:
            at = [i for i in range(len(L) - len(W) + 1) if [fn(x) for x in L[i:i + len(W)]] == [fn(x) for x in W]] if any(w.strip() for w in W) else []
            r["fits"][name] = len(at)
            if len(at) == 1 and "after" not in r:
                new = "\n".join(L[:at[0]] + c["new"].strip("\n").split("\n") + L[at[0] + len(W):]); r["after"] = name; r["same_as_before"] = new == text
                try: ast.parse(new); r["reads"] = True
                except SyntaxError as e: r["reads"] = f"line {e.lineno}: {e.msg}"
        r["new_is_there"] = bool(c["new"].strip()) and c["new"] in text; r["closest"] = C.closest(text, c["old"]); out.append(r)
json.dump(out, open("out_replay_exact.json", "w"), indent=1)
print(len(out), "refusals", collections.Counter((r["arm"], "no file" if r["times"] is None else r["times"]) for r in out)); print(collections.Counter((r.get("after"), str(r.get("reads"))) for r in out if r["times"] == 0))
for r in out: print("\n##", r["arm"], r["task"], r["run"], r["at"], r["path"], r["times"], r.get("fits"), r.get("reads"), "new already there:", r.get("new_is_there")); print("OLD", r["old"][:500]); print("FILE", (r.get("closest") or "")[:500])
