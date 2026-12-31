"""Copy into this page's Advanced tab, unchanged in content, the two pieces of the course root (as committed at git HEAD)
that lesson 14 takes over: the root's Reading section 8 (rd-s8, "Synthetic pretraining data: when the crawl runs out")
and its Post-training data lab section 5 (pt-s5, "The same web page before and after rephrasing", with its widget).
The root is not edited. Writes parts/30_tab_adv_r.html, parts/41_js_ptr_data.js, parts/42_js_ptr_reph.js.
usage (from src/): python3 lesson/copy_root.py
"""
import json, re, subprocess, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"
def show(p): return subprocess.run(["git", "show", f"HEAD:{ROOT}/{p}"], capture_output=True, text=True, check=True, cwd=H).stdout
def section(html, sid):
    m = re.search(r'<section id="%s">.*?</section>' % sid, html, re.S); assert m, sid; return m.group(0)
root = show("index.html")
rd8 = section(root, "rd-s8")
post = "".join(show(f"src/parts/35_tab_post_{x}.html") for x in "abcde")
pt5 = section(post, "pt-s5")
pt5 = pt5.replace('<a href="#" data-tab="t-read">Reading, section 8</a>', 'the root\'s Reading section 8, copied above')
rd8 = rd8.replace('<a href="#" data-tab="t-post">Post-training data lab</a>', 'the root\'s Post-training data lab, copied below')
rd8 = rd8.replace('<a href="#" data-tab="t-mix">Mixing lab</a>', 'Mixing lab')
for a, b in (("rd-s8", "sy-root-s8"), ("<h2>8. ", "<h3>Root section 8. "), ("</h2>", "</h3>")): rd8 = rd8.replace(a, b, 1)
pt5 = pt5.replace("<h3>", "<h3>Root Post-training data lab, section 5. ", 1)
css = re.search(r"<style>(.*?)</style>", post, re.S).group(1)
css = "\n".join(l.replace("#t-post", "#t-adv") for l in css.splitlines() if "pt-" in l)
open(f"{H}/parts/30_tab_adv_r.html", "w").write(
    '<h2 id="sy-adv-root">A3. Copied from the course root: its synthetic-data section and its rephrasing lab</h2>\n'
    '<p class="small">Two pieces of the course root that this lesson takes over, copied as they were (October and November 2026); their numbers come from the old running example (one WARC file, Apple M1 Pro). Links to "Synthetic data" sections point to the older sections in A1 above.</p>\n'
    f'<style>\n{css}\n</style>\n{rd8}\n{pt5}\n')
ptd = json.loads(re.search(r"window\.PTD=(\{.*\});?\s*$", show("src/parts/35_js_pt_0data.js"), re.S).group(1))
rdp = json.loads(re.search(r"window\.RDP=(\{.*?\});?\s*$", show("src/parts/22_js_rd_page.js").splitlines()[1], re.S).group(1))
open(f"{H}/parts/41_js_ptr_data.js", "w").write("// ---- copied from the course root (lesson/copy_root.py): its Post lab's rephrasing data and RDP.syn ----\n"
    "window.PTR=" + json.dumps({"rephrase": ptd["rephrase"], "syn": rdp["syn"]}, ensure_ascii=True, separators=(",", ":")) + ";\n")
js = show("src/parts/35_js_pt_5reph.js")
mini = """  const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const fmt=(x,d)=>(x==null||!isFinite(x))?'n/a':Number(x).toLocaleString('en-GB',{maximumFractionDigits:d==null?0:d,minimumFractionDigits:d==null?0:d});
  const pct=(x,d)=>fmt(100*x,d==null?1:d)+'%';
  const TAB='t-adv',onRender=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER[TAB]=window.TAB_RENDER[TAB]||[]).push(f)};
  const visible=()=>{const t=document.getElementById(TAB);return t&&!t.hidden&&t.offsetParent!==null};
  const P={esc,fmt,pct,onRender,onResize:f=>{let t=0;addEventListener('resize',()=>{if(!visible())return;clearTimeout(t);t=setTimeout(f,80)})},
    width:el=>{const w=el&&el.clientWidth;return w&&w>40?w:Math.max(280,Math.min(860,(document.documentElement.clientWidth||900)-60))},
    seg(el,f){el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b||!el.contains(b))return;
      el.querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b?'true':'false')});f(b.dataset.m)})},
    anim(o){const A=RD.anim(o);onRender(()=>A.redraw());return A}};
  const D={rephrase:window.PTR.rephrase},R=D.rephrase;
"""
js = js.replace("  const P=window.PT,D=P.D,R=D.rephrase,esc=P.esc,fmt=P.fmt,pct=P.pct;\n", mini)
js = js.replace("const SY=window.RDP&&window.RDP.syn;", "const SY=window.PTR.syn;")
js = js.replace("// ---- Post-training data lab:", "// ---- copied from the course root's Post-training data lab (lesson/copy_root.py), drawn in this page's Advanced tab:")
assert "window.PT," not in js and "RDP" not in js
open(f"{H}/parts/42_js_ptr_reph.js", "w").write(js)
print("rd-s8", len(rd8), "pt-s5", len(pt5), "css lines", css.count("\n") + 1, "js", len(js))
