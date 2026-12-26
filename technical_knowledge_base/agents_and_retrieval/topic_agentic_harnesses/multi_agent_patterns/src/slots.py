"""The slots and bars that come from the counts (runs/out.json) and the kept records (runs/examples/)."""
import re, html, json, pathlib
S = pathlib.Path(__file__).resolve().parent
rec = lambda n: json.loads((S / "runs/examples" / n).read_text())
NAMES = {"read": {"one": "one agent", "again": "one agent, told to look again until it has used as many tokens as the lead", "turns": "one agent, file by file", "lead": "a lead with readers", "split": "eleven readers, good brief", "vague": "eleven readers, poor brief"},
         "write": {"one": "one agent", "fixed": "one agent, told the interface", "two": "two agents", "agreed": "two agents, told the interface"}, "review": {"clean": "clean window", "whole": "the author's window"}, "tasks": {"plain": "finch alone", "helper": "finch with a helper"}}
READ5 = (("one", "one agent, once", "all files", "var(--mute)"), ("one, three tries joined", "three fresh tries", "their lists joined", "var(--c1)"), ("split", "eleven readers", "a brief, a window each", "var(--c5)"))
def bars(B, r0):
    b1, b2 = B; out = {}; w = [b.get("write", {}) for b in B]
    def tot(part, k, f): x = [b[part][k] for b in B if k in b.get(part, {})]; return sum(d[f] for d in x), sum(d["of"] for d in x)
    if w[0]:
        R = []
        for k, a, note, c in (("two", "two agents", "nothing agreed", "var(--bad)"), ("agreed", "two agents, told", "one sentence more", "var(--good)")):
            f, g = [sum(x[k][z] for x in w if k in x) for z in ("both_halves_right_and_fit", "both_halves_right")]; R.append([a, note, 100 * f / g, f"{f} of {g}", c])
        out["sa-iface-bars"] = ["Of the pairs with two right halves, these fit together", R]
    q = [b.get("read", {}) for b in B]
    if q[0]:
        R = []
        for k, a, note, c in READ5:
            x = [z[k] for z in q if k in z]; f, o, u, m = [sum(d[y] for d in x) for y in ("found", "of", "sound_named", "sound_of")]; R.append([a, note, 100 * f / o, f"{r0(100 * f / o)}%", c, 100 * u / m, f"{r0(100 * u / m)}%"])
        out["sa-equal-bars"] = ["How often a function was called faulty: when it was, and when it was sound", R]
    # measured in October 2026 for the page on the context window (its Advanced, B6)
    out["sa-search-bars"] = ["Tokens without and with a helper", [["window, alone", "first agent, at the end", 100 * 62442 / 181517, "62,442", "var(--mute)"], ["window, with helper", "first agent, at the end", 100 * 16351 / 181517, "16,351", "var(--good)"], ["read, alone", "all requests together", 100 * 88104 / 181517, "88,104", "var(--mute)"], ["read, with helper", "both agents", 100, "181,517", "var(--bad)"]]]
    return out
def table(head, rows): return '<div class="tw"><table class="sa-t"><thead><tr>' + "".join(f'<th{" class=n" if i else ""}>{h}</th>' for i, h in enumerate(head)) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f'<td{" class=n" if i else ""}>{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows) + "</tbody></table></div>"
def more(B, O, e, r0, n, k3):
    V = {}; c = rec("clean_night-import-1_37.json"); t = c["agents"][0]["messages"][-1]["content"]
    a1 = "So Shop 4 had 3 items that failed to save: 0110, 0207, and 0408. The change only addresses 0408."; a2 = "The change is incomplete because it doesn't include 0110 and 0207."; assert a1 in t and a2 in t; V["REV_CLEAN"] = e(a1 + " ... " + a2); V["REV_BACK"] = e(c["agents"][1]["messages"][-1]["content"])
    d = rec("two_day-sheet_37.json"); A, Bb = [x["messages"][-1]["content"] for x in d["agents"]]; a = "All tests pass and the function works correctly."; b = "The `day_sheet.py` file is working correctly."; assert a in A and b in Bb; V["START_A"] = e(a); V["START_B"] = e(b)
    x = rec("helper_last-bottle_36.json")["agents"][1]["messages"]; y = rec("helper_night-import_36.json")["agents"][1]["messages"]; V["BRIEF_BAD"] = e(x[1]["content"]); V["BRIEF_OK"] = e(y[1]["content"]); z = "This is a **small-scale retail point-of-sale (POS) system** designed for a small store or kiosk. It handles sales transactions and manages inventory."; assert z in x[-1]["content"]; V["BRIEF_BAD_A"] = e(z.replace("**", "") + " ...")
    w = [b.get("write", {}) for b in B]; g = lambda x, k: f"{x[k]['fits']} of {x[k]['of']}" if k in x else "not run"
    V["IFACE_ROWS"] = "".join(f'<tr><td>{a}</td><td class="n">{g(w[0], k)}</td><td class="n">{g(w[1], k)}</td><td class="n">{sum(x[k]["both_halves_right"] for x in w if k in x)}</td><td class="n">{sum(x[k]["both_halves_right_and_fit"] for x in w if k in x)}</td></tr>' for k, a in (("two", "two agents"), ("agreed", "two agents, told the interface"), ("one", "one agent"), ("fixed", "one agent, told the interface")))
    Q = [b.get("read", {}) for b in B]; sm = lambda k, f: sum(z[k][f] for z in Q if k in z); pc = lambda k, x="found", y="of": f"{r0(100 * sm(k, x) / sm(k, y))}%"; mid = lambda k: r0(sum(z[k]["seconds, median"] for z in Q if k in z) / sum(k in z for z in Q) / 10) * 10
    V |= {"R_ONE": pc("one"), "R_SPLIT": pc("split"), "R_TURNS": pc("turns"), "R_VAGUE": pc("vague"), "R_VAGUE_S": pc("vague", "sound_named", "sound_of"), "R_SPLIT_S": pc("split", "sound_named", "sound_of"), "R_T_SPLIT": mid("split"), "R_T_TURNS": mid("turns")}
    av = lambda k, f: r0(sum(z[k][f] for z in Q if k in z) / sum(k in z for z in Q) / 1000); J3 = "one, three tries joined"
    row5 = lambda k, a, *f: f'<tr><td>{a}</td><td class="n">{pc(k)}</td><td class="n">{pc(k, "sound_named", "sound_of")}</td>' + "".join(f'<td class="n">{av(k, x)},000</td>' for x in f) + "</tr>"; OUT, IN = "tokens out, mean", "tokens in, mean"
    V |= {"R_ROWS": row5("one", "one agent, once", OUT) + row5(J3, "three fresh tries, their lists joined", OUT) + row5("split", "eleven readers, one file each", OUT), "R_ROWS2": row5("again", "told to look again (first batch)", OUT, IN) + row5("turns", "file by file, in one window", OUT, IN) + row5("split", "for comparison: eleven readers", OUT, IN), "R_THREE": pc(J3)}
    V["IFACE_MAIN"] = "".join(f'<tr><td>{a}</td><td class="n">{sum(x[k]["both_halves_right"] for x in w)}</td><td class="n"><b>{sum(x[k]["both_halves_right_and_fit"] for x in w)}</b></td></tr>' for k, a in (("two", "two agents"), ("agreed", "two agents, told the interface")))
    t = [b.get("tasks", {}) for b in B][0]
    if len(t) > 1: V["T_USED"] = t["helper"]["tries_with_a_helper"]; V["T_ROWS"] = "".join(f'<tr><td>{a}</td><td class="n">{t[k]["solved"]} of {t[k]["of"]}</td><td class="n">{n(int(t[k]["largest window of the first agent, median"]))}</td><td class="n">{k3(t[k]["tokens in, mean"])}</td></tr>' for k, a in (("plain", "finch alone"), ("helper", "finch with a helper")))
    H = [x["label"] for x in json.loads((S / "runs/hits_labels.json").read_text())]; V |= {"H_RIGHT": H.count("right"), "H_WRONG": H.count("wrong"), "H_UNCLEAR": H.count("unclear")}
    H2 = [x["label"] for x in sorted(json.loads((S / "runs/hits_labels_second.json").read_text()), key=lambda x: x["no"])]; V |= {"H2_RIGHT": H2.count("right"), "H2_WRONG": H2.count("wrong"), "H2_UNCLEAR": H2.count("unclear"), "H2_SAME": sum(a == b for a, b in zip(H, H2))}
    V |= {k: re.sub(r"@@(H2?_[A-Z]+)@@", lambda m: str(V[m[1]]), t) for k, t in json.loads((S / "text_slots.json").read_text()).items()}
    SHORT = {"gap, ": "distance, ", "again": "told to look again", "split": "eleven readers", "vague": "eleven with the poor brief", "turns": "file by file", "lead": "a lead", "agreed": "two, told the interface", "fixed": "one, told the interface"}
    def say(k):
        for a, b in SHORT.items(): k = re.sub(rf"(?<!\w){a}(?!\w)" if a[-1] != " " else a, b, k)
        return k
    diffs = lambda q: "; ".join(f"{say(k)}: {v['points']:+.0f} ({v['range'][0]:.0f} to {v['range'][1]:.0f})".replace("-", "−") for k, v in q.items() if isinstance(v, dict) and "range" in v)
    h = ""
    for i, b in enumerate(B):
        if not b: continue
        h += f"<h3>Batch {i + 1}</h3>"; tk = lambda d: [k3(d["tokens in, mean"]), n(d["tokens out, mean"]), r0(d["seconds, median"])]; TK = ["tokens read, mean", "tokens written, mean", "seconds, median"]
        for part, title, seeds in (("read", "Reading: planted faults", ("36 to 38", "41 to 43")), ("write", "Writing: two files", ("36 to 40", "41 to 45")), ("review", "Reviewing", ("36, 37", "41, 42")), ("tasks", "Helper: the 46 test tasks", ("36 to 40", "41 to 45"))):
            q = b.get(part)
            if not q: continue
            N = NAMES[part]; h += f"<p><b>{title}</b> (seeds {seeds[i]})</p>"; ks = [k for k in N if k in q]
            if part == "read": h += table(["set-up", "faulty ones named", "sound ones named", "all other reports", "agents, mean", *TK], [[N[k], f"{q[k]['found']} of {q[k]['of']}", f"{q[k]['sound_named']} of {q[k]['sound_of']}", q[k]["other"], f"{q[k]['agents, mean']:.1f}".replace(".0", ""), *tk(q[k])] for k in ks])
            if part == "write": h += table(["set-up", "fits", "wrong text, no error", "error", "both halves right alone", "of these, fit", *TK], [[N[k], f"{q[k]['fits']} of {q[k]['of']}", q[k]["wrong_text"], q[k]["error"], q[k]["both_halves_right"], q[k]["both_halves_right_and_fit"], *tk(q[k])] for k in ks])
            if part == "review": h += table(["the reviewer sees", "wrong changes called wrong", "right changes called wrong", "no verdict", "solved before, after", "repaired, broken", "tokens read for the review, mean", "calls, mean"], [[N[k], f"{q[k]['wrong_flagged']} of {q[k]['wrong']}", f"{q[k]['right_flagged']} of {q[k]['right']}", q[k]["no_verdict"], f"{q[k]['solved_before']}, {q[k]['solved_after']} of {q[k]['of']}", f"{q[k]['repaired']}, {q[k]['broken']}", n(q[k]["tokens_review"]), f"{q[k]['calls_review']:.1f}"] for k in ks])
            if part == "tasks": h += table(["set-up", "solved", "tries with a helper", "helpers", "largest window of the first agent, median", *TK], [[N[k], f"{q[k]['solved']} of {q[k]['of']}", q[k]["tries_with_a_helper"], q[k]["helpers"], n(int(q[k]["largest window of the first agent, median"])), *tk(q[k])] for k in ks])
            h += f'<p class="small">Differences in points, with their ranges. {diffs(q)}.</p>'
            v = q.get("one, three tries joined")
            if v: h += f'<p class="small">Computed from the same tries, not run: the three tries of "one agent" at each copy taken together as one list. Named {v["found"]} of {v["of"]} faulty and {v["sound_named"]} of {v["sound_of"]} sound ones; tokens read {n(v["tokens in, mean"])}, written {n(v["tokens out, mean"])}.</p>'
    V["A_COUNTS"] = h
    return V
