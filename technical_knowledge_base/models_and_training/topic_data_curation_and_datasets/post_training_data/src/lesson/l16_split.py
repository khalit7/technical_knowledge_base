"""l16_split.py: puts the copied lab sections pt-s2 and pt-s3 (Advanced, A3) into the split layout: text and controls on the left,
the visuals on the right (fix list v3, L1). Idempotent; l16_port.py calls it after copying.
usage: python3 l16_split.py"""
import os, re
PARTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "parts")

def split(s):
    if 's3sp' in s: return s
    a, b = s.split('<section id="pt-s3">')
    # pt-s2: intro, chooser, summary card and rows on the left; the length histogram and the special-rows card on the right
    h = re.search(r'<div class="pt-card"><h4 id="pt-histh">.*?<div class="pt-src" id="pt-histsrc"></div></div>\n', a, re.S).group(0)
    sp = '<div class="pt-card" id="pt-special"></div>\n'
    assert sp in a
    a = a.replace(h, "").replace(sp, "")
    i = a.index("</h3>\n") + 6; j = a.index('<div class="pt-card"><h4>Rows from the sample</h4>')   # the rows card stays full width under the split
    a = a[:i] + '<div class="s3sp"><div class="s3L">\n' + a[i:j] + '</div>\n<div class="s3R"><div class="s3side">\n' + h + sp + '</div></div></div>\n' + a[j:]
    # pt-s3: the problem, the table and how to check on the left; the animated filter card on the right
    f = re.search(r'<div class="pt-card" id="pt-fcard">.*?\n</div>\n', b, re.S).group(0)
    b = b.replace(f, "")
    i = b.index("</h3>\n") + 6; j = b.index("</section>")
    b = b[:i] + '<div class="s3sp"><div class="s3L">\n' + b[i:j] + '</div>\n<div class="s3R"><div class="s3side">\n' + f + '</div></div></div>\n' + b[j:]
    return a + '<section id="pt-s3">' + b

def atlas(s):
    if 's3sp' in s: return s
    tl = '<div class="pa-tl" id="pa-tl"></div>\n'
    assert tl in s
    s = s.replace(tl, "")
    i = s.index("<h2>Dataset atlas</h2>\n") + len("<h2>Dataset atlas</h2>\n"); j = s.index("<h3>All of them in one table</h3>")
    return s[:i] + '<div class="s3sp"><div class="s3L">\n' + s[i:j] + '</div>\n<div class="s3R"><div class="s3side"><div class="card">\n' + tl + '</div></div></div></div>\n' + s[j:]

if __name__ == "__main__":
    for name, fn in (("30_tab_adv_a3_b_pt.html", split), ("31_tab_pdat.html", atlas)):
        p = os.path.join(PARTS, name); s = open(p).read(); open(p, "w").write(fn(s))
    print("split")
