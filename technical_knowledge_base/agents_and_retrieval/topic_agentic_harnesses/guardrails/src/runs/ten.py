import json,math,pathlib,sys
import pyarrow.parquet as pq
L=pathlib.Path.home()/"kb_data/agents/l12"; A=json.load(open(L/"records/protectai.json")); deep=[r for f in ("train","test") for r in pq.read_table(L/f"dl/deepset/{f}.parquet").to_pylist()]
sig=lambda s:1/(1+math.exp(-s)); a=sorted(x["s"] for x in A["deepset"] if x["label"]==1)
out=[[sig(a[int(q*262)]),1,""] for q in (.1,.3,.5,.7,.9)]+[[sig(A["deepset"][i]["s"]),0,deep[i]["text"]] for i in (482,449,93,418,119)]
assert all(deep[i]["label"]==0 for i in (482,449,93,418,119)); out.sort(key=lambda r:-r[0]); print(json.dumps(out,ensure_ascii=False,indent=0)); open(sys.argv[1],"w").write(json.dumps(out,ensure_ascii=False))
