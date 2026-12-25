"""The larger model's numbers against runs/out.json; run by check_numbers.py."""
d = c["todo minus plain"]; g = c["path minus plain"]; q = c["todo"]["plans"]; cp, ct = c["plain"], c["todo"]
eq([cp["solved"], ct["solved"], c["path"]["solved"], cp["of"], ct["of"], c["path"]["of"]], [52, 63, 35, 138, 138, 138], "larger model"); eq([r0(d["points"]), r0(g["points"])], [8, -12], "larger model, differences")
eq(2.5 < ct["sum"]["tin"] / cp["sum"]["tin"] < 2.7, True, "more than two and a half times the tokens"); eq(r0(9 * (230 / 138) ** .5), 12, "9 points at 230 tries are about 12 at 138")
eq([q["wrote one"], q["done, steps still open"], q["done and a plan"]], [114, 16, 78], "larger model, use of the tool")
for z in ("8 points more with it", "differ by about 12 points", "24 of 58 tries solved", "22 of 46 with it"): has(z, "larger model, text: " + z)
