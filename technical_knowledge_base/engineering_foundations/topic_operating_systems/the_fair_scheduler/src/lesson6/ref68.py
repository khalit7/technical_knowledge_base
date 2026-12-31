"""Schedules of rules68.py for check_sim.mjs: who gets the CPU when (us)."""
import json
from fractions import Fraction as F
import rules68 as r
out = []
for name, ts in (('two', [('trainer', 0), ('evaluator', 5)]), ('three', [('trainer', 0), ('evaluator', 5), ('notebook', 10)]), ('sleeper 0.4', [('trainer', 0), ('evaluator', 0), ('notebook', 0, '0.4', '3.617')]), ('sleeper 0.02', [('trainer', 0), ('evaluator', 0), ('notebook', 0, '0.02', '5.013')]), ('sleeper 1.5', [('trainer', 0), ('evaluator', 0), ('notebook', 0, '1.5', '2.517')])):
    a = [dict(name=t[0], nice=t[1], **({'work': F(t[2]), 'sleep': F(t[3])} if len(t) > 2 else {})) for t in ts]; no = {t['name']: i for i, t in enumerate(a)}
    _, picks, _ = r.run(a, 200, new=2)
    out.append(dict(name=name, horizon=200000, tasks=[dict(name=t[0], nice=t[1], **({'run': float(F(t[2]) * 1000), 'sleep': float(F(t[3]) * 1000), 'start': float(F(t[3]) * 1000)} if len(t) > 2 else {})) for t in ts], picks=[[round(float(t) * 1000, 3), no[n]] for t, n in picks if t < 200]))
print(json.dumps(out))
