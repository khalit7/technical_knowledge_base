"""Why did the second search die? Saved rollouts of steps 0 to 9 of p1, compared WITHIN the same question."""
import json,re,collections,torch,numpy as np,common as C
from transformers import AutoTokenizer
R=[json.loads(l) for l in open("out/p1/rollouts.jsonl")]; R=[r for r in R if r["step"]<10]; T={r["id"]:r for r in json.load(open("data/train.json"))}
S=C.engine(); b=torch.load("out/p1/batch0.pt",weights_only=False)["out"]; tok=AutoTokenizer.from_pretrained(C.PATH_)
def cov(text,q):
    seen=set()
    for x in C.TC.findall(text)[:C.MAX_SEARCHES]:
        try: seen|=set(S.titles(json.loads(x)["arguments"]["query"]))
        except Exception: pass
    return len(seen&set(T[q]["gold"]))/2
n0=0
for i,r in enumerate(R):
    t=None
    if r["step"]==0: ids=b["completion_ids"][n0][(b["completion_mask"]*b["tool_mask"])[n0].bool()].tolist(); t=tok.decode(ids); n0+=1
    elif r["turns"]: t="".join(x["text"] for x in r["turns"] if x["role"]=="assistant")
    r["cov"]=None if t is None else cov(t,r["qid"]); r["g"]=(r["step"],r["qid"])
print("rollouts",len(R),"with queries saved",sum(r["cov"] is not None for r in R))
f=lambda L,k:round(float(np.mean([r[k] for r in L])),3) if L else None
for n in(0,1,2,"3+"):
    L=[r for r in R if (r["searches"]>=3 if n=="3+" else r["searches"]==n)]
    print("searches",n,"n",len(L),"reward",f(L,"reward"),"f1",f(L,"f1"),"answered in tag",f(L,"tagged"),"| f1 when tagged",f([r for r in L if r["tagged"]],"f1"))
G=collections.defaultdict(list); [G[r["g"]].append(r) for r in R]
D=[];TD=[]
for g in G.values():
    a=[r for r in g if r["searches"]==1]; c=[r for r in g if r["searches"]>=2]
    if a and c: D.append(f2:=np.mean([r["reward"] for r in c])-np.mean([r["reward"] for r in a])); TD.append(np.mean([r["tagged"] for r in c])-np.mean([r["tagged"] for r in a]))
D=np.array(D);rng=np.random.default_rng(0);bs=lambda x:np.percentile(np.array(x)[rng.integers(0,len(x),(10000,len(x)))].mean(1),[2.5,97.5]).round(3)
print("question groups holding both kinds",len(D),"reward(2+ searches) - reward(1): mean",D.mean().round(3),bs(D),"| tagged diff",np.mean(TD).round(3),bs(TD))
print("by coverage (rollouts whose queries were saved):")
for n in(1,2):
    for c in(0,.5,1):
        L=[r for r in R if r["cov"]==c and (r["searches"]==1 if n==1 else r["searches"]>=2)]; print("  searches","1" if n==1 else "2+","gold share",c,"n",len(L),"reward",f(L,"reward"),"f1",f(L,"f1"),"tagged",f(L,"tagged"))
print("\nsteps 0 to 4 only (nearly all second searches are here, before the answer tag was learned):")
for lab,ok in(("1",lambda s:s==1),("2+",lambda s:s>=2)):
    L=[r for r in R if r["step"]<5 and ok(r["searches"])]; print("  searches",lab,"n",len(L),"reward",f(L,"reward"),"f1",f(L,"f1"),"tagged",f(L,"tagged"),"f1 when tagged",f([r for r in L if r["tagged"]],"f1"),"n",sum(r["tagged"] for r in L))
for s in range(10): L=[r for r in R if r["step"]==s]; print("  step",s,"share with 2+",round(sum(r["searches"]>=2 for r in L)/144,3),"tagged",f(L,"tagged"),"reward 1:",f([r for r in L if r["searches"]==1],"reward"),"2+:",f([r for r in L if r["searches"]>=2],"reward"))
