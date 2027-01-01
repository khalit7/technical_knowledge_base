"""Keep what this page needs of the course's small model: its 300 one-letter answers (condition letter0), graded by the strict rule of world/runs/grade_mc.py (the reply must begin with the letter).
   python3 keep_4b.py <tasks/mc.jsonl> <answers/mc.jsonl> <out folder>"""
import json, re, sys
T = {t["id"]: t for t in map(json.loads, open(sys.argv[1])) if t["set"] == "mmlu" and t["cond"] == "letter0"}
rows = []
for a in map(json.loads, open(sys.argv[2])):
    if a["id"] in T:
        m = re.match(r"\s*[\(\*]*([A-D])(?![A-Za-z0-9'])", a["text"]); t = T[a["id"]]
        rows.append({"item": t["item"], "gold": t["gold"], "choice": m and m[1], "right": bool(m) and m[1] == t["gold"]})
rows.sort(key=lambda r: r["item"]); assert len(rows) == len(T) == 300, len(rows)
k = sum(r["right"] for r in rows)
json.dump({"model": "Qwen/Qwen3.5-4B", "weights": "GGUF, Q4_K_M", "on": "llama.cpp, CPU", "licence": "Apache 2.0", "items": 300, "right": k, "no_letter": sum(r["choice"] is None for r in rows), "rows": rows}, open(sys.argv[3] + "/Qwen3.5-4B.json", "w"))
print("Qwen3.5-4B:", k, "of 300")
