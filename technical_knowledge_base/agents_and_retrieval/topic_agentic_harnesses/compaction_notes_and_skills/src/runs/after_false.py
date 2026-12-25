"""What happens after a first summary that reports a change that was never made? The 25 tries of first_summaries_unchanged.json, from the records. usage: python3 -B after_false.py   Writes out_after_false.json"""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent; R = pathlib.Path.home() / "kb_data/agents/l7/records"; U = json.loads((HERE / "first_summaries_unchanged.json").read_text())["tries"]; out = {}
# judged by hand, by one reader: before its first edit the model writes that the change its summary reported is not in the file
SAID = {("deposit-discount", 1), ("points-before-shelf", 1), ("half-cent", 2), ("last-bottle", 1), ("mistyped-card", 3), ("bundle-and-percent", 5), ("april-journal", 5)}
base = {(r["task"], r["run"]): r for r in map(json.loads, (R / "t_base/results.jsonl").read_text().splitlines())}
for name, claims in (("reports a change", True), ("reports none", False)):
    rows = []
    for t in (t for t in U if bool(t["claims_a_change"]) == claims):
        ev = [json.loads(x) for x in (R / "t_compact" / f"{t['task']}_{t['run']}.jsonl").read_text().splitlines()]; i = next(i for i, e in enumerate(ev) if e["kind"] == "room"); after = ev[i + 1:]
        tools = [e for e in after if e["kind"] == "tool"]; edits = [n for n, e in enumerate(tools, 1) if e["name"] in ("edit_file", "write_file") and e["result"].startswith(("Changed", "Wrote"))]
        sc = next(e for e in ev if e["kind"] == "score"); first = next((n for n, e in enumerate(tools, 1) if e["name"] in ("edit_file", "write_file")), None); b = base[t["task"], t["run"]]["small"] or base[t["task"], t["run"]]
        rows.append(dict(task=t["task"], run=t["run"], edited_after=bool(edits), first_edit_at_call=edits[0] if edits else None, first_try_to_edit=first, changed_at_the_end=bool(sc["changed"]), solved=sc["passed"], end=t["end"], calls_after=len(tools), rooms=sum(e["kind"] == "room" for e in ev), nothing_solved=b["passed"]))
    out[name] = dict(tries=len(rows), says_it_is_missing=sum((r["task"], r["run"]) in SAID for r in rows), edited_after=sum(r["edited_after"] for r in rows), changed_at_the_end=sum(r["changed_at_the_end"] for r in rows), solved=sum(r["solved"] for r in rows), nothing_solved=sum(r["nothing_solved"] for r in rows), ended_itself_unchanged=[(r["task"], r["run"]) for r in rows if not r["changed_at_the_end"] and r["end"] == "finished"], unchanged_at_limit=sum(not r["changed_at_the_end"] and r["end"] != "finished" for r in rows), rows=rows)
json.dump(out, open(HERE / "out_after_false.json", "w"), indent=1)
for n, v in out.items(): print(n, {k: x for k, x in v.items() if k != "rows"}); [print("   ", *r.values()) for r in v["rows"]]
