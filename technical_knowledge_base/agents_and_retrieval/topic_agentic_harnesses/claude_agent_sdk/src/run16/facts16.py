"""runs16/*.json into runs16/facts16.json, the numbers the lesson uses. usage: python3 -B facts16.py"""
import json, pathlib, re
H = pathlib.Path(__file__).resolve().parent; R = H.parent / "runs16"; J = lambda n: json.loads((R / f"{n}.json").read_text())
RUNS = [f"{n}{i}" for n, m in (("mend", 3), ("bare", 3), ("edits", 2), ("turns", 2), ("money", 2)) for i in range(1, m + 1)]; F = {}
for k in RUNS:
    d = J(k); up = [l for l in d["lines"] if l["dir"] == "out"]; down = [l for l in d["lines"] if l["dir"] == "in"]
    asked = [l["t"] for l in up if l["kind"] == "call"]; given = [l["t"] for l in down if l["kind"] == "result"]
    F[k] = {"windows": [r["window"] for r in d["replies"]], "replies": len(d["replies"]), "calls": sum(r["calls"] for r in d["replies"]), "num_turns": d["end"]["num_turns"], "subtype": d["end"]["subtype"], "is_error": d["end"]["is_error"], "refused": d["end"]["refused"], "dollars": round(d["end"]["total_cost_usd"], 4), "seconds": d["lines"][-1]["t"], "repaired": d["tests_pass"], "changed": d["changed"], "raised": d["raised"].split("error result: ")[-1] if d["raised"] else "", "down": len(down), "up": len(up), "asked_us": len(asked), "tool_ms": [round((b - a) * 1000) for a, b in zip(asked, given)]}
F["total"] = {"sessions": len(RUNS), "dollars": round(sum(J(k)["end"]["total_cost_usd"] for k in RUNS), 3)}
f = J("front"); F["front"] = {k: {"standing": v["system_characters"], "tools": v["tools_characters"], "n_tools": len(v["tools"]), "messages": v["messages_characters"], "notes": [v["user note"], v["project note"]], "hook_ran": v["hook_ran"]} for k, v in f.items()}
p = J("order")["printed"]; F["order"] = {"calls": len(J("order")["calls"]), "hook": p.count("hook "), "callback": p.count("callback ")}
F["saved_watch"] = J("saved")["watch: note there at once, reply after ms"]; F["memory_MiB"] = [round(x / 1024) for x in J("size")["highest_resident_KiB"]]
code = lambda n: [l for l in (H / n).read_text().split("\n") if l.strip()]; F["lines"] = {n: len(code(n)) for n in ("own.py", "mend.py", "kiosk_tools.py", "checked.py", "bare.py")}
(R / "facts16.json").write_text(json.dumps(F, indent=1) + "\n"); print(json.dumps(F))
