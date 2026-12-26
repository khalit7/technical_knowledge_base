"""Fills in the order form with the local model. No browser: screens are put together from the pieces that render.mjs drew (check_pieces.py shows that they are the same, pixel by pixel).
usage: python run.py <port> <pieces folder> <out.jsonl> test|practice <seeds, 1-5> picture,tree,bare [side by side]"""
import base64, functools, io, json, pathlib, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); sys.dont_write_bytecode = True
import model; from tasks import GOODS, DAYS, TEST, PRACTICE
from PIL import Image
F = pathlib.Path(sys.argv[2]).expanduser(); D = json.loads((F / "form.json").read_text()); W, H = 1280, 800
@functools.lru_cache(None)
def piece(n): return Image.open(F / n).convert("RGB")
def screen(s):
    im = piece("empty.png").copy()
    for i, v in enumerate(s["n"]):
        if v: im.paste(piece(f"n{i}_{v}.png"), D["pieces"][f"n{i}"])
    if s["day"] is not None: im.paste(piece(f"d{s['day']}_1.png"), D["pieces"][f"d{s['day']}"])
    return im
def tree(s, bare):
    L, row = [], -1
    for l in D["tree_bare" if bare else "tree"]:
        m = re.search(r'StaticText "(.*?)"', l)
        if m and m[1] in GOODS: row = GOODS.index(m[1])
        if m and m[1] == "0": l = l.replace('"0"', f'"{s["n"][row]}"')
        if s["day"] is not None and f'"{DAYS[s["day"]]}"' in l: l = l.replace(" [ref=", " [checked] [ref=")
        L.append(l)
    return L
def refs(bare):      # number of a part -> what it is for the program: the k-th button line is the k-th button of the page
    names, out = list(D["boxes"]), {}
    for l in D["tree_bare" if bare else "tree"]:
        if re.match(r"\s*- (button|radio)", l): out[re.search(r"ref=(e\d+)", l)[1]] = names[len(out)]
    assert len(out) == len(names) == 26, (len(out), len(names)); return out
REFS = {b: refs(b) for b in (False, True)}
def under(x, y): return next((c for c, (a, b, w, h) in D["boxes"].items() if a <= x < a + w and b <= y < b + h), None)
def apply(s, c):
    s = {"n": list(s["n"]), "day": s["day"]}
    if c == "clear": return {"n": [0] * 10, "day": None}
    if c and c[0] == "d" and c[1:].isdigit(): s["day"] = int(c[1])
    if c and c[0] in "+-": i = int(c[1]); s["n"][i] = min(9, max(0, s["n"][i] + (1 if c[0] == "+" else -1)))
    return s
def far(s, t): return sum(abs(a - b) for a, b in zip(s["n"], t["n"])) + (s["day"] != t["day"])
RULES = " One click on a plus adds one box, one click on a minus takes one away. After each click look at the new screen: did it do what you wanted? If not, repair it. Before you click Place order, compare every number on the screen and the day with the task; an order cannot be changed later."
SYSTEM = {"picture": "You fill in a form on a screen. You see a picture of the screen. Each turn you make exactly one click with the tool click_at. The point is [x, y]: x from 0 (left edge) to 1000 (right edge), y from 0 (top edge) to 1000 (bottom edge)." + RULES,
          "tree": "You fill in a form on a screen. You see the screen as a list of its parts, from top to bottom; the parts you can click are buttons and radios, and each part has a ref. Each turn you make exactly one click with the tool click_part." + RULES}
WHAT = ("string", "what you click and why, in a few words"); TOOLS = {"picture": [model.tool("click_at", "Click one point of the screen.", what=WHAT, point=("array", "the point [x, y]"))],
         "tree": [model.tool("click_part", "Click one part of the screen.", what=WHAT, ref=("string", "the ref of the part, for example e5"))]}
def one(job):
    port, t, way, seed = job; k = "picture" if way in ("picture", "large") else "tree"; s = {"n": [0] * 10, "day": None}; told, turns, end = [], [], "limit"
    for turn in range(2 * t["clicks"] + 6):
        text = f"Task: {t['text']}\n\nYour clicks so far: " + ("; ".join(told) or "none") + ".\n\nThe screen now:"
        if k == "picture":
            f = io.BytesIO(); im = screen(s); im = im.resize((2 * W, 2 * H), Image.LANCZOS) if way == "large" else im; im.save(f, "PNG"); content = [{"type": "text", "text": text}, {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()}}]
        else: content = text + "\n" + "\n".join(tree(s, way == "bare"))
        r = model.ask(port, [{"role": "system", "content": SYSTEM[k]}, {"role": "user", "content": content}], TOOLS[k], seed * 1000 + turn); c = None; said = "no click"
        got = model.calls(r["text"])
        if got:
            a = got[0][1]
            if k == "picture":
                m = re.findall(r"\d+(?:\.\d+)?", a.get("point", "") or a.get("x", "") + " " + a.get("y", ""))
                if len(m) == 2: x, y = map(float, m); c = under(x * W / 1000, y * H / 1000); said = f"({x:g}, {y:g})"
            else: said = a.get("ref", "?").strip("[]").replace("ref=", ""); c = REFS[way == "bare"].get(said)
        new = apply(s, c); right = far(s, t) == 0 if c == "place" else far(new, t) < far(s, t)
        turns.append({"said": said, "hit": c, "right": right, "in": r["in"], "out": r["out"], "s": r["s"], **({"text": r["text"][:1500]} if turn == 0 or not c else {})}); told.append(f'{len(turns)}. {" ".join(a.get("what", "").split())[:90] if got else ""} {said}')
        if c == "place": end = "placed"; break
        s = new
    return {"task": t["id"], "clicks": t["clicks"], "way": way, "seed": seed, "end": end, "solved": end == "placed" and far(s, t) == 0, "final": s, "turns": turns}
if __name__ == "__main__":
    port, _, out, which, seeds, ways = sys.argv[1:7]; a, b = map(int, seeds.split("-")); out = pathlib.Path(out).expanduser()
    done = {(r["task"], r["way"], r["seed"]) for r in map(json.loads, out.open())} if out.exists() else set()
    jobs = [(port, t, w, s) for s in range(a, b + 1) for t in (TEST if which == "test" else PRACTICE) for w in ways.split(",") if (t["id"], w, s) not in done]
    with ThreadPoolExecutor(int((sys.argv + ["20"])[7]) if len(sys.argv) > 7 else 20) as ex, out.open("a") as f:
        for r in ex.map(one, jobs): f.write(json.dumps(r) + "\n"); f.flush()
    R = [json.loads(l) for l in out.open()]
    for w in ways.split(","):
        Q = [r for r in R if r["way"] == w]; T = [x for r in Q for x in r["turns"]]; print(w, "solved", sum(r["solved"] for r in Q), "of", len(Q), "| right clicks", sum(x["right"] for x in T), "of", len(T), "| first turn reads", Q[0]["turns"][0]["in"], "| nothing hit", sum(not x["hit"] for x in T))
