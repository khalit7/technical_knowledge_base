"""500 new final questions, sharing no question, gold pair or gold paragraph with train, dev or the old 200."""
import json,re,random,collections,pyarrow.parquet as pq
nq=lambda s:" ".join(re.sub(r"[^\w\s]"," ",s.lower()).split()); g=lambda r:frozenset(r["supporting_facts"]["title"])
old=[r for n in("train","dev","test") for r in json.load(open(f"data/{n}.json"))]; Q={nq(r["question"]) for r in old}; P={frozenset(r["gold"]) for r in old}; T={t for r in old for t in r["gold"]}; I={r["id"] for r in old}
V=pq.read_table("data/validation-00000-of-00001.parquet").to_pylist(); C={c["title"] for c in json.load(open("data/corpus.json"))}
ok=[r for r in V if r["id"] not in I and len(g(r))==2 and nq(r["question"]) not in Q and g(r) not in P and not g(r)&T and g(r)<=C]
random.Random(500).shuffle(ok); F=[];sq=set()
for r in ok:
    if nq(r["question"]) in sq: continue
    sq.add(nq(r["question"])); F.append(dict(id=r["id"],question=r["question"],answer=r["answer"],type=r["type"],level=r["level"],gold=sorted(g(r))))
    if len(F)==500: break
json.dump(F,open("data/final.json","w"))
F=json.load(open("data/final.json")); rep=dict(pool=len(V),eligible=len(ok),n=len(F),types=dict(collections.Counter(r["type"] for r in F)),yes_no=sum(r["answer"].lower() in("yes","no") for r in F),overlap_question=len({nq(r["question"]) for r in F}&Q),overlap_pair=len({frozenset(r["gold"]) for r in F}&P),overlap_paragraph=len({t for r in F for t in r["gold"]}&T),overlap_id=len({r["id"] for r in F}&I))
json.dump(rep,open("out/final_report.json","w"),indent=1); print(rep)
