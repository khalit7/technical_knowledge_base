"""Old recordings (October 2026, langgraph 1.2.14, on a laptop) against the same scripts on langgraph 1.3.6."""
import json,pathlib,re
O=pathlib.Path.home()/"kb_data/agents/l14/old/src/data"; N=pathlib.Path(__file__).parent/"out"
drop={"versions","id","parent","pid","t","task","ids","interrupt_id"}
def walk(a,b,p,out):
    if type(a)!=type(b): out.append((p,str(a)[:110],str(b)[:110])); return
    if isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k in drop: continue
            if k not in a or k not in b: out.append((p+"/"+k,"-" if k not in a else str(a[k])[:90],"-" if k not in b else str(b[k])[:90]))
            else: walk(a[k],b[k],p+"/"+k,out)
    elif isinstance(a,list):
        if len(a)!=len(b): out.append((p,f"len {len(a)}",f"len {len(b)}"))
        for i,(x,y) in enumerate(zip(a,b)): walk(x,y,p+f"[{i}]",out)
    elif a!=b: out.append((p,str(a)[:110],str(b)[:110]))
for f in ("e1_supersteps","e1b_checks","e2_crash","e3_storage","e4_interrupts","e5_more"):
    if not (N/f"{f}.json").exists(): print(f,"MISSING"); continue
    out=[]; walk(json.loads((O/f"{f}.json").read_text()),json.loads((N/f"{f}.json").read_text()),"",out); print("##",f,len(out)); [print("  ",x) for x in out[:14]]
