"""What a recorded finch run would cost if its replies were divided between two models. A sum, not a run: the text is the one Qwen3.5-4B wrote, its token counts, and Claude's list prices of 25 December 2026.
usage: python3 -B price.py    writes price.json
Rule (lesson 6): each model has a cache of its own. At a reply, what stood in the window at this model's last reply is read from its cache, the rest is written to it. Nothing falls out of a cache during a run."""
import json, pathlib, statistics as st
R = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; HERE = pathlib.Path(__file__).resolve().parent
PRICE = {"Opus": (4, 5, .20, 20), "Sonnet": (2, 2.5, .10, 10), "Haiku": (.10, .125, .01, .50)}       # input, cache write, cached input, output; dollars a million. Haiku 5.5: windows up to 100,000
def load(p):
    """[(tokens in, tokens out, did the results before this reply show a failure?)]"""
    out, bad = [], False
    for e in map(json.loads, open(p)):
        if e["kind"] == "model": out.append((e["tokens_in"], e["tokens_out"], bad)); bad = False
        elif e["kind"] == "tool": bad = bad or failed(e["result"])
    return out
def failed(result):
    """A result that shows a failure: finch's own error, or a command that did not end with exit code 0."""
    return result.startswith("Error") or ("[exit code " in result and "[exit code 0]" not in result)
def cost(run, who):
    seen, parts = {}, {"write": 0, "read": 0, "out": 0}
    for (i, o, _), m in zip(run, who):
        _, w, r, p = PRICE[m]; k = seen.get(m, 0); parts["write"] += (i - k) * w; parts["read"] += k * r; parts["out"] += o * p; seen[m] = i
    return {**{k: v / 1e6 for k, v in parts.items()}, "all": sum(parts.values()) / 1e6}
def by_results(run, strong, cheap):
    """The cheap model; after a failure the strong one, until a result shows no failure."""
    return [strong if bad else cheap for _, _, bad in run]
def ways(run):
    n = len(run); odd = lambda a, b: [a if i % 2 == 0 else b for i in range(n)]
    d = {m + " alone": [m] * n for m in PRICE}
    for c in ("Sonnet", "Haiku"): d[f"Opus and {c} in turn"] = odd("Opus", c); d[f"{c}, Opus after a failure"] = by_results(run, "Opus", c)
    return d
if __name__ == "__main__":
    long = load(R / "hour-totals_1.jsonl"); n = len(long); out = {"long try": {"replies": n, "tokens read": sum(r[0] for r in long), "after a failure": [i + 1 for i, r in enumerate(long) if r[2]], "ways": {k: {**{a: round(b, 4) for a, b in cost(long, w).items()}, "opus replies": w.count("Opus"), "switches": sum(a != b for a, b in zip(w, w[1:]))} for k, w in ways(long).items()}}}
    base = cost(long, ["Opus"] * n)["all"]
    out["one reply given away"] = {c: {k: round(cost(long, ["Opus"] * (k - 1) + [c] + ["Opus"] * (n - k))["all"] - base, 4) for k in (2, 10, 20, 29)} for c in ("Sonnet", "Haiku")}
    out["given away from here to the end"] = {c: {k: round(cost(long, ["Opus"] * (k - 1) + [c] * (n - k + 1))["all"] - base, 4) for k in range(2, n + 1)} for c in ("Sonnet", "Haiku")}
    out["no cache at all, Opus"] = round(sum(r[0] * 4 + r[1] * 20 for r in long) / 1e6, 4); out["written anew each time, Opus"] = round(sum(r[0] * 5 + r[1] * 20 for r in long) / 1e6, 4)
    def case(who):
        """What the new model must read once, what its replies save after that, and the bill, in cents."""
        seen, once, rest, opus, both = {}, 0, 0, 0, {}
        for (i, o, _), m in zip(long, who):
            _, w, r, p = PRICE[m]; k = seen.get(m, 0); seen[m] = i
            if m == "Opus": opus += (i - k) * w + k * r + o * p
            else: once += (i - k) * w; rest += k * r + o * p
        return {"must read once": round(once / 1e4, 2), "its replies save": round((base * 1e6 - opus - rest) / 1e4, 2), "bill": round((opus + once + rest) / 1e4, 2)}
    def saving(who):
        """The same saving in three steps, in cents: what Opus alone would have paid for the replies given away; what the new model pays for them besides its reading; what Opus pays later for text it missed (it reads it as new, and not from its cache)."""
        would = pays = missed = 0; seen = {}; before = 0
        for (i, o, _), m in zip(long, who):
            _, w, r, p = PRICE[m]; k = seen.get(m, 0); seen[m] = i
            if m == "Opus": missed += (before - k) * (w - r)
            else: would += (i - before) * 5 + before * .2 + o * 20; pays += k * r + o * p
            before = i
        return {k: round(v / 1e4, 3) for k, v in (("Opus would have paid", would), ("the new model pays for cached and written", pays), ("Opus reads later what it missed", missed), ("saved", would - pays - missed))}
    O = ["Opus"]; out["cases, in cents"] = {"Sonnet writes reply 20 only": case(O * 19 + ["Sonnet"] + O * 10), "Sonnet from reply 20 on": case(O * 19 + ["Sonnet"] * 11), "Sonnet from reply 2 on": case(O + ["Sonnet"] * 29), "Sonnet in turn": case(["Opus", "Sonnet"] * 15), "Haiku in turn": case(["Opus", "Haiku"] * 15)}
    out["the savings, step by step"] = {"Sonnet writes reply 20 only": saving(O * 19 + ["Sonnet"] + O * 10), "Sonnet from reply 20 on": saving(O * 19 + ["Sonnet"] * 11), "Sonnet from reply 2 on": saving(O + ["Sonnet"] * 29), "Sonnet in turn": saving(["Opus", "Sonnet"] * 15), "Haiku in turn": saving(["Opus", "Haiku"] * 15)}
    for k, c in out["cases, in cents"].items(): assert abs(c["its replies save"] - out["the savings, step by step"][k]["saved"]) < .006, k
    def reply(k, known, m): i, o, _ = long[k - 1]; _, w, r, p = PRICE[m]; return [round(x / 1e4, 3) for x in (known * r, (i - known) * w, o * p, known * r + (i - known) * w + o * p)]
    a, b = long[18][0], long[19][0]; out["replies 20 and 21, in cents: cached, new, written, all"] = {"20 by Opus": reply(20, a, "Opus"), "21 by Opus": reply(21, b, "Opus"), "20 by Sonnet": reply(20, 0, "Sonnet"), "21 by Opus after Sonnet": reply(21, a, "Opus")}
    g = [cost(long, O * (k - 1) + ["Sonnet"] * (n - k + 1))["all"] for k in (20,)][0] - base; last = [(cost(long[:k + 1], O * 19 + ["Sonnet"] * (k - 18))["all"] - cost(long[:k], O * 19 + ["Sonnet"] * (k - 19))["all"], cost(long[:k + 1], O * (k + 1))["all"] - cost(long[:k], O * k)["all"]) for k in range(25, 30)]
    each = sum(b - a for a, b in last) / 5; out["Sonnet from reply 20 on would pay after"] = {"cents saved by each of the last five replies, mean": round(each * 100, 3), "replies of Sonnet in all": round(11 + g / each, 1)}
    def small(read, new=200, written=100):
        """A made-up try with round numbers: the conversation has `read` tokens when Sonnet takes over; each question adds 200, each reply writes 100."""
        c = lambda m, known, fresh: round((known * PRICE[m][2] + fresh * PRICE[m][1] + written * PRICE[m][3]) / 1e4, 4)
        go, first, later = c("Opus", read, new), c("Sonnet", 0, read + new), c("Sonnet", read, new); more, k = first - go, 0
        while more > 1e-9: k += 1; more -= c("Opus", read + k * new, new) - c("Sonnet", read + k * new, new)         # exactly, while the conversation grows
        return {"Opus goes on": go, "Sonnet's first reply": first, "each later reply": later, "first costs more by": round(first - go, 4), "each later saves": round(go - later, 4), "later replies until it has paid, simple sum": round((first - go) / (go - later), 1), "exactly, with the growth": k}
    out["a made-up try, in cents"] = {str(n): small(n) for n in (2000, 20000)}
    alls = [load(p) for p in sorted(R.glob("*_[1-5].jsonl"))]; alls = [a for a in alls if a]; out["all tries"] = {"tries": len(alls), "replies": sum(map(len, alls)), "after a failure": sum(r[2] for a in alls for r in a), "dollars": {k: round(sum(cost(a, ways(a)[k])["all"] for a in alls), 2) for k in ways(long)},
        "in turn with Sonnet dearer than Opus alone": sum(cost(a, ways(a)["Opus and Sonnet in turn"])["all"] > cost(a, ways(a)["Opus alone"])["all"] for a in alls), "Sonnet begins": {"dollars": round(sum(cost(a, [("Sonnet", "Opus")[i % 2] for i in range(len(a))])["all"] for a in alls), 2), "dearer than Opus alone": sum(cost(a, [("Sonnet", "Opus")[i % 2] for i in range(len(a))])["all"] > cost(a, ["Opus"] * len(a))["all"] for a in alls)}, "replies, median": st.median(map(len, alls)),
        "hit by a failure if 1 reply in 100 fails": round(sum(1 - .99 ** len(a) for a in alls) / len(alls), 3)}
    (HERE / "price.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))
