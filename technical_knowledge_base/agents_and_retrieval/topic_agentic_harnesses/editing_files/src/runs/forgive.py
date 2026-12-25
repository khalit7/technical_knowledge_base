"""Section 7: one slip in the copied text, a matcher that ignores the spaces at both ends of a line, and what the shop then does. No model. usage: python3 -B forgive.py   (works on a temporary copy of kiosk)"""
import ast, pathlib, shutil, subprocess, sys, tempfile
W = pathlib.Path(__file__).resolve().parents[3] / "src/world/project"
OLD = "                saved[code] = percent_of(product.price * units[code], self.percent)\n            units[code] = 0"      # the second line has four spaces too few
NEW = OLD.replace("self.percent)", "self.percent)  # in cents")
def forgiving(text, old, new):
    lines, want = text.split("\n"), [l.strip() for l in old.split("\n")]
    for i in range(len(lines) - len(want) + 1):
        if [l.strip() for l in lines[i:i + len(want)]] == want: return "\n".join(lines[:i] + new.split("\n") + lines[i + len(want):])
SHOW = """from kiosk.catalog import Catalog
from kiosk.basket import Basket
from kiosk.offers import PercentOff, discounts
b = Basket(Catalog.load("data/products.csv")); b.add("0115"); b.add("0230")
print(discounts(b, [PercentOff("20 percent off snacks", "snacks", 20), PercentOff("10 percent off drinks", "drinks", 10)]))"""
t = pathlib.Path(tempfile.mkdtemp()) / "p"; shutil.copytree(W, t); f = t / "kiosk/offers.py"; text = f.read_text()
run = lambda *a: subprocess.run([sys.executable, "-B", *a], cwd=t, capture_output=True, text=True)
print("exact: old is there", text.count(OLD), "times"); print("before:", run("-c", SHOW).stdout.strip())
after = forgiving(text, OLD, NEW); ast.parse(after); f.write_text(after); print("forgiving: changed, Python can read the file")
print("after: ", run("-c", SHOW).stdout.strip()); print("kiosk's own tests:", run("-m", "unittest").stderr.strip().split("\n")[-1], run("-m", "unittest").stderr.strip().split("\n")[-3]); shutil.rmtree(t.parent)
