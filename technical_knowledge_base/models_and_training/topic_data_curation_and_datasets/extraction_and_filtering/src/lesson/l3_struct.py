r"""Lesson 3: what each text keeps of code indentation, formulas and tables, on the pool's WARCs 0 to 2
(the WARCs the world keeps whole, so their HTML can be read again).

For every HTML page of the WARC: find the structures in the HTML (lxml), then look for them in the page's three
texts (WET from pool/wet, trafilatura from pool/warc, resiliparse from ~/kb_data/data/l3/pool_resi), joined by doc id.
  code    : lines of <pre> blocks that start with at least two spaces or a tab (indented code lines) and have
            3 or more visible characters; "verbatim" = the line with its indentation is a line of the text,
            "flattened" = only its stripped content appears.
  formula : <math> elements (MathML); kept = the TeX of its annotation, or its visible text, appears in the text.
            TeX in the page's text (\frac, \sum, ... between $ or \( delimiters): kept = the command appears.
  table   : <table> with at least 3 rows of at least 2 non-empty cells; a row is "kept as a row" when every cell's
            text appears on one line of the text, in order; "cells kept" when every cell's text appears anywhere.
usage (world venv): python l3_struct.py <ix> -> ~/kb_data/data/l3/struct/<ix>.json ; python l3_struct.py --sum"""
import json, os, re, sys, glob
import pyarrow.parquet as pq
W = os.path.expanduser("~/kb_data/data/world"); L3 = os.path.expanduser("~/kb_data/data/l3")
HERE = os.path.dirname(os.path.abspath(__file__))
if sys.argv[1] == "--sum":
    tot = {}
    for f in sorted(glob.glob(f"{L3}/struct/*.json")):
        d = json.load(open(f))
        for k, v in d["counts"].items(): tot[k] = tot.get(k, 0) + v
    out = dict(warcs=[os.path.basename(f)[:3] for f in sorted(glob.glob(f"{L3}/struct/*.json"))], counts=tot,
               examples=[e for f in sorted(glob.glob(f"{L3}/struct/*.json")) for e in json.load(open(f))["examples"]][:12])
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "l3_struct.json"), "w"), indent=1)
    print(json.dumps(tot, indent=1)); sys.exit()
import lxml.html
from warcio.archiveiterator import ArchiveIterator
from resiliparse.parse.encoding import bytes_to_str, detect_encoding
ix = int(sys.argv[1]); name = json.load(open(f"{W}/meta/pool_warcs.json"))[ix]["warc"]
def load(path, cols=("doc", "text")):
    t = pq.read_table(path, columns=list(cols)); return dict(zip(t.column(0).to_pylist(), t.column(1).to_pylist()))
texts = {"wet": load(f"{W}/pool/wet/{ix:03d}.parquet"), "traf": load(f"{W}/pool/warc/{ix:03d}.parquet"),
         "resi": load(f"{L3}/pool_resi/{ix:03d}.parquet")}
rid2doc = load(f"{W}/pool/warc/{ix:03d}.parquet", ("record_id", "doc"))
C = {}; ex = []
def add(k, n=1): C[k] = C.get(k, 0) + n
sp = lambda s: re.sub(r"\s+", " ", s).strip()
TEX = re.compile(r"(\$\$?|\\\(|\\\[)[^$]{0,300}?(\\(frac|sum|int|sqrt|alpha|beta|mathbf|mathrm|left|cdot|partial|infty)\b)")
with open(f"{W}/cc/warc_keep/{name}.warc.gz", "rb") as f:
    for r in ArchiveIterator(f):
        if r.rec_type != "response": continue
        if r.rec_headers.get_header("WARC-Identified-Payload-Type") not in ("text/html", "application/xhtml+xml"): continue
        body = r.content_stream().read(); doc = rid2doc.get(r.rec_headers.get_header("WARC-Record-ID"))
        if doc is None: continue
        has = [b"<pre" in body, b"<math" in body, b"<table" in body, b"\\frac" in body or b"\\sum" in body or b"\\sqrt" in body]
        if not any(has): continue
        try: tree = lxml.html.fromstring(bytes_to_str(body, detect_encoding(body)))
        except Exception: continue
        T = {k: (v.get(doc) or "") for k, v in texts.items()}
        lines = {k: set(t.split("\n")) for k, t in T.items()}
        flat = {k: sp(t) for k, t in T.items()}
        # code
        code_lines = []
        for pre in tree.iter("pre"):
            for ln in (pre.text_content() or "").split("\n"):
                if re.match(r"^( {2,}|\t)\S", ln) and len(ln.strip()) >= 3: code_lines.append(ln.rstrip())
        if code_lines:
            add("code_pages")
            for k in T:
                v = sum(1 for ln in code_lines if ln in lines[k] or ln.replace("\t", "    ") in lines[k])
                fl = sum(1 for ln in code_lines if sp(ln) in flat[k])
                add(f"code_lines"); add(f"code_verbatim_{k}", v); add(f"code_flat_{k}", fl - v if fl >= v else 0)
            C["code_lines"] = C.get("code_lines", 0) - len(T) + len(code_lines)   # count each line once
        # MathML formulas
        maths = [m for m in tree.iter() if isinstance(m.tag, str) and m.tag.split("}")[-1] == "math"]
        if maths:
            add("math_pages")
            for m in maths:
                add("math_formulas")
                ann = [a.text_content() for a in m.iter() if isinstance(a.tag, str) and a.tag.split("}")[-1] == "annotation"]
                key = sp(ann[0]) if ann else sp(m.get("alttext") or m.text_content())
                if len(key) < 2: continue
                for k in T: add(f"math_kept_{k}", int(key in flat[k]))
        # TeX in visible text
        vis = sp(tree.text_content()) if has[3] else ""
        for mt in TEX.finditer(vis):
            add("tex_snippets"); cmd = "\\" + mt.group(3)
            for k in T: add(f"tex_kept_{k}", int(cmd in T[k]))
        # tables
        for tb in tree.iter("table"):
            rows = []
            for tr in tb.iter("tr"):
                cells = [sp(c.text_content()) for c in tr if isinstance(c.tag, str) and c.tag in ("td", "th")]
                cells = [c for c in cells if c]
                if len(cells) >= 2: rows.append(cells)
            if len(rows) < 3: continue
            add("tables"); add("table_rows", len(rows))
            for k in T:
                ls = [sp(x) for x in T[k].split("\n")]
                def on_one_line(cells):
                    for x in ls:
                        p = 0; ok = True
                        for c in cells:
                            j = x.find(c, p)
                            if j < 0: ok = False; break
                            p = j + len(c)
                        if ok: return True
                    return False
                add(f"rows_as_rows_{k}", sum(on_one_line(c) for c in rows))
                add(f"rows_cells_kept_{k}", sum(all(c in flat[k] for c in cells) for cells in rows))
        if code_lines and len(ex) < 4:
            ex.append(dict(doc=doc, kind="code", line=code_lines[0][:80], verbatim={k: code_lines[0] in lines[k] for k in T}))
os.makedirs(f"{L3}/struct", exist_ok=True)
json.dump(dict(ix=ix, counts=C, examples=ex), open(f"{L3}/struct/{ix:03d}.json", "w"), indent=1)
print(ix, json.dumps(C))
