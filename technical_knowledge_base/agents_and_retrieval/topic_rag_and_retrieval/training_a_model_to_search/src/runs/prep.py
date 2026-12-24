"""Questions and the closed corpus. Seeded; counts every overlap between train/dev and the 200 held-out questions."""
import json,random,re,string,collections,pathlib
import pyarrow.parquet as pq
IDS=pathlib.Path.home()/"tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_rag_and_retrieval/src/data/ids/hotpotqa_200_qids.txt"
test_ids=IDS.read_text().split(); assert len(set(test_ids))==200
def load(f): return pq.read_table(f"data/{f}").to_pylist()
val=load("validation-00000-of-00001.parquet"); tr=load("train-00000-of-00002.parquet")+load("train-00001-of-00002.parquet")
nq=lambda s:" ".join(re.sub(r"[^\w\s]"," ",s.lower()).split())
gold=lambda r:frozenset(r["supporting_facts"]["title"])
V={r["id"]:r for r in val}; test=[V[i] for i in test_ids]
tq={nq(r["question"]) for r in test}; tp={gold(r) for r in test}; tg=set().union(*tp)
rep={"train_pool_levels":dict(collections.Counter(r["level"] for r in tr))}
def clean(rows,name):
    c=dict(rows=len(rows),same_question=0,same_gold_pair=0,shares_one_gold_paragraph=0); out=[]
    for r in rows:
        a=nq(r["question"]) in tq; b=gold(r) in tp; g=bool(gold(r)&tg)
        c["same_question"]+=a; c["same_gold_pair"]+=b; c["shares_one_gold_paragraph"]+=g
        if not(a or b or g): out.append(r)
    rep[name]=c; return out
hop=lambda r:len(gold(r))==2 and r["level"]!="easy"   # 'easy' train questions are mostly answerable from one paragraph
rng=random.Random(15)
dv=clean([r for r in val if r["id"] not in set(test_ids) and hop(r)],"dev_pool_against_test"); rng.shuffle(dv); dev=dv[:200]
dp={gold(r) for r in dev}; dq={nq(r["question"]) for r in dev}
tp_=clean([r for r in tr if hop(r)],"train_pool_against_test"); rng.shuffle(tp_)
train=[];seen=set()
for r in tp_:
    k=nq(r["question"])
    if k in seen or k in dq or gold(r) in dp: continue
    seen.add(k); train.append(r)
    if len(train)==4000: break
corpus={};clash=0
for r in test+dev+train+val:
    for t,s in zip(r["context"]["title"],r["context"]["sentences"]):
        x="".join(s).strip(); clash+= t in corpus and corpus[t]!=x; corpus.setdefault(t,x)
for n,rows in dict(train=train,dev=dev,test=test).items():
    for r in rows: assert gold(r)<=set(corpus)
    json.dump([dict(id=r["id"],question=r["question"],answer=r["answer"],type=r["type"],level=r["level"],gold=sorted(gold(r))) for r in rows],open(f"data/{n}.json","w"))
    rep[n]=dict(n=len(rows),types=dict(collections.Counter(r["type"] for r in rows)),yes_no=sum(r["answer"].lower() in("yes","no") for r in rows))
# final check on what was written
T={n:json.load(open(f"data/{n}.json")) for n in("train","dev","test")}
f=lambda n:({nq(r["question"]) for r in T[n]},{tuple(r["gold"]) for r in T[n]},{g for r in T[n] for g in r["gold"]})
for a,b in(("train","test"),("dev","test"),("train","dev")):
    A,B=f(a),f(b); rep[f"final_overlap_{a}_{b}"]=dict(question=len(A[0]&B[0]),gold_pair=len(A[1]&B[1]),gold_paragraph=len(A[2]&B[2]))
json.dump([dict(title=t,text=x) for t,x in corpus.items()],open("data/corpus.json","w"))
W=sorted(len(x.split()) for x in corpus.values())
rep["corpus"]=dict(paragraphs=len(corpus),title_text_clashes=clash,words_median=W[len(W)//2],words_p95=W[int(.95*len(W))],words_max=W[-1])
json.dump(rep,open("out/data_report.json","w"),indent=1); print(json.dumps(rep,indent=1))
