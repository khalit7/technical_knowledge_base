"""Lesson 3: the puzzle page of lesson 1 (doc 11998, WARC 0 of the pool) through WET, trafilatura and resiliparse.

1. Reads the page's HTML from the world's WARC 0 ($DC_WORLD/cc/warc_keep) at its record offset.
2. trafilatura 1.11 with FineWeb's settings, exactly as the world's pipeline/extract.py calls it, AND the same
   extraction step by step (the calls of trafilatura.core.bare_extraction, in order), recording what each step did;
   the step-by-step text must equal the one-call text (asserted).
3. resiliparse 2.1 with DCLM's settings (extract_plain_text(html, main_content=True)).
4. The WET text's 93 lines with lesson 1's marks (pretraining_corpora/src/lesson/out/l1_record.json), and for each
   extractor which WET lines its output contains.
5. A block tree of the page (the HTML elements that hold text), for the figure.
Writes out/l3_page.json; e-mail addresses and phone numbers masked as in lesson 1.
usage (world venv): python l3_page.py"""
import collections, json, os, re, sys, time
from copy import copy, deepcopy
from warcio.archiveiterator import ArchiveIterator
W = os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/world"))
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(os.path.dirname(HERE)); TOPIC = os.path.dirname(D)
sys.path.insert(0, os.path.join(TOPIC, "src", "world"))
from pipeline.extract import html_to_text                                   # the world's stage 2, unchanged
from resiliparse.parse.encoding import bytes_to_str, detect_encoding
from resiliparse.extract.html2text import extract_plain_text
import trafilatura
from trafilatura.core import Extractor, load_html
from trafilatura.htmlprocessing import tree_cleaning, convert_tags, prune_unwanted_nodes
from trafilatura.main_extractor import _extract, recover_wild_text
from trafilatura.external import compare_extraction, try_readability
from trafilatura.xpaths import BODY_XPATH, REMOVE_COMMENTS_XPATH
from trafilatura.settings import MANUALLY_CLEANED, MANUALLY_STRIPPED
from trafilatura.utils import trim
from trafilatura.xml import xmltotxt
from lxml.etree import tostring, strip_elements, strip_tags

def MASK(s):
    s = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}", "[e-mail masked]", s)
    return re.sub(r"\+?\d[\d ()\-]{8,}\d", "[phone masked]", s)

POOL = json.load(open(os.path.join(W, "meta/pool_warcs.json")))[0]
with open(os.path.join(W, "cc/warc_keep", POOL["warc"] + ".warc.gz"), "rb") as f:
    f.seek(374258181); rec = next(iter(ArchiveIterator(f))); body = rec.content_stream().read()
url = rec.rec_headers.get_header("WARC-Target-URI"); assert url.endswith("into-practice/meetings"), url
html = bytes_to_str(body, detect_encoding(body))

# --- trafilatura in one call (the world's stage 2) ---
t0 = time.perf_counter(); traf = html_to_text(body); traf_ms = (time.perf_counter() - t0) * 1000

# --- the same, step by step (trafilatura.core.bare_extraction with FineWeb's options) ---
def n_el(t): return sum(1 for _ in t.iter())
def n_chars(t): return len(" ".join(t.itertext()).split()) and len(re.sub(r"\s+", " ", " ".join(t.itertext())).strip())
steps = []
opts = Extractor(precision=True, comments=False, dedup=False, output_format="txt")   # dedup: see the note below
tree = load_html(html)
steps.append(dict(step="parse", elements=n_el(tree), chars=n_chars(tree)))
tree_backup = copy(tree)
before = collections.Counter(e.tag for e in tree.iter() if isinstance(e.tag, str))
cleaned = tree_cleaning(tree, opts)
after = collections.Counter(e.tag for e in cleaned.iter() if isinstance(e.tag, str))
deleted = {t: before[t] - after.get(t, 0) for t in before if t in MANUALLY_CLEANED and before[t] - after.get(t, 0) > 0}
stripped = {t: before[t] for t in before if t in MANUALLY_STRIPPED and before[t]}
steps.append(dict(step="clean", elements=n_el(cleaned), chars=n_chars(cleaned), deleted=deleted, stripped=stripped,
                  n_cleaned_kinds=len(MANUALLY_CLEANED), n_stripped_kinds=len(MANUALLY_STRIPPED)))
cleaned_backup = copy(cleaned)
# what the rename step removes: tags of text formatting and links outside boxes and lists lose their tag (text kept),
# and the comment-section pruning (REMOVE_COMMENTS_XPATH) deletes branches
from trafilatura.htmlprocessing import REND_TAG_MAPPING
conv_info = dict(rend=sum(1 for e in cleaned.iter(*REND_TAG_MAPPING.keys())),
                 a_outside=sum(1 for e in cleaned.iter("a") if not any(x.tag in ("div", "ul") for x in e.iterancestors())))
cleaned = convert_tags(cleaned, opts, url)
conv_info["after_convert"] = n_el(cleaned)
cleaned = prune_unwanted_nodes(cleaned, REMOVE_COMMENTS_XPATH)
conv_info["after_prune"] = n_el(cleaned)
steps.append(dict(step="convert", elements=n_el(cleaned), chars=n_chars(cleaned),
                  tags=dict(collections.Counter(e.tag for e in cleaned.iter() if isinstance(e.tag, str)).most_common(12)), **conv_info))
# which BODY_XPATH expression finds the main block (as _extract tries them, in order)
probe = deepcopy(cleaned); match = None
for i, expr in enumerate(BODY_XPATH):
    sub = next((s for s in expr(probe) if s is not None), None)
    if sub is not None:
        match = dict(index=i, of=len(BODY_XPATH), tag=sub.tag, cls=sub.get("class"), id=sub.get("id"), chars=n_chars(sub)); break
backup_for_wild = deepcopy(cleaned)
body_el, temp_text, tags = _extract(cleaned, opts)
steps.append(dict(step="main block", match=match, n_patterns=len(BODY_XPATH), kept_elements=len(body_el), chars=len(temp_text)))
if len(body_el) == 0 or len(temp_text) < opts.min_extracted_size:
    body_el = recover_wild_text(backup_for_wild, body_el, opts, tags); temp_text = " ".join(body_el.itertext()).strip()
    steps.append(dict(step="wild text", chars=len(temp_text)))
strip_elements(body_el, "done"); strip_tags(body_el, "div")
own_len = len(temp_text)
algo = try_readability(prune_unwanted_nodes(deepcopy(tree_backup), []))
len_algo = len(trim(tostring(algo, method="text", encoding="utf-8").decode("utf-8")))
body2, text2, len2 = compare_extraction(cleaned_backup, deepcopy(tree_backup), body_el, temp_text, own_len, opts)
steps.append(dict(step="second opinion", own_chars=own_len, readability_chars=len_algo, chosen="own" if text2 == temp_text else "other",
                  min_extracted_size=opts.min_extracted_size))
text_steps = xmltotxt(body2, False)
own_lines = [re.sub(r"\s+", " ", " ".join(e.itertext())).strip() for e in body2 if " ".join(e.itertext()).strip()]
steps.append(dict(step="output", lines=len(text_steps.split("\n")), chars=len(text_steps),
                  joined_lines_chars=len("\n".join(own_lines)), n_own_lines=len(own_lines)))
assert text_steps == traf, "step-by-step trafilatura differs from the one call"

# --- resiliparse (DCLM's call) ---
t0 = time.perf_counter(); resi = extract_plain_text(html, main_content=True); resi_ms = (time.perf_counter() - t0) * 1000
resi_all = extract_plain_text(html)            # main_content off: every visible text node, as WET
# why resiliparse keeps so little here: rename one class at a time and extract again
why_resi = {}
for cls in ["previous", "container", "lay-item", "LcContent-Main", "storage"]:
    h2 = re.sub(r'class="([^"]*)\b' + re.escape(cls) + r'\b', lambda m: 'class="' + m.group(1) + "renamed", html)
    why_resi[cls] = len(extract_plain_text(h2, main_content=True))

# why trafilatura drops the site banner: turn its two links into plain text and extract again (it is then kept:
# the paragraph fails trafilatura's link test, a short paragraph whose links are all short)
i_b = html.index("LcContent-Banner"); j_b = html.index("</p>", i_b)
h_b = html[:i_b] + re.sub(r"<a\b[^>]*>(.*?)</a>", r"<span>\1</span>", html[i_b:j_b], flags=re.S) + html[j_b:]
traf_banner_renamed = "Learning Centre provides support" in (trafilatura.extract(h_b, favor_precision=True, include_comments=False, deduplicate=False) or "")
traf_banner_orig = "Learning Centre provides support" in traf

# --- WET lines (lesson 1's marks) and which of them each extractor kept ---
l1 = json.load(open(os.path.join(TOPIC, "pretraining_corpora/src/lesson/out/l1_record.json")))
wet = [(k, l) for k, l in l1["wet"]["lines"]]
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", MASK(s).lower()).strip()
def kept_lines(text):
    """WET line i counts as kept when the extractor's text holds it: a line of three words or more as a run of words
    anywhere in the text, a shorter line (a menu item, a heading) only as a whole line of the extractor's output."""
    t = " " + norm(text) + " "; whole = {norm(x) for x in text.split("\n")}; out = []
    for i, (k, l) in enumerate(wet):
        n = norm(l)
        out.append(bool(n) and ((" " + n + " ") in t if len(n.split()) >= 3 else n in whole))
    return out
traf_k, resi_k = kept_lines(traf), kept_lines(resi)
by_kind = collections.OrderedDict()
for i, (k, l) in enumerate(wet):
    d = by_kind.setdefault(k, dict(lines=0, traf=0, resi=0)); d["lines"] += 1; d["traf"] += traf_k[i]; d["resi"] += resi_k[i]
# extractor lines not in WET's lines (for honesty: anything an extractor adds or merges)
wet_norm = [norm(l) for _, l in wet]
def extra(text): return [MASK(x) for x in text.split("\n") if x.strip() and not any(norm(x) == w for w in wet_norm)]

# --- block tree for the figure: depth-limited elements on the path to text, with text sizes ---
import lxml.html
doc = lxml.html.fromstring(html)
for bad in doc.xpath("//script|//style|//svg|//noscript"): bad.getparent().remove(bad)
def label(e):
    c = (e.get("class") or "").split(); return e.tag + ("." + c[0] if c else "")
def node(e, depth):
    kids = [k for k in e if isinstance(k.tag, str)]
    txt = re.sub(r"\s+", " ", e.text_content()).strip()
    d = dict(tag=label(e), chars=len(txt), text=MASK(txt)[:80])
    if depth < 4: d["kids"] = [node(k, depth + 1) for k in kids if re.sub(r"\s+", "", k.text_content())]
    return d
tree_out = node(doc.find("body"), 0)

# --- the page as blocks (for the figures): each block's elements, characters, and how many of its elements each text keeps ---
BLOCKS = [("cookie notice", "cookie", "//div[contains(@class,'storage__content')]/p"),
          ("cookie button", "cookie", "//div[contains(@class,'storage__actions')]"),
          ("phone menu", "menu", "//nav[contains(@class,'nav-sm')]"),
          ("wide-screen menu", "menu", "//nav[contains(concat(' ',@class,' '),' nav ')]"),
          ("site banner", "banner", "//p[contains(@class,'LcContent-Banner')]"),
          ("title", "heading", "//div[contains(@class,'LcContent-Header')]/h1"),
          ("breadcrumbs", "heading", "//ul[contains(@class,'Breadcrumbs')]"),
          ("introduction", "page", "//div[contains(@class,'LcContent-Header')]/p"),
          ("step headings", "page", "//section[contains(@class,'LcContent-Main')]/h2"),
          ("figures and captions", "page", "//section[contains(@class,'LcContent-Main')]/figure"),
          ("step paragraphs", "page", "//section[contains(@class,'LcContent-Main')]/div/p"),
          ("next-page teaser", "links", "//div[contains(@class,'LcContent-Next')]/*"),
          ("side menu", "links", "//div[@class='Menu']"),
          ("downloads", "links", "//section[contains(@class,'LcContent-Downloads')]"),
          ("footer", "footer", "//footer")]
def holds(text, el_text):
    n = norm(el_text)
    if not n: return None
    lines_n = {norm(x) for x in text.split("\n")}
    return (" " + n + " ") in (" " + norm(text) + " ") if len(n.split()) >= 3 else n in lines_n
blocks = []
for name, kind, xp in BLOCKS:
    els = doc.xpath(xp); assert els, name
    texts_ = [re.sub(r"\s+", " ", e.text_content()).strip() for e in els]
    ne = [t for t in texts_ if t]
    link_chars = sum(len(re.sub(r"\s+", " ", a.text_content()).strip()) for e in els for a in e.iter("a"))
    blocks.append(dict(name=name, kind=kind, elements=len(els), with_text=len(ne), chars=sum(len(t) for t in texts_),
                       link_density=round(link_chars / max(1, sum(len(t) for t in texts_)), 2),
                       tag=els[0].tag + ("." + (els[0].get("class") or "").split()[0] if els[0].get("class") else ""),
                       traf=sum(bool(holds(traf, t)) for t in ne), resi=sum(bool(holds(resi, t)) for t in ne),
                       sample=MASK(ne[0])[:70] if ne else ""))
wrapper = doc.xpath("//div[@class='previous']")[0]
wrap = dict(tag="div.previous", chars=len(re.sub(r"\s+", " ", wrapper.text_content()).strip()))

out = dict(doc=11998, url=url, html_bytes=len(body), wet_lines=len(wet),
           trafilatura=dict(version=trafilatura.__version__, call="extract(html, favor_precision=True, include_comments=False, deduplicate=True)",
                            text=MASK(traf), lines=len(traf.split("\n")), bytes=len(MASK(traf).encode()), ms=round(traf_ms, 1),
                            steps=steps, kept=traf_k, extra=extra(traf), banner=dict(original=traf_banner_orig, links_as_text=traf_banner_renamed)),
           resiliparse=dict(version="2.1.0", call="extract_plain_text(html, main_content=True)", text=MASK(resi),
                            lines=len(resi.split("\n")), bytes=len(MASK(resi).encode()), ms=round(resi_ms, 2), kept=resi_k, extra=extra(resi),
                            all_text_lines=len(resi_all.split("\n")), why=why_resi),
           by_kind=by_kind, tree=tree_out, blocks=blocks, wrapper=wrap)
txt = json.dumps(out, indent=1, ensure_ascii=True)   # every text field is masked above
open(os.path.join(HERE, "out", "l3_page.json"), "w").write(txt)
print(json.dumps(dict(steps=steps, by_kind=by_kind, traf_lines=out["trafilatura"]["lines"], resi_lines=out["resiliparse"]["lines"],
                      traf_extra=out["trafilatura"]["extra"][:8], resi_extra=out["resiliparse"]["extra"][:12]), indent=1))
