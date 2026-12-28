"""One-time move (2026-12-28, lesson 3 rebuild): the old Reading tab's sections go, unchanged and with their ids,
into the Advanced tab, grouped under headings naming the lesson that takes each over.
Reads the old parts from parts/20_read_a.html .. 20_read_h.html (the old Reading tab; its opening <div> was in
10_header.html, its closing </div> at the end of 20_read_h.html), writes parts/30_tab_adv_b.html (lesson 3: extraction),
30_tab_adv_c.html (lesson 4), 30_tab_adv_d.html (lesson 10) and parts/04_ef_old_css.html (the old Reading style,
re-scoped from #t-read to #t-adv), then removes the old 20_read_*.html. Idempotent: does nothing if
30_tab_adv_b.html exists."""
import glob, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PARTS = os.path.join(os.path.dirname(HERE), "parts")
if os.path.exists(os.path.join(PARTS, "30_tab_adv_b.html")): sys.exit("already moved")
olds = sorted(glob.glob(os.path.join(PARTS, "20_read_[a-h].html")))
assert [os.path.basename(f) for f in olds] == [f"20_read_{c}.html" for c in "abcdefgh"], olds
src = "".join(open(f).read() for f in olds)
style, rest = src.split("</style>", 1); style += "</style>\n"
rest = rest.rstrip()
assert rest.endswith("</div>"); rest = rest[: -len("</div>")]          # the old t-read's closing div
# split into top-level blocks, counting <div> and <section> depth
tok = re.compile(r"<(/?)(div|section|details)\b[^>]*>")
blocks, depth, start = [], 0, 0
for m in tok.finditer(rest):
    if m.group(1): depth -= 1
    else:
        if depth == 0:
            pre = rest[start:m.start()]
            if pre.strip(): blocks.append(pre)
            start = m.start()
        depth += 1
    if depth == 0 and m.group(1):
        blocks.append(rest[start:m.end()]); start = m.end()
tail = rest[start:]
assert depth == 0 and not tail.strip(), (depth, tail[:200])
GROUP = {"ef-s0": 3, "ef-s0b": 3, "ef-s1": 3, "ef-s2": 3, "ef-s2b": 3, "ef-s2c": 3, "ef-s3": 3, "ef-s4": 3, "ef-s5": 3,
         "ef-s8": 3, "ef-s12": 3, "ef-s6": 4, "ef-s6b": 4, "ef-s7": 4, "ef-s7b": 4, "ef-s9": 4, "ef-s10": 4, "ef-s13": 4, "ef-s11": 10}
out = {3: [], 4: [], 10: []}; seen = []
for b in blocks:
    ids = re.findall(r'<section id="(ef-s[0-9]+b?c?)"', b)
    if not ids: sys.exit("block without a section: " + b[:300])
    gs = {GROUP[i] for i in ids}
    assert len(gs) == 1, (ids, gs)
    out[gs.pop()].append(b); seen += ids
assert sorted(seen) == sorted(GROUP), (sorted(seen), sorted(GROUP))
open(os.path.join(PARTS, "04_ef_old_css.html"), "w").write(style.replace("#t-read", "#t-adv"))
for g, fn in ((3, "30_tab_adv_b.html"), (4, "30_tab_adv_c.html"), (10, "30_tab_adv_d.html")):
    open(os.path.join(PARTS, fn), "w").write("".join(out[g]) + "\n")
for f in olds: os.remove(f)
print({g: len(v) for g, v in out.items()}, len(blocks), "blocks;", "sections:", seen)
