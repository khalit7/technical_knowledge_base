"""Counts of run B. usage: python3 -B analyse_b.py   Writes out_b.json"""
import collections, json, re, statistics as st
R = [json.loads(l) for l in open("out_b.jsonl")]; out = {}
for f in ("whole", "exact", "patch", "shell"):
    for n in (45, 139, 296, 536):
        r = [x for x in R if x["form"] == f and x["lines"] == n]; lost = [x for x in r if x["lines_removed"] >= 10]; full = [x for x in r if x["lines_removed"] < 10 and x["changed"]]
        d = dict(draws=len(r), accepted=sum(x["changed"] for x in r), works=sum(x["works"] for x in r), only_that_line=sum(x["works"] and x["lines_removed"] == 1 and x["lines_added"] == 1 for x in r), lost_ten_or_more=len(lost), lost_lines=sorted(x["lines_removed"] for x in lost), works_but_lost=sum(x["works"] for x in lost),
            tokens=st.median(x["tokens_out"] for x in r), tokens_full=st.median([x["tokens_out"] for x in full]) if full else None, seconds=st.median(x["seconds"] for x in r), seconds_full=st.median([x["seconds"] for x in full]) if full else None, no_call=sum(not x["calls"] for x in r), cut=sum(x["finish"] == "length" for x in r), parse_errors=sum(bool(x["error"]) for x in r),
            answers=dict(collections.Counter(re.sub(r"\d+|kiosk/\S+", "N", y)[:110] for x in r for y in x["results"])))
        out[f"{f} {n}"] = d; print(f, n, d)
json.dump(out, open("out_b.json", "w"), indent=1)
