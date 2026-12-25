"""Counts of run C. usage: python3 -B count_c.py   Writes out_c_count.json"""
import collections, json, random, statistics as st
R = [json.loads(l) for l in open("out_c_test.jsonl")]; R = [r for r in R if r]; cases = sorted({(r["task"], r["run"], r["at"]) for r in R}); out = {"cases": len(cases), "times": dict(collections.Counter(str(next(r["times"] for r in R if (r["task"], r["run"], r["at"]) == c)) for c in cases))}
def interval(v, n=10000):
    r = random.Random(0); k = len(v); s = sorted(sum(r.choices(v, k=k)) / k for _ in range(n)); return [100 * s[int(n * .025)], 100 * s[int(n * .975)]]
per = {k: [st.mean(r["accepted"] for r in R if r["kind"] == k and (r["task"], r["run"], r["at"]) == c) for c in cases] for k in ("bare", "count", "shown")}
for k in per:
    r = [x for x in R if x["kind"] == k]; out[k] = dict(replies=len(r), accepted=sum(x["accepted"] for x in r), range=interval(per[k]), same_again=sum(x["same_again"] for x in r), first=dict(collections.Counter(x["first"] for x in r)), tokens=st.median(x["tokens_out"] for x in r))
for a, b in (("count", "bare"), ("shown", "count"), ("shown", "bare")): d = [x - y for x, y in zip(per[a], per[b])]; out[f"{a} - {b}"] = [100 * st.mean(d), *interval(d)]
col = {"bare": "var(--mute)", "count": "var(--c4)", "shown": "var(--c1)"}; name = {"bare": "it failed", "count": "with the count", "shown": "with the lines"}
out["bars"] = [dict(name=name[k], sub=f"answer {i}", pct=100 * out[k]["accepted"] / out[k]["replies"], col=col[k], hit=out[k]["accepted"], of=out[k]["replies"]) for i, k in enumerate(per, 1)]
json.dump(out, open("out_c_count.json", "w"), indent=1); print(json.dumps(out, indent=0))
