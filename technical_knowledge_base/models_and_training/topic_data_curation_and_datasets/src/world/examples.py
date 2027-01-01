"""Short, harmless example pages for the drawings (world_data.js), chosen by rule and then read by a person.
extraction: a page's WET lines, each marked kept if trafilatura's main text contains it.
c4_lines:   a page's trafilatura lines, each marked with the C4 line rule that drops it (or kept).
Personal data is masked (e-mail addresses, phone numbers); only the site's domain is shown.
usage: examples.py candidates <ix>   (prints candidates)  |  examples.py build   (writes meta/examples.json from CHOSEN)"""
import json, re, sys
import pyarrow.parquet as pq
import world
from pipeline.rules import POLICY

CHOSEN = {"extraction": 14518, "c4_lines": 11998}     # read by a person: harmless, no personal data (2026-12-28)

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"); PHONE = re.compile(r"\+?\d[\d ()-]{7,}\d")
def mask(t): return PHONE.sub("[phone]", EMAIL.sub("[e-mail]", t))
def domain(u): return re.sub(r"^www\.", "", u.split("/")[2])


def c4_reason(line):
    s = line.strip(); words = s.split(); low = s.lower()
    if any(len(w) > 1000 for w in words): return "a word over 1,000 characters"
    if len(words) < 3: return "fewer than 3 words"
    if "javascript" in low: return "mentions javascript"
    if any(p in low for p in POLICY): return "cookie or policy notice"
    return ""


def extraction_lines(wet, traf):
    kept = set(l.strip() for l in traf.splitlines() if l.strip())
    return [{"t": mask(l.strip()), "keep": l.strip() in kept, "why": "" if l.strip() in kept else "not in trafilatura's main text"}
            for l in wet.splitlines() if l.strip()]


def pages(ix):
    wet = {d["doc"]: d for d in world.read_docs(ix, "wet", ("doc", "url", "text"))}
    traf = {d["doc"]: d for d in world.read_docs(ix, "warc", ("doc", "url", "text"))}
    st = pq.read_table(world.path("ids", "first", "per_warc", f"{ix:03d}.parquet")).to_pandas().set_index("doc")
    return wet, traf, st


if __name__ == "__main__" and sys.argv[1] == "candidates":
    ix = int(sys.argv[2]); wet, traf, st = pages(ix)
    for doc, t in traf.items():
        if doc not in wet or st.loc[doc, "stage"] != "": continue
        L = extraction_lines(wet[doc]["text"], t["text"]); n = sum(l["keep"] for l in L)
        if 12 <= len(L) <= 26 and .3 <= n / len(L) <= .7 and max(len(l["t"]) for l in L) < 300 and not EMAIL.search(wet[doc]["text"]):
            print("EXTRACTION", doc, domain(t["url"]), len(L), n)
        C = [c4_reason(l) for l in t["text"].splitlines() if l.strip()]
        if 8 <= len(C) <= 22 and 2 <= sum(map(bool, C)) <= 6 and any("policy" in c or "javascript" in c for c in C):
            print("C4", doc, domain(t["url"]), len(C), sum(map(bool, C)))

if __name__ == "__main__" and sys.argv[1] == "show":
    doc = int(sys.argv[2]); wet, traf, st = pages(doc // 100000)
    print(traf[doc]["url"]); print("--- WET"); print(wet[doc]["text"][:3000]); print("--- trafilatura"); print(traf[doc]["text"][:3000])

if __name__ == "__main__" and sys.argv[1] == "build":
    out = {}
    cut = lambda t, n=150: t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " …"
    d = CHOSEN["extraction"]; wet, traf, st = pages(d // 100000)
    L = extraction_lines(wet[d]["text"], traf[d]["text"])
    out["extraction"] = {"doc": d, "title": "One page, two extractions", "where": domain(traf[d]["url"]) + ", WARC ix 0",
                         "lines": [dict(l, t=cut(l["t"])) for l in L],
                         "note": "Each line of Common Crawl's WET text; kept means trafilatura's main text has the same line. Trafilatura also keeps the chat widget's buttons."}
    d = CHOSEN["c4_lines"]; wet, traf, st = pages(d // 100000)
    L = [{"t": cut(mask(l.strip())), "keep": not c4_reason(l), "why": c4_reason(l)} for l in traf[d]["text"].splitlines() if l.strip()]
    out["c4_lines"] = {"doc": d, "title": "C4's line rules on one page", "where": domain(traf[d]["url"]) + ", WARC ix 0",
                       "lines": L, "note": "Trafilatura's text of the page; C4's rules delete single lines (the page stays). Long lines are cut here for room."}
    json.dump(out, open(world.path("meta", "examples.json"), "w"), indent=1); print({k: len(v["lines"]) for k, v in out.items()})
