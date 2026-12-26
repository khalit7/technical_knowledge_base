"""Are the screens and trees that run.py puts together the same as Chrome's? 12 whole states. usage: python check_pieces.py x <pieces folder>"""
import json, pathlib, sys
from run import D, F, screen, tree
from PIL import Image, ImageChops
bad = 0      # a difference of up to 2 steps of 255 is the soft edge of one button (3 x 36 pixels)
for k, w in enumerate(D["whole"]):
    s = w["s"]; d = ImageChops.difference(screen(s), Image.open(F / f"whole_{k}.png").convert("RGB")); most = max(b for a, b in d.getextrema()); box = d.getbbox() if most > 2 else None; same = tree(s, bool(s["bare"])) == w["tree"]; bad += bool(box) + (not same)
    if box or not same: print(k, "picture differs at", box, "tree same", same, [(a, b) for a, b in zip(tree(s, bool(s["bare"])), w["tree"]) if a != b][:3])
print("states", len(D["whole"]), "problems", bad); sys.exit(bool(bad))
