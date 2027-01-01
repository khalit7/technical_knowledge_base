"""parts/04_old_css.html: the style rules the copied sections and tabs need that the template's head does not have.
Takes every top-level rule of the older pages' heads (root and pretraining_corpora at git HEAD) whose selector the
template head lacks, plus the older Reading tabs' own style blocks (root 20_read.html, pretraining_corpora 20_read_a.html).
Media blocks are copied whole when any of their selectors is missing. usage: python3 src/old/make_old_css.py"""
import os, re
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "snips")
tpl = open(os.path.join(H, "..", "parts", "01_head.html")).read()
tcss = "".join(re.findall(r"<style[^>]*>(.*?)</style>", tpl, re.S))
def rules(css):
    out, i, depth, start = [], 0, 0, 0
    for i, ch in enumerate(css):
        if ch == "{": depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0: out.append(css[start:i + 1].strip()); start = i + 1
    return out
have = set()
for r in rules(tcss):
    if not r.startswith("@"): have.add(r.split("{", 1)[0].strip())
keep, seen = [], set()
for f in ["root_01_head.html", "pc_head.html"]:
    css = "".join(re.findall(r"<style[^>]*>(.*?)</style>", open(os.path.join(S, f)).read(), re.S))
    for r in rules(css):
        sel = r.split("{", 1)[0].strip()
        sel = re.sub(r"/\*.*?\*/", "", sel, flags=re.S).strip()
        if ":root" in sel or sel in ("body", "html", "*", ".w", "h1", "h2", "h3", "p", ".sub"): continue
        if r.startswith("@media"):
            inner = rules(r[r.index("{") + 1:-1])
            miss = [x for x in inner if x.split("{", 1)[0].strip() not in have and not x.split("{", 1)[0].strip().startswith(":root")]
            if miss and r not in seen: keep.append(r.split("{", 1)[0] + "{" + "".join(miss) + "}"); seen.add(r)
            continue
        if sel not in have and r not in seen: keep.append(r); seen.add(r)
blocks = []
for f in ["root_20_read.html", "pc_read_a_style.html"]:
    blocks += re.findall(r"<style[^>]*>(.*?)</style>", open(os.path.join(S, f)).read(), re.S)
open(os.path.join(H, "..", "parts", "04_old_css.html"), "w").write(
    "<style id=\"rc-old-css\">/* written by src/old/make_old_css.py: rules of the older pages' heads missing from the template, and their Reading tabs' styles */\n"
    + "\n".join(keep) + "\n" + "\n".join(blocks) + "\n</style>\n")
print(len(keep), "head rules,", len(blocks), "blocks")
