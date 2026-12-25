"""plan_first.py on three harmless files of a supplier. A few lines of Python play the reading model; no model runs. The steps must be the same for each file. usage: python3 -B try_plan.py   Writes ../runs/plan.json."""
import json, pathlib
from plan_first import new_prices
S = pathlib.Path(__file__).resolve().parent; HEAD = "code;name;price;group;deposit\n"
FILES = {"as it came": HEAD + '601;Mineral water, 1 l;1,20;Drinks;0,15\n602;"Tomato soup; tinned";2,35;Snacks;\n603;Garden chair;12,49;Home;\n604;Peach nectar;2,10;Drinks;0,25\n', "one price is a remark": HEAD + "601;Mineral water, 1 l;1,20;Drinks;0,15\n603;Garden chair;on request;Home;\n", "empty": ""}
def reader(question, text):      # stands in for the second model: no tools, only text in and lines out
    import csv, io
    return [f"{r['code']};{r['price']}" for r in csv.DictReader(io.StringIO(text), delimiter=";")]
out = {}
for name, text in FILES.items():
    steps, wrote = [], {}
    def note(step, value): steps.append(step); return value
    new_prices(read=lambda f: note("read " + f, text), ask_reader=lambda q, t: note("ask the reader", reader(q, t)), ask_person=lambda g, dropped: note("ask the person", wrote.update(dropped=dropped) or True), write=lambda f, g: note("write " + f, wrote.update({f: g})))
    out[name] = {"steps": steps, **wrote}
assert len({tuple(o["steps"]) for o in out.values()}) == 1; (S.parent / "runs/plan.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))
