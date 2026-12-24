import json

events = json.load(open("step.json"))["traceEvents"]
bars = [e for e in events if "dur" in e]    # "ts": start, "dur": length, in µs
loads = [e["ts"] for e in bars
         if e["name"] == "load" and e["cat"] == "user_annotation"]
card = [(e["ts"], e["ts"] + e["dur"]) for e in bars
        if e["cat"] in ("kernel", "gpu_memcpy", "gpu_memset")]

for start, end in zip(loads, loads[1:]):    # one step: from "load" to "load"
    works = sum(max(0, min(b, end) - max(a, start)) for a, b in card)
    print(f"the card works {works / 1000:.2f} of {(end - start) / 1000:.2f} ms, "
          f"{works / (end - start):.0%}")
