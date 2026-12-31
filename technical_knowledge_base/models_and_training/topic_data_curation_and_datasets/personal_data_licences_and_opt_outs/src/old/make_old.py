"""Lesson 10: carry the older pages' units on personal data, toxicity, opt-outs, licences and provenance into this page's
Advanced tab, unchanged in content, with their figures and widgets alive.

Source: the repository at commit 8af9c10ea (2026-12-28, before lessons 1, 3, 9 and 0 rebuilt the older pages), read with
`git show` (read only). Every unit keeps its ids, except the old Decontamination page's "pl-" ids and classes, renamed
"dgpl-" so that they cannot collide with this page's own "pl-" prefix. Each page's units sit in a wrapper
(<div class="old-XX">) and that page's own styles are rescoped to it (04_old_css.html), so no older rule reaches this
page's own sections. Prose numbers are filled from each older page's own facts file at that commit.

Writes:
  parts/04_old_css.html     the older pages' styles, each scoped to its wrapper
  parts/36_tab_adv_old.html the units, grouped A1 to A5 by the section of this lesson they extend
  parts/40_js_old_data.js   the older pages' data, cut to the keys these units read
  parts/41_js_old_*.js      the older scripts that draw these units (RD.onRender -> RD.onRenderAdv; the Pipeline lab and
                            Tool map helpers point at this tab)
usage: python3 old/make_old.py   (from src/)"""
import os, re, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); P = os.path.join(SRC, "parts")
REPO = subprocess.run(["git", "-C", SRC, "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
COMMIT = "8af9c10ea"; T = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"


def g(path):
    r = subprocess.run(["git", "-C", REPO, "show", f"{COMMIT}:{T}/{path}"], capture_output=True, text=True)
    assert r.returncode == 0, (path, r.stderr)
    return r.stdout


def ls(path):
    r = subprocess.run(["git", "-C", REPO, "ls-tree", "--name-only", f"{COMMIT}:{T}/{path}"], capture_output=True, text=True)
    return sorted(r.stdout.split())


def reads(page):
    pre = "" if page == "." else page + "/"
    h = "".join(g(f"{pre}src/parts/{f}") for f in ls(f"{pre}src/parts") if re.match(r"20_read.*\.html$", f) and f != "20_read_z.html")
    h = re.sub(r'<div class="tab" id="t-read"[^>]*>', "", h, count=1)          # the old Reading tab's wrapper (closed in 20_read_z)
    h = re.sub(r'<nav class="nav" id="rd-nav">.*?</nav>', "", h, count=1, flags=re.S)
    return h


def top_blocks(html):
    starts, depth = [], 0
    for m in re.finditer(r"<(/?)(div|section|details)\b[^>]*>", html):
        if m.group(1) == "":
            if depth == 0: starts.append(m.start())
            depth += 1
        else: depth -= 1
    cuts = [0] + starts[1:] + [len(html)]
    return [html[a:b] for a, b in zip(cuts, cuts[1:])]


def unit(html, sec):
    """the top-level block holding <section id=sec>, and the blocks after it up to the next block holding a section"""
    bl = top_blocks(html); out = None
    for b in bl:
        if f'<section id="{sec}"' in b: out = [b]; continue
        if out is not None:
            if re.search(r'<section id="', b): break
            out.append(b)
    assert out, sec
    return "".join(out).strip() + "\n"


def elem(html, eid):
    """the whole element carrying id=eid (balanced on its own tag name)"""
    m = re.search(r'<(\w+)\b[^>]*\bid="' + re.escape(eid) + r'"[^>]*>', html); assert m, eid
    tag = m.group(1); depth = 0
    for t in re.finditer(r"<(/?)" + tag + r"\b[^>]*>", html[m.start():]):
        depth += 1 if t.group(1) == "" else -1
        if depth == 0: return html[m.start():m.start() + t.end()]
    raise AssertionError(eid)


def fill(html, facts, pat=r"@@([a-z0-9_]+)@@"):
    def r(m):
        assert m.group(1) in facts, m.group(1)
        return str(facts[m.group(1)])
    return re.sub(pat, r, html)


def scope_css(css, scope, roots=("#t-read", "#t-pipe", "#t-map", "#t-tm", ".tab")):
    """prefix every selector with the wrapper class; :root, html, body and the old tab ids become the wrapper itself"""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, i = [], 0
    while i < len(css):
        j = css.find("{", i)
        if j < 0: out.append(css[i:]); break
        head = css[i:j].strip()
        if head.startswith("@media") or head.startswith("@supports"):
            depth, k = 1, j + 1
            while depth:
                depth += {"{": 1, "}": -1}.get(css[k], 0); k += 1
            out.append(head + "{" + scope_css(css[j + 1:k - 1], scope, roots) + "}"); i = k; continue
        if head.startswith("@"):
            depth, k = 1, j + 1
            while depth:
                depth += {"{": 1, "}": -1}.get(css[k], 0); k += 1
            out.append(css[i:k].strip()); i = k; continue
        k = css.find("}", j); body = css[j:k + 1]
        sels = []
        for s in head.split(","):
            s = s.strip()
            if not s: continue
            for r_ in (":root", "html", "body") + tuple(roots):
                if s == r_ or s.startswith(r_ + " ") or s.startswith(r_ + ">") or s.startswith(r_ + ".") or s.startswith(r_ + ":") or s.startswith(r_ + "["):
                    s = scope + s[len(r_):]; break
            else:
                s = scope + " " + s
            sels.append(s)
        out.append(",".join(sels) + body); i = k + 1
    return "\n".join(out)


def styles(html):
    return "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, flags=re.S))


def strip_styles(html):
    return re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.S)


def lines(text, a, b, must):
    L = text.split("\n")[a - 1:b]; s = "\n".join(L)
    for m in must: assert m in s, (m, a, b)
    return s


def wrap(cls, html): return f'<div class="old-{cls}">\n{html.strip()}\n</div>\n'


def jsfix(s, tab):
    s = s.replace("RD.onRender(", "RD.onRenderAdv(").replace("RD.onResize(", "RD.onResizeAdv(").replace("#t-read", "#t-adv")
    s = s.replace("'t-pipe'", "'t-adv'").replace("'t-map'", "'t-adv'")
    return s


def dgpl(s): return re.sub(r"(?<![A-Za-z0-9_-])pl-(?=[a-z])", "dgpl-", s)


# ---------- the older pages' text ----------
DG = "decontamination_pii_and_governance"; PC = "pretraining_corpora"; EF = "extraction_and_filtering"; SY = "synthetic_data"
dg_h, pc_h, ef_h, sy_h = reads(DG), reads(PC), reads(EF), reads(SY)
dg_f = json.loads(g(f"{DG}/src/data/facts.json")); pc_f = json.loads(g(f"{PC}/src/data/facts.json")); ef_f = json.loads(g(f"{EF}/src/data/ef_facts.json"))
root_pipe = g("src/parts/31_tab_pipe_e.html"); root_map = g("src/parts/36_tab_map_b.html")

U = {}
U["dg-s7"] = wrap("dg", dgpl(fill(unit(strip_styles(dg_h), "dg-s7"), dg_f)))
U["dg-s8"] = wrap("dg", fill(unit(strip_styles(dg_h), "dg-s8"), dg_f))
U["dg-s9"] = wrap("dg", fill(unit(strip_styles(dg_h), "dg-s9"), dg_f))
U["pip-s-pii"] = wrap("pip", elem(root_pipe, "pip-s-pii"))
U["ef-s11"] = wrap("ef", fill(fill(unit(strip_styles(ef_h), "ef-s11"), ef_f, r"\[\[([A-Z0-9_]+)\]\]"), ef_f))
U["pc-rb"] = wrap("pc", fill(elem(pc_h, "pc-rb-card"), pc_f))
U["pc-s7"] = wrap("pc", fill(unit(strip_styles(pc_h), "pc-s7"), pc_f))
U["tm-s-lic"] = wrap("tm", elem(root_map, "tm-s-lic"))
U["sy-s8"] = wrap("sy", elem(sy_h, "sy-s8"))
for k, v in U.items():
    assert not re.search(r"@@[a-z0-9_]+@@|\[\[[A-Z0-9_]+\]\]", v), k
    assert "\u2014" not in v, k

# ---------- styles ----------
css = {"dg": styles(dg_h), "pc": styles(pc_h), "ef": styles(ef_h) + styles(g(f"{EF}/src/parts/02_css.html")),
       "sy": styles(sy_h), "pip": styles(g("src/parts/31_tab_pipe_a.html")), "tm": styles(g("src/parts/36_tab_map_a.html"))}
css["dg"] = dgpl(css["dg"])
with open(os.path.join(P, "04_old_css.html"), "w") as f:
    f.write("<style id=\"old-css\">\n/* written by src/old/make_old.py: the older pages' styles, each scoped to its wrapper in the Advanced tab */\n")
    for k, v in css.items(): f.write(f"/* {k} */\n" + scope_css(v, f".old-{k}") + "\n")
    f.write(".old-dg,.old-pc,.old-ef,.old-sy,.old-pip,.old-tm{margin:0 0 10px}\n</style>\n")

# ---------- data ----------
dgd = json.loads(g(f"{DG}/src/data/dg_data.json"))
def jsobj(s, name):
    i = s.index(f"window.{name}=") + len(f"window.{name}="); j = s.rstrip().rstrip(";").rstrip()
    return json.loads(s[i:len(j)])
pcd = jsobj(g(f"{PC}/src/parts/22_pc_data.js"), "PC"); efd = jsobj(g(f"{EF}/src/parts/22_js_data.js"), "EF")
dcp = jsobj(g("src/parts/31_js_pip_0data.js"), "DCPD"); tmd = jsobj(g("src/parts/36_js_tm_0data.js"), "TM_DATA")
data = dict(DG={k: dgd[k] for k in ("pii", "optout", "robots_now", "prov", "corpora")},
            PC={"corpora": pcd["corpora"], "robots": pcd["robots"]}, EF={"tox": efd["tox"], "toxLabels": efd.get("toxLabels")},
            DCPD={"pii": dcp["pii"]},
            TM_DATA={"asof": tmd["asof"], "corpora": [{k: c.get(k) for k in ("id", "name", "lic", "h", "avail", "lc", "src")} for c in tmd["corpora"]],
                     "tools": [{"id": t["id"], "name": t["name"]} for t in tmd["tools"]]})
with open(os.path.join(P, "40_js_old_data.js"), "w") as f:
    f.write("// written by src/old/make_old.py: the older pages' data at commit " + COMMIT + ", cut to the keys the Advanced tab's older units read\n")
    f.write("RD.onRenderAdv=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(f)};\n")
    f.write("RD.onResizeAdv=f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-adv');if(!r||r.hidden||r.offsetParent===null)return;clearTimeout(t);t=setTimeout(f,60)})};\n")
    for k, v in data.items(): f.write(f"window.{k}=" + json.dumps(v, ensure_ascii=False, separators=(",", ":")) + ";\n")

# ---------- scripts ----------
HDR = "// written by src/old/make_old.py from {} at commit " + COMMIT + "; draws in the Advanced tab; do not edit by hand\n"
dg23 = g(f"{DG}/src/parts/23_js_dg_rd2.js"); dg24 = g(f"{DG}/src/parts/24_js_dg_vis.js")
js = {}
js["41_js_old_dg.js"] = (HDR.format("the older Decontamination page's 32_js_dgpii.js, 23_js_dg_rd2.js (sections 7, 8), 24_js_dg_vis.js (sections 7, 8), 33_js_dgprov.js")
    + dgpl(jsfix(g(f"{DG}/src/parts/32_js_dgpii.js"), "")) + "\n"
    + jsfix(lines(dg23, 4, 6, ["(function(){", "const C=DG.corpora"]) + "\n" + lines(dg23, 34, 49, ["dg-pii-sum", "dg-opt-view", "})();"]), "") + "\n"
    + jsfix(lines(dg24, 5, 16, ["(function(){", "const FIG=[]", "DG.corpora.forEach", "getElementById('dg-hero')"]).replace("getElementById('dg-hero')", "getElementById('dg-piisum-view')") + "\n" + lines(dg24, 123, 143, ["dg-piisum-view", "dg-opt-svg", "drawAll();", "})();"]), "") + "\n"
    + jsfix(g(f"{DG}/src/parts/33_js_dgprov.js"), ""))
pipcore = g("src/parts/31_js_pip_1core.js"); pip5 = g("src/parts/31_js_pip_5pii.js")
k5 = pip5.index("// ---- Pipeline lab: predict-then-reveal")
js["42_js_old_pip.js"] = HDR.format("the topic root's Pipeline lab, 31_js_pip_1core.js and the first part of 31_js_pip_5pii.js") + jsfix(pipcore, "") + "\n" + jsfix(pip5[:k5], "")
efc = g(f"{EF}/src/parts/23_js_ef_common.js"); ef2 = g(f"{EF}/src/parts/25_js_ef_read2.js")
a = ef2.index("  // toxicity\n"); b = ef2.index("  })();\n", a) + len("  })();\n")
js["43_js_old_ef.js"] = HDR.format("the older Extraction and filtering page's 23_js_ef_common.js and the toxicity part of 25_js_ef_read2.js") + efc + "\n(function(){\n  const H=EFH,E=window.EF,$=H.$;\n" + ef2[a:b] + "})();\n"
pc24 = g(f"{PC}/src/parts/24_pc_rd_cc.js"); a = pc24.index("  // robots.txt opt-outs across crawls (measured)"); b = pc24.index("  function all(){files();crawls();robots()}")
js["44_js_old_pc.js"] = (HDR.format("the older Pretraining corpora page's 24_pc_rd_cc.js (the robots.txt part) and 27_pc_rd_lic.js")
    + "(function(){\n  const P=window.PC,esc=RD.esc;\n" + pc24[a:b] + "  RD.onRenderAdv(robots);RD.onResizeAdv(robots);robots();\n})();\n" + jsfix(g(f"{PC}/src/parts/27_pc_rd_lic.js"), ""))
tm3 = g("src/parts/36_js_tm_3line.js"); a = tm3.index("  // licence table\n"); b = tm3.index("})();", a)
tm1 = g("src/parts/36_js_tm_1core.js")
shim = ("(function(){\n  const D=window.TM_DATA,esc=s=>String(s==null?'':s).replace(/[&<>\"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}[c])),$=id=>document.getElementById(id);\n"
        "  const link=(t,u)=>'<a href=\"'+esc(u)+'\" target=\"_blank\" rel=\"noopener noreferrer\">'+esc(t)+'</a>';\n"
        "  const toolLink=id=>{const t=D.tools.find(x=>x.id===id);return esc(t?t.name:id)};   // the Tool map's tool cards are not on this page: plain names\n"
        "  const C=D.corpora;\n"
        + lines(tm3, 6, 8, ["const now=c=>", "['terms','Open, under terms"]) + "\n")
assert "const link=(t,u)=>'<a href=\"'+esc(u)+'\" target=\"_blank\" rel=\"noopener noreferrer\">'+esc(t)+'</a>';" in tm1
js["45_js_old_tm.js"] = HDR.format("the topic root's Tool map, 36_js_tm_3line.js (the licence table; helpers as in 36_js_tm_1core.js)") + shim + tm3[a:b] + "})();\n"
for k, v in js.items():
    assert "\u2014" not in v, k
    open(os.path.join(P, k), "w").write(v)

# ---------- the Advanced tab's older units ----------
SRCN = {"dg": "the older Decontamination, PII and data governance page", "pip": "the topic root's Pipeline lab tab", "ef": "the older Extraction and filtering page",
        "pc": "the older Pretraining corpora page", "tm": "the topic root's Tool map tab", "sy": "the older Synthetic data page"}
G = [("A1", "pl-a1", "Personal data: detectors compared, and the Pipeline lab's worked page", "Extends section 1, PII scrubbing.",
      [("dg-s7", "dg", "section 7"), ("pip-s-pii", "pip", "section PII")]),
     ("A2", "pl-a2", "Toxicity: word list, classifiers and other signals, measured on one WARC file", "Extends section 2, Toxicity filtering.",
      [("ef-s11", "ef", "section 11")]),
     ("A3", "pl-a3", "Opt-outs: the signals in use, and robots.txt across crawls", "Extends section 3, robots.txt opt-outs.",
      [("dg-s8", "dg", "section 8"), ("pc-rb", "pc", "the robots.txt chart of section 1")]),
     ("A4", "pl-a4", "Licences: four layers per corpus, a licence table, and the terms of synthetic data", "Extends section 5, Licence layers. Its court table is as of 2026-10-14; section 5's table is newer.",
      [("pc-s7", "pc", "section 7"), ("tm-s-lic", "tm", "section Licences"), ("sy-s8", "sy", "section 8")]),
     ("A5", "pl-a5", "Provenance: what to record, and the formats that record it", "Extends section 6, Provenance.",
      [("dg-s9", "dg", "section 9")])]
h = []
for a, aid, title, ext, units in G:
    h.append(f'<h2 id="{aid}" class="pl-ah">{a}. {title}</h2>\n<p class="pl-from">{ext} From the older pages, kept whole with their figures:')
    h.append(" " + "; ".join(f"{SRCN[c]}, {w} (<code>{u}</code>)" for u, c, w in units) + ".</p>\n")
    for u, c, w in units: h.append(U[u])
# links to pages retitled since the pinned commit: the current title (lesson 3 is published under its new title)
RETITLE = {"{{Extraction and filtering|n:3c65c17b0d0d81579b32c07c92b7472b}}": "{{Extraction: from a page's HTML to its main text|n:3c65c17b0d0d81579b32c07c92b7472b}}"}
out = "".join(h)
for a_, b_ in RETITLE.items(): out = out.replace(a_, b_)
open(os.path.join(P, "36_tab_adv_old.html"), "w").write(out)
json.dump([[a, [u for u, c, w in units]] for a, aid, title, ext, units in G], open(os.path.join(HERE, "units.json"), "w"))
print({k: len(v) for k, v in U.items()}, {k: len(v) for k, v in js.items()})
