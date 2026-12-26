"""Which places does an answer call faulty? Counts again from the kept records, one way for all set-ups, because the lead often leaves the asked-for form ("FAULT kiosk/file.py function: ...") and writes headings instead.
An answer is read line by line. The last file and the last function of kiosk that were named are remembered; a line with the word FAULT (capital letters) belongs to the function named after that word in the line, else to the remembered one."""
import ast, json, pathlib, re, sys
import faults
FILES = ["basket", "catalog", "hours", "journal", "members", "money", "offers", "receipt", "stock", "tax", "till"]
FN = {}      # file: {name as written: full name}
for f in FILES:
    d = FN[f"kiosk/{f}.py"] = {}; amb = set()
    for node in ast.parse((faults.W / "project/kiosk" / f"{f}.py").read_text()).body:
        if isinstance(node, ast.FunctionDef): d[node.name] = node.name
        if isinstance(node, ast.ClassDef):
            for m in node.body:
                if isinstance(m, ast.FunctionDef):
                    full = f"{node.name}.{m.name}"; d[full] = full; amb.add(m.name) if m.name in d else None; d.setdefault(m.name, full)
    for a in amb: d[a] = None      # several classes have it: only the full name, or the class named before, tells which
ALL = {}
for f, d in FN.items():
    for k, v in d.items(): ALL.setdefault(k, set()).add((f, v))
CLASSES = {(f, v.split(".")[0]) for f, d in FN.items() for v in d.values() if v and "." in v}
def functions(line, file, cls):
    """Functions of kiosk named in this line, in order: (file, full name)."""
    out = []
    for m in re.finditer(r"(?<![\w.])(?:[a-z]\w*\.)??((?:[A-Z]\w*\.)?_*[a-z]\w*)", line):
        w = m[1]
        if w not in ALL: continue
        here = [x for x in ALL[w] if x[0] == file and x[1]] or ([(file, f"{cls}.{w}")] if (file, f"{cls}.{w}") in ALL.get(f"{cls}.{w}", ()) else []) or ([x for x in ALL[w] if x[1]] if len(ALL[w]) == 1 else [])
        plain = w in ("line", "lines", "add", "count", "total", "clean", "get", "use", "text", "number", "code", "search", "remove", "earn", "take", "put", "event", "sell", "refund", "void", "divide")      # also ordinary words: only as code, with brackets or as a heading
        if here and (not plain or re.search(r"[`*.]" + re.escape(w) + r"\b|\b" + re.escape(w) + r"\s*\(|^\W*" + re.escape(w) + r"\W*$|FAULT\W+(?:kiosk/\w+\.py\W+)?(?:function |method )?" + re.escape(w) + r"\b", line)): out.append(here[0])
    return out
def places(text, file=None):
    """{(file, function): line} for everything that the answer calls a FAULT."""
    out, fn, cls, only = {}, None, None, file
    for line in text.split("\n"):
        m = re.search(r"(?:kiosk/)?\b(" + "|".join(FILES) + r")\.py\b", line)
        if m and (not only): file = f"kiosk/{m[1]}.py"
        for c in re.finditer(r"\b[A-Z]\w+\b", line):
            if (file, c[0]) in CLASSES: cls = c[0]
        k = re.search(r"\bFAULT\b(?!S)", line); bad = k and not re.search(r"(?i)\b(no|not a|or|without|not an actual)\W+FAULT\b|FAULT\W*(none|no\b|n/a)|OK or FAULT", line)
        if bad:
            after = functions("FAULT " + line[k.end():].split(":")[0] if ":" in line[k.end():].lstrip("*: ")[:90] and not line[k.end():].lstrip("*` ").startswith(":") else "", file, cls); before = functions(line[:k.start()], file, cls)
            hit = after[0] if after else before[0] if before else fn
            if hit and (not only or hit[0] == only): out.setdefault(hit, line)
            if hit: fn = hit
        else:
            named = functions(line, file, cls)
            if named and not re.match(r"\W*(DOES|SHOULD|OK)\b", line): fn = named[0]
    return out
def answer(r):
    """The places named by a kept try, whichever set-up it was."""
    A = r["agents"]; replies = lambda a: [m["content"] for m in a["messages"] if m["role"] == "assistant"]; s = r["setup"]; got = {}
    if s in ("split", "vague"):
        for a in A: got.update(places(a["messages"][-1]["content"] if a["messages"][-1]["role"] == "assistant" else "", f"kiosk/{FILES[int(a['who'].split()[1]) - 1]}.py"))
    elif s == "turns":
        k, last = -1, None
        for m in A[0]["messages"][1:] + [dict(role="user", content="")]:
            if m["role"] == "user":
                if last: got.update(places(last, f"kiosk/{FILES[k]}.py"))
                k += 1; last = None
            elif m["role"] == "assistant": last = m["content"]
    else:
        M = A[0]["messages"]; ends = [M[i]["content"] for i in range(len(M)) if M[i]["role"] == "assistant" and (i + 1 == len(M) or M[i + 1]["role"] == "user")]
        ends = [e for e in ends if places(e)] or [""]; got = places(ends[-1])      # again: the newest list
    return got
def score(r, copy):
    got = answer(r); want = {n: (faults.FAULT[n]["file"], faults.FAULT[n]["function"]) for n in copy["faults"]}
    for n, w in want.items(): assert w[1] in [v for v in FN[w[0]].values()], w
    hit = {n: got[w] for n, w in want.items() if w in got}; return dict(found=hit, other=[f"{f} {g}: {l}" for (f, g), l in got.items() if (f, g) not in want.values()])
if __name__ == "__main__":
    C = {c["name"]: c for c in faults.copies()}
    for p in sys.argv[1:]: r = json.loads(pathlib.Path(p).read_text()); s = score(r, C[r["item"]]); print(r["setup"], pathlib.Path(p).stem, "strict", len(r["found"]), len(r["other"]), "now", len(s["found"]), len(s["other"]), sorted(set(r["found"]) - set(s["found"])))
