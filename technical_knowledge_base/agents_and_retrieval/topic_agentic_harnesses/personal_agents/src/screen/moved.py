"""No model: a notice of one line appears at the top of the form after the look and before the click. Where does each click land? And do the numbers of the parts still name the same parts?
usage: python3 -B moved.py <form.json>   writes out/moved.json"""
import json, pathlib, re, sys
D = json.loads(pathlib.Path(sys.argv[1]).read_text()); A, B = D["boxes"], D["boxes_note"]
NAMES = [m[1] for l in D["tree"] if (m := re.search(r'(?:button|radio) "(.*?)"', l))]; NAME = dict(zip(A, NAMES))
at = lambda boxes, x, y: next((c for c, (a, b, w, h) in boxes.items() if a <= x < a + w and b <= y < b + h), None)
rows = [{"meant": NAME[c], "point": [round(x + w / 2), round(y + h / 2)], "hits": NAME.get(at(B, x + w / 2, y + h / 2))} for c, (x, y, w, h) in A.items()]
ref = lambda t: {m[1]: m[2] for l in t if (m := re.search(r'(?:button|radio) "(.*?)".*ref=(e\d+)', l))}
a, b = ref(D["tree"]), ref(D["tree_note"]); back = {v: k for k, v in b.items()}
out = {"moved by px": round(B["place"][1] - A["place"][1], 2), "clicks": len(rows), "right": sum(r["hits"] == r["meant"] for r in rows), "wrong part": sum(bool(r["hits"]) and r["hits"] != r["meant"] for r in rows), "nothing": sum(not r["hits"] for r in rows),
       "numbers counted again: same part": sum(a[k] == b[k] for k in a), "numbers counted again, old number names now": {k: back.get(a[k]) for k in a}, "names still found, once each": sum(k in b for k in a) if len(b) == 26 else 0, "rows": rows}
(pathlib.Path(__file__).parent / "out/moved.json").write_text(json.dumps(out, indent=1)); print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=0)); [print(r) for r in rows]
