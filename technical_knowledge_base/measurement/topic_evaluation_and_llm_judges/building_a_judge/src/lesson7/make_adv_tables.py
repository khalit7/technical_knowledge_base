"""Writes src/parts/30_tab_adv_b.html: the Advanced tab's table of every judge on the gold slice, from
out/lesson7_test.json (analyse7.py). Run: python3 make_adv_tables.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "out/lesson7_test.json")))
names = {"sonnet_base": "Claude, lesson 6's prompt", "sonnet_ref": "Claude + reference",
         "sonnet_base_order0": "Claude, one order (robin-dpo's first)",
         "qwen7b_base": "Qwen 7B, lesson 6's prompt", "qwen7b_ref": "Qwen 7B + reference", "qwen7b_rubric": "Qwen 7B, anchored rubric",
         "qwen7b_check": "Qwen 7B, checklist", "qwen7b_built": "Qwen 7B, rubric + reference", "qwen7b_noreason": "Qwen 7B, verdict only",
         "qwen7b_sample1": "Qwen 7B, one sample at temperature 0.7", "qwen7b_sample3": "Qwen 7B, majority of three samples",
         "qwen7b_base_order0": "Qwen 7B, one order (robin-dpo's first)", "qwen7b_base_order1": "Qwen 7B, one order (robin-grpo's first)",
         "qwen1.5b_base": "Qwen 1.5B, lesson 6's prompt", "qwen1.5b_built": "Qwen 1.5B, rubric + reference",
         "jury": "Jury (Claude, Qwen 7B, Qwen 1.5B; majority)"}
rows = []
for k, n in names.items():
    r = d["judges"][k]
    t, dist = r["three_way"], r["dist"]
    un = " / " + str(dist["n"]) if dist.get("n") else ""
    rows.append(f"<tr><td>{n}</td><td>{r['tp']}</td><td>{r['fn']}</td><td>{r['fp']}</td><td>{r['tn']}</td><td>{r['sens']:.3f}</td>"
                f"<td>{r['spec']:.3f}</td><td>{r['J']:.3f}</td><td>{r['acc']:.3f}</td><td>{t['po']:.3f}</td><td>{t['kappa']:.2f}</td>"
                f"<td>{dist.get('x', 0)} / {dist.get('y', 0)} / {dist.get('t', 0)}{un}</td></tr>")
src = open(os.path.join(HERE, "adv_b_template.html")).read()
open(os.path.join(HERE, "../parts/30_tab_adv_b.html"), "w").write(src.replace("@@ROWS@@", "\n".join(rows)))
print("written", len(rows))
