"""Section 6's arithmetic, from data/prices.json only. Writes ../out/l13_calc.json. python3 l13_calc.py"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "../data/prices.json")))
L6, G = P["lesson6"], P["gpu"]["usd_per_hour"]
TIN, TOUT = L6["tokens_in"], L6["tokens_out"]


def reply(m, tin, tout, cached=0, written=0):
    """USD for one reply; `cached` and `written` are parts of tin."""
    p = P["models"][m]
    return ((tin - cached - written) * p["in"] + cached * p["read"] + written * p["write5m"] + tout * p["out"]) / 1e6


def conversation(mode, m="sonnet", sys=2000, user=130, turns=5):
    """One conversation; every prompt is instructions + all earlier messages + the new one. mode 'after': the stable part first,
    everything up to the end of the prompt written to the cache; 'before': the time stands first, so nothing is shared."""
    out, prev = [], 0
    for k in range(1, turns + 1):
        tin = sys + (k - 1) * (user + TOUT) + user
        c = prev if mode == "after" else 0
        w = tin - c if mode == "after" else 0
        out.append({"k": k, "in": tin, "cached": c, "new": tin - c, "usd": reply(m, tin, TOUT, c, w)})
        prev = tin
    return out


r = {"reply": {m: reply(m, TIN, TOUT) for m in P["models"]}}
r["out_share"] = TOUT * P["models"]["sonnet"]["out"] / 1e6 / r["reply"]["sonnet"]
day = L6["messages_per_day"]
r["day"] = {m: v * day for m, v in r["reply"].items()}
r["gpu_day"] = L6["gpus"] * G * 24
r["gpu_reply"] = r["gpu_day"] / day
r["one_gpu_day"] = G * 24
r["even_haiku"] = r["one_gpu_day"] * 2 / r["reply"]["haiku"]      # messages a day where two GPUs (one spare) cost the same
r["small"] = {"messages": 10000, "sonnet": 10000 * r["reply"]["sonnet"], "haiku": 10000 * r["reply"]["haiku"], "gpu": 2 * r["one_gpu_day"]}
peak = L6["peak_per_s"] * 60
r["limits"] = {"rpm": peak, "itpm": peak * TIN, "otpm": peak * TOUT, "otpm_share": peak * TOUT / P["limits"]["otpm"]}
b, a = conversation("before"), conversation("after")
r["conv"] = {"before": b, "after": a, "usd_before": sum(x["usd"] for x in b), "usd_after": sum(x["usd"] for x in a),
             "in_before": sum(x["usd"] for x in b) - 5 * TOUT * 10 / 1e6, "in_after": sum(x["usd"] for x in a) - 5 * TOUT * 10 / 1e6}
easy, wrong = 0.6, 0.1
big = 1 - easy * (1 - wrong) - (1 - easy) * wrong
r["router"] = {"easy": easy, "wrong": wrong, "to_small": 1 - big, "usd": big * r["reply"]["sonnet"] + (1 - big) * r["reply"]["haiku"],
               "hard_to_small": (1 - easy) * wrong}
r["router"]["saves"] = 1 - r["router"]["usd"] / r["reply"]["sonnet"]
assert math.isclose(r["reply"]["sonnet"], 0.003584) and math.isclose(r["reply"]["haiku"], 0.0001792)
os.makedirs(os.path.join(HERE, "../out"), exist_ok=True)
json.dump(r, open(os.path.join(HERE, "../out/l13_calc.json"), "w"), indent=1)
if __name__ == "__main__":
    print(json.dumps(r, indent=1))
