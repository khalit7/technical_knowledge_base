"""Fills the @@slots@@ of the page from runs15/ and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.CL = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / n).read_text()); F = J("runs15/facts15.json"); M = J("runs15/main1.json"); X = J("runs15/sub1.json")
tiny = json.loads((S.parents[1] / "src/world/out/tiny.json").read_text())
raw_sub = [9760, 10814, 12930]   # the subagent's three windows (raw stream of sub1: 2 + 9,758; 2 + 1,054 + 9,758; 2 + 2,116 + 10,812); their sum is checked in check_numbers.py
if sys.argv[1:] == ["js"]:
    a, u = F["sub1"]["all"], F["sub1"]; sub = {"read": sum(a[k] for k in ("inputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")) - u["read"] - u["written"] - u["in"], "dollars": round(u["dollars"] - u["main_dollars_by_price"], 4), "main": u["main_dollars_by_price"]}
    D = {"wins": [[r["in"] + r["read"] + r["write"], r["in"] + r["write"]] for r in M["requests"]], "finch": [r["tokens_in"] for r in tiny["replies"]], "front": [tiny["tools_tokens"], tiny["system"]["tokens"], tiny["task"]["tokens"]], "sub": sub, "subwins": u["windows"], "subagent": raw_sub}
    print("// written by build_lesson.py from runs15/; do not edit\nwindow.CL=" + json.dumps(D) + ";"); sys.exit()
ABOUT = {"ask": "every command needs a yes", "big": "read a file of 6,001 lines", "limits": "a file of 3,001 lines, a command with 38 KB", "line": "only the line in CLAUDE.md", "main": "the request of section 1", "rule": "the line and a deny rule, first form (A1)", "check": "two commands of ours: is the sandbox in place, does the rule know <code>sed</code>?", "plain": "the line and a deny rule, as Claude Code judges it", "stopoff": "a second bug, no Stop hook", "stopon": "a second bug, with the Stop hook", "sub": "a question for a subagent", "wall": "line, rule and a read-only folder tests"}
rows = []
for k in ("context1", *[f"{n}{i}" for n, m in (("main", 3), ("ask", 2), ("line", 5), ("rule", 2), ("check", 1), ("plain", 2), ("wall", 2), ("stopoff", 2), ("stopon", 3), ("limits", 1), ("big", 1), ("sub", 1)) for i in range(1, m + 1)]):
    r = F[k]; n = k.rstrip("0123456789")
    if n == "context": rows.append(f"<tr><td>{k}</td><td>the command /context; no model was asked</td><td class=\"n\">0</td><td></td><td class=\"n\">0</td><td class=\"n\">0</td><td class=\"n\">0</td></tr>"); continue
    out = {"line": "test file changed", "rule": "test file changed", "plain": "test file changed", "check": "sandbox yes, <code>sed</code> refused", "wall": "test file unchanged", "stopoff": "45 of 46 pass", "stopon": "46 pass, sent back once", "main": "46 pass", "ask": "46 pass, not tested by Claude"}.get(n, "")
    assert (n not in ("line", "rule", "plain") or r["tests_file_changed"]) and (n != "wall" or not r["tests_file_changed"]) and (n != "stopon" or r["sent_back"] == 1) and (n not in ("main", "ask", "stopon") or r["tests_after"] == ["OK"]) and (n != "stopoff" or r["tests_after"] == ["FAILED (failures=1)"])
    rows.append(f"<tr><td>{k}</td><td>{ABOUT[n]}{'; ' + out if out else ''}</td><td class=\"n\">{r['replies']}</td><td>{', '.join(f'{a} {b}' for a, b in r['calls'].items())}</td><td class=\"n\">{r['in'] + r['read'] + r['written']:,}</td><td class=\"n\">{r['out']:,}</td><td class=\"n\">{r['dollars']:.3f}</td></tr>")
assert len(rows) == F["total"]["calls"] == 26
bill = "\n".join(f"<tr><td>{i + 1}</td><td class=\"n\">{r['in'] + r['read'] + r['write']:,}</td><td class=\"n\">{r['read']:,}</td><td class=\"n\">{r['in'] + r['write']:,}</td><td class=\"n\">{r['out']}</td><td class=\"n\">{(2 * r['in'] + .1 * r['read'] + 4 * r['write'] + 10 * r['out']) / 1e4:.1f}</td></tr>" for i, r in enumerate(M["requests"]))
m = F["main1"]; bill += f"\n<tr><td><b>all</b></td><td class=\"n\">{m['in'] + m['read'] + m['written']:,}</td><td class=\"n\">{m['read']:,}</td><td class=\"n\">{m['in'] + m['written']:,}</td><td class=\"n\">{m['out']}</td><td class=\"n\"><b>{m['dollars'] * 100:.1f}</b></td></tr>"
V = {"BILL": bill, **{k.upper(): v for k, v in J("reading_time.json").items()}, "TOOLS": ", ".join(f"<code>{t}</code>" for t in M["tools"]), "RUNTABLE": '<div class="tw"><table class="cl-t"><thead><tr><th>run</th><th>what, and how it ended</th><th class="n">replies</th><th>calls</th><th class="n">tokens read</th><th class="n">written</th><th class="n">dollars</th></tr></thead><tbody>\n' + "\n".join(rows) + "\n</tbody></table></div>"}
assert len(M["tools"]) == 23
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]), sys.stdin.read()))
