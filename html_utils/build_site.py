"""Build the public reading site from the repo: every page's index.html (and img/), a home page with the whole tree,
links between pages rewritten from Notion URLs to site paths, and a small bar on each page (home, breadcrumb, search).
The home page opens with What's new (the tech-news issues, papers and articles, html_utils/whats_new.py), then the learning map
(html_utils/learning_map.py): the build fails when the prerequisite graph has an error, or when an issue or paper lacks
the data its What's new card needs (whats_new.check).

usage: python3 html_utils/build_site.py [out dir, default site/] [base path, default /]
       the GitHub Pages site lives under /technical_knowledge_base/, so CI passes that as the base path
then:  (cd html_utils && NPM_CONFIG_USERCONFIG= npx -y pagefind@1.3.0 --site ../site)   full-text search index
The site is a build output (gitignored); CI builds and deploys it (.github/workflows/site.yml).
Also written at the site root: kb_index.json (path, title, id, prereqs, headings and a one-line summary per page, for the AI buddy's
knowledge-base search) kb_buddy.js (the AI buddy, html_utils/kb_buddy.js), kb_s3.js (the template's 3D renderer, for the buddy's generated visuals on pages without one), whose address, with a version stamp, goes into each
page's buddy loader (the kb-buddy block) as data-src. The bar is inserted at each page's first closing head tag and opening body tag,
so no inline script may contain those literally.
The site also installs as an app (Add to Home Screen on an iPad or iPhone, Add to Dock on a Mac, Install in Chrome): manifest.webmanifest
and app_icon.png at the site root, linked from every page's head. Opened from an iPad's or iPhone's Home Screen, Safari keeps the
reader's saved data (the buddy's key, token and notes), which it clears from an ordinary tab after about a week without a visit. Such an
app has no tabs or address bar and may reopen on the home page, so the home page offers "Continue reading": the AI buddy keeps where
the reader is (page, tab and place on it, the synced setting kb.last; each page carries its display title as <meta name="kb-title">)
and the link opens the page there (#kb-resume). The home page loads the AI buddy too (its html is marked data-kb-home): there, Ask is
a question about the whole knowledge base.
A page that moved to another folder lists its former paths in pages.json, "former": ["technical_knowledge_base/..."]. Each former address
becomes a redirect that keeps the #part, Continue reading opens the new address, and the page names them in <meta name="kb-former">, where
the AI buddy reads the notes kept under them. The build stops when a former path is a live page or is listed twice.
"""
import hashlib, html, json, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import learning_map
import whats_new

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "site"
BASE = sys.argv[2] if len(sys.argv) > 2 else "/"
pages = json.loads((ROOT / "technical_knowledge_base/pages.json").read_text())["pages"]
by_path = {p["path"]: p for p in pages}
by_id = {p["id"].replace("-", ""): p for p in pages}
for _p in pages:
    for _a in _p.get("aliases", []):
        by_id.setdefault(_a.replace("-", ""), _p)
BUDDY = (ROOT / "html_utils/kb_buddy.js").read_text()
BUDDY_SRC = BASE + "kb_buddy.js?v=" + hashlib.sha1(BUDDY.encode()).hexdigest()[:10]   # a new stamp whenever the buddy changes, so browsers fetch it again
# Continue reading opens a page with #kb-resume: the page stays hidden until the AI buddy has put it back where the reader was (at most 2.5 s)
RESUME = ('<style>html.kb-resuming body{visibility:hidden}</style><script>if(location.hash==="#kb-resume"){document.documentElement.classList.add("kb-resuming");'
          'setTimeout(function(){document.documentElement.classList.remove("kb-resuming")},2500)}</script>')
# the loader every page carries (written by apply_buddy.py), for the home page, which this script writes
HOME_BUDDY = (f'<script id="kb-buddy" data-src="{BUDDY_SRC}">\n' + (ROOT / "html_utils/kb_buddy_loader.js").read_text().rstrip("\n")
              + '\n</script><!--/kb-buddy-->')
# the paper reader (html_utils/kb_reader.js): a paper page whose pages.json entry has "reader": {"arxiv": "<id>v<n>"} gets paper/ next to
# it: the paper's PDF from arXiv (the site keeps no copy), drawn by pdf.js, with the AI buddy and its own notes, readable offline once opened
READER = (ROOT / "html_utils/kb_reader.js").read_text()
READER_SRC = BASE + "kb_reader.js?v=" + hashlib.sha1(READER.encode()).hexdigest()[:10]
READER_CSS = (ROOT / "html_utils/kb_reader.css").read_text()
PDFJS_VERSION = "6.5.438"   # html_utils/lib/pdfjs (its README says how to update it); published in a folder named by its version
PDFJS = BASE + f"lib/pdfjs-{PDFJS_VERSION}/"
THEME = re.search(r"<style>.*?</style>", (ROOT / ".claude/skills/explainer-page/build/templates/01_head.html").read_text(), re.S).group(0)
NEWS, PAPERS, ARTICLES = "technical_knowledge_base/whats_new/tech_news", "technical_knowledge_base/whats_new/papers", "technical_knowledge_base/whats_new/articles"
SECTIONS = ["Models & training", "Systems & performance", "Agents & retrieval", "Measurement", "Engineering foundations"]  # What's new sits above them


def url(p):
    return BASE + p["path"].removeprefix("technical_knowledge_base/") + "/"


def former_urls(p):
    return [url({"path": f}) for f in p.get("former", [])]


def former_problems():
    """what is wrong with the "former" lists: a former path must lead to exactly one page and must not be a page itself"""
    out, seen = [], {}
    for p in pages:
        fs = p.get("former", [])
        if not isinstance(fs, list):
            out.append(f'{p["path"]}: "former" must be a list of paths')
            continue
        if fs and p.get("reader"):   # its paper/ page has notes and an offline copy of its own, which this does not carry over
            out.append(f'{p["path"]}: "former" is not supported on a page with a "reader"')
        for f in fs:
            if not isinstance(f, str) or not re.fullmatch(r"technical_knowledge_base(/[a-z0-9_]+)+", f):
                out.append(f'{p["path"]}: former path {f!r} is not a page path (technical_knowledge_base/...)')
            elif f in by_path:
                out.append(f'{p["path"]}: former path {f} is a live page')
            elif f in seen:
                out.append(f'{p["path"]}: former path {f} is listed twice (also on {seen[f]})')
            else:
                seen[f] = p["path"]
    return out


def parent(p):
    path = p["path"]
    while "/" in path:
        path = path.rsplit("/", 1)[0]
        if path in by_path:
            return by_path[path]
    return None


def children(p):
    return [c for c in pages if parent(c) is p]


def section(p):
    while p and not p.get("section"):
        p = parent(p)
    return p.get("section") if p else None


def title(p):
    """the title readers see: topic pages by their name ("Topic: llm-architecture" -> "LLM architecture")"""
    return learning_map.topic_name(p["title"])


# the section colours, the same as the home page's learning map (html_utils/learning_map.py); index = SECTIONS
SEC_LIGHT = ["#3072c1", "#b0540e", "#1c8742", "#8559b2", "#ae4976"]
SEC_DARK = ["#7cb4fc", "#ee9a69", "#76c788", "#c39dee", "#ed90b5"]
BAR_CSS = ("""<style id="kb-bar-css">#kb-bar{font:13px/1.5 ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;max-width:920px;margin:0 auto;padding:8px 16px 0;display:flex;flex-wrap:wrap;gap:4px 10px;align-items:center;color:var(--mute,#787774)}
#kb-bar a{color:inherit;text-decoration:none}#kb-bar a:hover{color:var(--acc,#2f6fb5)}#kb-bar .s{margin-left:auto}
#kb-bar .d{display:inline-block;width:7px;height:7px;border-radius:50%;margin:0 6px 1px 0;vertical-align:middle;background:var(--kb-sc)}"""
           + "".join(f"#kb-bar.k{i}{{--kb-sc:{c}}}" for i, c in enumerate(SEC_LIGHT))
           + "@media (prefers-color-scheme:dark){" + "".join(f"#kb-bar.k{i}{{--kb-sc:{c}}}" for i, c in enumerate(SEC_DARK)) + "}</style>")


# the site as an app: its name and icon, linked from every page (the icon is also the browser tab's)
APP = (f'<link rel="manifest" href="{BASE}manifest.webmanifest"><link rel="icon" href="{BASE}app_icon.png">'
       f'<link rel="apple-touch-icon" href="{BASE}app_icon.png"><meta name="apple-mobile-web-app-title" content="Knowledge base">')
MANIFEST = {"name": "Technical knowledge base", "short_name": "Knowledge base", "start_url": BASE, "scope": BASE, "display": "standalone",
            "icons": [{"src": BASE + "app_icon.png", "sizes": "512x512", "type": "image/png"}]}


def bar(p, here=None):
    """the bar above a page; here: on a reader page, what it is (its crumbs end with the paper's own page)"""
    crumbs, q = [], parent(p)
    while q:
        crumbs.insert(0, q)
        q = parent(q)
    sec = section(p)
    k = SECTIONS.index(sec) if sec in SECTIONS else None
    parts = [f'<a href="{BASE}">Knowledge base</a>'] + [f'<a href="{url(c)}">' + ('<i class="d"></i>' if k is not None and i == 0 else "")
                                                      + f'{html.escape(title(c))}</a>' for i, c in enumerate(crumbs)]
    cls = f' class="k{k}"' if k is not None else ""
    if here:   # a reader page: the paper's own page is the last crumb
        parts.append(f'<a href="{url(p)}">' + ('<i class="d"></i>' if k is not None and not crumbs else "") + f'{html.escape(title(p))}</a>')
    rd = f'<a class="s" href="{url(p)}paper/">Original paper</a>' if p.get("reader") and not here else ""
    sc = "" if rd else ' class="s"'
    return f'<nav id="kb-bar"{cls} data-pagefind-ignore>{" / ".join(parts)}{rd}<a{sc} href="{BASE}#search">Search</a></nav>'


def relink(s):
    def rep(m):
        pid, frag = m.group(1).replace("-", ""), m.group(2) or ""
        p = by_id.get(pid)
        if not p:
            return m.group(0)
        return f'href="{url(p)}{frag}"'
    s = re.sub(r'href="https://(?:app\.notion\.com|www\.notion\.so)/p/([0-9a-f-]{32,36})(#[^"]*)?"', rep, s)
    # site links open in the same tab; outside links keep target=_blank
    s = re.sub(r'(<a href="' + re.escape(BASE) + r'[^"]*")\s+target="_blank"\s+rel="noopener noreferrer"', r"\1", s)
    # Notion URLs left inside script data or built by concatenation go through /p/<id>/, a redirect page
    for m in re.finditer(r"(?:app\.notion\.com|www\.notion\.so)/p/([0-9a-f]{32})", s):
        REFS.add(m.group(1))
    return re.sub(r"https://(?:app\.notion\.com|www\.notion\.so)/p/", BASE + "p/", s)


REFS = set()


def redirects():
    # a page merged into another keeps working: its old id is listed in the survivor's "aliases"
    alias = {a.replace("-", ""): p for p in pages for a in p.get("aliases", [])}
    for pid in set(by_id) | REFS | set(alias):
        p = by_id.get(pid) or alias.get(pid)
        to = url(p) if p else f"https://app.notion.com/p/{pid}"
        d = OUT / "p" / pid
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Redirect</title><meta name="robots" content="noindex">'
                                      f'<script>location.replace({json.dumps(to)}+location.hash)</script><a href="{to}">{html.escape(p["title"]) if p else "Open in Notion"}</a>')


def tree(p, depth=0):
    kids = sorted(children(p), key=lambda c: c["title"]) if "whats_new/" in p["path"] else children(p)
    li = f'<li><a href="{url(p)}">{html.escape(title(p))}</a>'
    if kids:
        open_ = " open" if depth == 0 and len(kids) < 20 else ""
        li += f'<details{open_}><summary>{len(kids)} pages</summary><ul>' + "".join(tree(c, depth + 1) for c in kids) + "</ul></details>"
    return li + "</li>"


def stats():
    """the count line under the title: built pages, topics, hours of core reading (the first number of each page's
    "Reading: N min" line)"""
    built = [p for p in pages if (ROOT / p["path"] / "index.html").exists()]
    mins = sum(learning_map.reading(p["path"])[0] or 0 for p in built)
    topics = sum(1 for p in built if p["title"].startswith("Topic: "))
    return len(built), topics, round(mins / 60)


def home():
    roots = [p for p in pages if parent(p) is None]
    body, nsec = "", 0
    for k, sec in enumerate(SECTIONS):
        rs = [p for p in roots if p.get("section") == sec]
        if rs:
            n = sum(1 + len(desc(r)) for r in rs)
            nsec += n
            body += (f'<div class="sec s{k}"><h3><i></i>{html.escape(sec)}<span>{n} pages</span></h3><ul>'
                     + "".join(tree(r) for r in rs) + "</ul></div>")
    npages, ntopics, hours = stats()
    # Continue reading saved at a moved page's former address: its address and title now (nothing is added when no page has moved)
    moved = json.dumps({f: [url(p), title(p)] for p in pages for f in former_urls(p)}, ensure_ascii=False).replace("<", "\\u003c")
    follow = f"const m=({moved})[String(l.p).replace(/index\\.html$/,'')];if(m)[l.p,l.t]=m;" if moved != "{}" else ""
    body = (whats_new.home(pages, url, by_id, by_path[NEWS], by_path[PAPERS], by_path.get(ARTICLES)) + learning_map.section(url, KB)
            + f'<details class="all"><summary>All pages by section<span>{nsec} pages</span></summary><div class="secs">{body}</div></details>')

    return f"""<!doctype html><html lang="en" data-kb-home><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Technical knowledge base</title><meta name="description" content="Khalid's technical knowledge base: {npages} pages in {ntopics} topics, with a learning map of the order to study them in.">
{APP}<link href="{BASE}pagefind/pagefind-ui.css" rel="stylesheet"><script src="{BASE}pagefind/pagefind-ui.js"></script>{HOME_BUDDY}
<style>:root{{--bg:#fff;--ink:#2f3437;--mute:#6f6e69;--line:#e9e9e7;--acc:#2f6fb5;--card:#fff;--cardln:rgba(31,35,40,.10);
 --pagefind-ui-scale:.78;--pagefind-ui-primary:#2f6fb5;--pagefind-ui-border:rgba(31,35,40,.16);--pagefind-ui-border-width:1px;--pagefind-ui-border-radius:12px;--pagefind-ui-font:inherit}}
@media (prefers-color-scheme:dark){{:root{{--bg:#191919;--ink:#e6e5e3;--mute:#9b9a97;--line:#2f2f2f;--acc:#6ea8e6;--card:#212123;--cardln:rgba(255,255,255,.08);color-scheme:dark;
 --pagefind-ui-primary:#e6e5e3;--pagefind-ui-text:#e6e5e3;--pagefind-ui-background:#212123;--pagefind-ui-border:rgba(255,255,255,.14);--pagefind-ui-tag:#2a2a2c}}}}
html{{background:var(--bg)}}
body{{margin:0;color:var(--ink);font:15px/1.6 ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased}}
.w{{max-width:1120px;margin:0 auto;padding:0 16px 56px;box-sizing:border-box}}@media (min-width:1000px){{.w{{padding:0 24px 64px}}}}
a{{color:var(--acc);text-decoration:none}}a:hover{{text-decoration:underline;text-underline-offset:3px}}
.glow{{position:relative;isolation:isolate;overflow:hidden}}.hero{{padding-top:44px;padding-bottom:4px}}
.glow::before{{content:"";position:absolute;inset:-40px 0 auto;height:440px;z-index:-1;pointer-events:none;
 background:radial-gradient(38% 60% at 18% 32%,color-mix(in oklab,var(--s0) 15%,transparent),transparent 70%),
  radial-gradient(34% 56% at 78% 18%,color-mix(in oklab,var(--s3) 12%,transparent),transparent 70%),
  radial-gradient(30% 50% at 52% 0%,color-mix(in oklab,var(--s2) 7%,transparent),transparent 70%)}}
@media (prefers-color-scheme:dark){{.glow::before{{background:radial-gradient(38% 60% at 18% 32%,color-mix(in oklab,var(--s0) 16%,transparent),transparent 70%),
  radial-gradient(34% 56% at 78% 18%,color-mix(in oklab,var(--s3) 13%,transparent),transparent 70%),
  radial-gradient(30% 50% at 52% 0%,color-mix(in oklab,var(--s2) 7%,transparent),transparent 70%)}}}}
h1{{font-size:34px;font-weight:650;letter-spacing:-.022em;line-height:1.1;margin:0}}
.tag{{font-size:16.5px;color:var(--mute);margin:10px 0 0;max-width:68ch}}
.stats{{display:flex;flex-wrap:wrap;gap:6px 8px;margin:16px 0 22px;padding:0;list-style:none;font-size:13px;color:var(--mute);font-variant-numeric:tabular-nums}}
.stats li{{padding:3px 11px;border:1px solid var(--cardln);border-radius:999px;background:color-mix(in oklab,var(--card) 70%,transparent)}}.stats b{{color:var(--ink);font-weight:600}}
#search{{position:relative;max-width:760px}}.kb-lastrow{{min-height:46px;margin:12px 0 0}}
#kb-last{{display:inline-flex;align-items:center;gap:6px;min-height:40px;margin:0;padding:0 16px;border:1px solid var(--cardln);border-radius:999px;background:var(--card);font-size:14px;color:var(--mute);text-decoration:none}}#kb-last[hidden]{{display:none}}#kb-last b{{font-weight:600;color:var(--acc)}}@media (hover:hover){{#kb-last:hover{{border-color:var(--acc)}}}}
#search .pagefind-ui__search-input{{font-weight:400;box-shadow:0 1px 2px rgba(31,35,40,.05),0 4px 14px rgba(31,35,40,.06);transition:border-color 150ms cubic-bezier(.2,0,0,1),box-shadow 150ms cubic-bezier(.2,0,0,1)}}
#search .pagefind-ui__search-input::placeholder{{color:var(--mute);opacity:1}}
#search .pagefind-ui__search-input:focus{{outline:none;border-color:var(--acc);box-shadow:0 0 0 4px color-mix(in oklab,var(--acc) 22%,transparent)}}
#search .pagefind-ui__form::before{{opacity:.6}}
.kbd{{position:absolute;right:12px;top:12px;font:12px/1 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--mute);padding:5px 7px;border:1px solid var(--cardln);border-radius:6px;background:var(--bg);pointer-events:none}}
#search:has(.pagefind-ui__search-input:focus) .kbd,#search:has(.pagefind-ui__search-input:not(:placeholder-shown)) .kbd,#search:not(:has(.pagefind-ui__search-input)) .kbd{{display:none}}
details.all{{margin:48px 0 0;border-top:1px solid var(--line);padding-top:16px}}
details.all>summary{{font-size:18px;font-weight:600;color:var(--ink);cursor:pointer;list-style:none;width:max-content}}details.all>summary::-webkit-details-marker{{display:none}}
details.all>summary::before{{content:"";display:inline-block;width:7px;height:7px;margin:0 12px 3px 2px;border-right:2px solid var(--mute);border-bottom:2px solid var(--mute);transform:rotate(-45deg);transition:transform 200ms cubic-bezier(.2,0,0,1)}}
details.all[open]>summary::before{{transform:rotate(45deg)}}details.all>summary span{{font-size:13px;font-weight:400;color:var(--mute);margin-left:10px;font-variant-numeric:tabular-nums}}
.secs{{margin-top:16px;column-gap:14px}}@media (min-width:900px){{.secs{{columns:2}}}}
.sec{{break-inside:avoid;margin:0 0 14px;display:block;padding:14px 18px 12px;border:1px solid var(--cardln);border-radius:12px;background:var(--card);box-shadow:0 1px 1px rgba(31,35,40,.04),0 2px 4px rgba(31,35,40,.04);font-size:14.5px;line-height:1.5;min-width:0}}
.sec h3{{display:flex;align-items:center;gap:8px;margin:0 0 6px;font-size:12px;font-weight:650;text-transform:uppercase;letter-spacing:.06em;color:var(--ink)}}
.sec h3 i{{width:8px;height:8px;border-radius:50%;background:var(--sc,var(--mute))}}.sec h3 span{{margin-left:auto;font-weight:400;text-transform:none;letter-spacing:0;color:var(--mute);font-variant-numeric:tabular-nums}}
.sec ul{{padding-left:18px;margin:2px 0}}.sec>ul{{padding-left:0;list-style:none}}.sec>ul>li{{margin:6px 0}}.sec>ul>li>a{{font-weight:600}}.sec li{{margin:2px 0}}
.sec summary{{color:var(--mute);font-size:12.5px;cursor:pointer;width:max-content}}.sec summary:hover{{color:var(--ink)}}
@media (prefers-color-scheme:dark){{html::after{{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;opacity:.035;
 background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .9 0'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)'/%3E%3C/svg%3E")}}}}
@media (max-width:640px){{.hero{{padding-top:30px}}h1{{font-size:26px}}.tag{{font-size:15px}}}}
@media (prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
{learning_map.CSS}
{whats_new.CSS}</style></head>
<body><div class="glow"><header class="hero w"><h1>Technical knowledge base</h1>
<p class="tag">Deep, visual explanations of how modern AI systems work: what's new each week, and a map of the order to learn it all in.</p>
<ul class="stats" aria-label="Size of the knowledge base"><li><b>{npages}</b> pages</li><li><b>{ntopics}</b> topics</li><li><b>{len(SECTIONS)}</b> sections</li><li><b>{hours}</b> h of core reading</li></ul>
<div id="search"><span class="kbd" aria-hidden="true">/</span></div><div class="kb-lastrow"><a id="kb-last" hidden data-pagefind-ignore>Continue reading: <b></b></a></div></header></div><div class="w">{body}</div>
<script>(function(){{function f(){{const c=document.getElementById('kb-last');try{{const l=JSON.parse(localStorage.getItem('kb.last'))||{{}},a=c.querySelector('b');{follow}c.hidden=!(typeof l.p==='string'&&l.p.startsWith({json.dumps(BASE)})&&l.p.length>{len(BASE)}&&new URL(l.p,location.href).origin===location.origin);if(!c.hidden){{c.href=l.p+'#kb-resume';a.textContent=l.t||'the last page you read'}}}}catch(e){{c.hidden=true}}}}f();window.kbLastRender=f;addEventListener('pageshow',e=>{{if(e.persisted)f()}})}})()
window.addEventListener('DOMContentLoaded',()=>{{try{{new PagefindUI({{element:'#search',showSubResults:true,showImages:false,baseUrl:'{BASE}',bundlePath:'{BASE}pagefind/',translations:{{placeholder:'Search all {npages} pages'}}}})}}catch(e){{}}}});
document.addEventListener('keydown',e=>{{if(e.key!=='/'||e.metaKey||e.ctrlKey||e.altKey||e.target.closest('input,textarea,select,[contenteditable]'))return;const i=document.querySelector('#search input');if(i){{e.preventDefault();i.focus()}}}})</script>
</body></html>"""


def reader(p):
    """the paper reader of a paper page with a "reader" field: paper/, the paper's PDF from arXiv (drawn by pdf.js) with the AI buddy;
    paper/pdf/ (where the PDF view was while the reader also had an HTML view, 2026-11-26) redirects to it"""
    aid = p["reader"]["arxiv"]
    assert re.fullmatch(r"\d{4}\.\d{4,5}v\d+", aid), p["path"] + ': "reader": {"arxiv": "<id>v<n>"}, pinned to a version'
    d = OUT / p["path"].removeprefix("technical_knowledge_base/") / "paper"
    assert p["path"] + "/paper" not in by_path, p["path"] + "/paper is a page: the reader needs that folder"
    u = url(p) + "paper/"
    t = html.escape(title(p))
    (d / "pdf").mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{t}: the original paper</title><meta name="robots" content="noindex">\n{THEME}<style>{READER_CSS}</style>'
        f'{BAR_CSS}{APP}<meta name="kb-title" content="{t}: the original paper">{RESUME}</head>'
        f'<body>{bar(p, "paper")}<div class="w" data-pagefind-ignore="all"><nav class="rd-bar"><a href="{url(p)}">Back to the explainer</a>'
        f'<a class="rd-src" href="https://arxiv.org/abs/{aid}" target="_blank" rel="noopener noreferrer">arXiv {aid}</a></nav>'
        f'<article id="kbPaper" class="rd-pdf" data-kb-noedit><p id="kbPaperStatus" class="rd-st">Loading the paper from arXiv...</p></article></div>'
        f'<script src="{READER_SRC}" data-arxiv="{aid}" data-buddy="{BUDDY_SRC}" data-pdfjs="{PDFJS}"'
        f' data-kbindex="{BASE}kb_index.json" data-sw="{u}sw.js" data-scope="{u}"></script></body></html>')
    (d / "pdf" / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Redirect</title><meta name="robots" content="noindex">'
                                          f'<script>location.replace({json.dumps(u)}+location.hash)</script><a href="{u}">{t}: the original paper</a>')
    (d / "sw.js").write_text((ROOT / "html_utils/kb_reader_sw.js").read_text())


def kb_index():
    """every page for the AI buddy (html_utils/kb_buddy.js): path from the site root, title, id, prerequisite ids, section headings and a
    one-line summary (the first real paragraph); the buddy searches it and links pages Claude names"""
    out = []
    for p in pages:
        f = ROOT / p["path"] / "index.html"
        if not f.exists():
            continue
        s = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", f.read_text(), flags=re.S | re.I)
        txt = lambda h: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))).strip()
        heads = list(dict.fromkeys(t for t in (txt(h) for h in re.findall(r"<h2\b[^>]*>(.*?)</h2>", s, re.S | re.I)) if t))[:14]
        summ = next((t for t in (txt(x) for x in re.findall(r"<p\b[^>]*>(.*?)</p>", s, re.S | re.I)) if len(t) > 80), "")
        if len(summ) > 260:
            summ = summ[:260].rsplit(" ", 1)[0] + "..."
        out.append({"p": p["path"].removeprefix("technical_knowledge_base/"), "t": title(p), "id": p["id"].replace("-", ""),
                    "pre": [x.replace("-", "") for x in p.get("prereqs", [])], "h": heads, "s": summ})
    return {"pages": out}


def desc(p):
    return [c for k in children(p) for c in [k] + desc(k)]


KB = learning_map.KB(pages)


def main():
    fp = former_problems()
    if fp:
        print(*fp, sep="\n")
        sys.exit(f'build stopped: {len(fp)} problem(s) with "former" in technical_knowledge_base/pages.json (see above)')
    err, _, _ = learning_map.check(KB)
    if err:
        sys.exit(f"build stopped: {len(err)} learning map error(s) in technical_knowledge_base/pages.json (see above)")
    wn = whats_new.check(pages)
    if wn:
        print(*wn, sep="\n")
        sys.exit(f"build stopped: {len(wn)} What's new data problem(s) (see above; python3 html_utils/whats_new.py check)")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    n = 0
    for p in pages:
        src = ROOT / p["path"]
        dst = OUT / p["path"].removeprefix("technical_knowledge_base/")
        dst.mkdir(parents=True, exist_ok=True)
        f = src / "index.html"
        if f.exists():
            s = relink(f.read_text())
            if p.get("reader"):   # the paper card's "read it" link (and the PDF link after it) opens the paper reader instead
                aid, rd = p["reader"]["arxiv"], f'<a href="{url(p)}paper/">read the paper here, with the AI buddy</a>'
                s, k = re.subn(r'<a href="https://arxiv\.org/(?:html|pdf)/[0-9.]+(?:v\d+)?"[^>]*>read it \([^<]*\)</a> · <a href="https://arxiv\.org/pdf/[0-9.]+(?:v\d+)?"[^>]*>PDF</a>',
                               rd + f' · <a href="https://arxiv.org/abs/{aid}" target="_blank" rel="noopener noreferrer">arXiv</a>', s, count=1)
                if not k:
                    s, k = re.subn(r'<a href="https://arxiv\.org/(?:html|pdf)/[0-9.]+(?:v\d+)?"[^>]*>read it \([^<]*\)</a>', rd, s, count=1)
                if not k:   # a card without a "read it" link (a page on two papers): the reader's link goes first in its link line
                    s = s.replace('<div class="hero-l">', '<div class="hero-l">' + rd.replace(">read the paper here", f">read arXiv {aid.split('v')[0]} here") + " · ", 1)
            s = s.replace("</head>", BAR_CSS + APP + f'<meta name="kb-title" content="{html.escape(title(p))}">'
                          + (f'<meta name="kb-former" content="{" ".join(former_urls(p))}">' if p.get("former") else "") + RESUME + "</head>", 1)
            s = s.replace('<script id="kb-buddy">', f'<script id="kb-buddy" data-src="{BUDDY_SRC}">', 1)
            s = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + bar(p), s, count=1)
            (dst / "index.html").write_text(s)
            n += 1
            if p.get("reader"):
                reader(p)
        else:  # a parent with no page of its own (Papers, Tech news, Articles): its children as cards (html_utils/whats_new.py)
            main_ = (whats_new.papers_index(pages, url, by_id) if p["path"] == PAPERS else whats_new.news_index(pages, url) if p["path"] == NEWS
                     else whats_new.articles_index(pages, url, by_id) if p["path"] == ARTICLES
                     else "<h1>" + html.escape(p["title"]) + "</h1><ul>" + "".join(f'<li><a href="{url(c)}">{html.escape(c["title"])}</a></li>' for c in children(p)) + "</ul>")
            (dst / "index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                                            f'<title>{html.escape(p["title"])}</title><style>{whats_new.PAGE_CSS}\n{whats_new.CSS}</style>{BAR_CSS}{APP}</head>'
                                            f'<body>{bar(p)}<main class="w">{main_}</main></body></html>')
        if (src / "img").is_dir():
            shutil.copytree(src / "img", dst / "img")
    redirects()
    # the section was "Reference" (folder reference/) until 2026-10-27: old links land on the moved page; the bare
    # section folders (no page of their own) land on the home page's What's new block
    for d in (OUT / "reference", OUT / "whats_new"):
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Redirect</title><meta name="robots" content="noindex">'
                                      f'<script>location.replace({json.dumps(BASE + "#new")})</script><a href="{BASE}#new">What\'s new</a>')
    for p in pages:
        if p["path"].startswith("technical_knowledge_base/whats_new/"):
            d = OUT / ("reference" + p["path"].removeprefix("technical_knowledge_base/whats_new"))
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Redirect</title><meta name="robots" content="noindex">'
                                          f'<script>location.replace({json.dumps(url(p))}+location.hash)</script><a href="{url(p)}">{html.escape(p["title"])}</a>')
    for p in pages:   # a moved page's former addresses (one that was under whats_new/ also had the reference/ address above)
        for u in former_urls(p) + [BASE + "reference/" + u.removeprefix(BASE + "whats_new/") for u in former_urls(p) if u.startswith(BASE + "whats_new/")]:
            d = OUT / u.removeprefix(BASE)
            if (d / "index.html").exists():
                sys.exit(f'build stopped: {p["path"]}: the site already has a page at its former address {u}')
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Redirect</title><meta name="robots" content="noindex">'
                                          f'<script>location.replace({json.dumps(url(p))}+location.hash)</script><a href="{url(p)}">{html.escape(title(p))}</a>')
    (OUT / "index.html").write_text(home())
    (OUT / "kb_buddy.js").write_text(BUDDY)
    (OUT / "kb_reader.js").write_text(READER)
    shutil.copytree(ROOT / "html_utils/lib/pdfjs", OUT / f"lib/pdfjs-{PDFJS_VERSION}", ignore=shutil.ignore_patterns("README.md"))
    (OUT / "kb_s3.js").write_text((ROOT / ".claude/skills/explainer-page/build/templates/25_js_s3.js").read_text())   # the 3D renderer, for the buddy's visuals on pages without their own copy
    (OUT / "kb_index.json").write_text(json.dumps(kb_index(), ensure_ascii=False, separators=(",", ":")))
    (OUT / "manifest.webmanifest").write_text(json.dumps(MANIFEST))
    shutil.copy(ROOT / "html_utils/app_icon.png", OUT / "app_icon.png")
    print(f"site: {n} pages in {OUT}")


if __name__ == "__main__":
    main()
