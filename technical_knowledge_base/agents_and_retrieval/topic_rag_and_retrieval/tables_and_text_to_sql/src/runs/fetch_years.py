"""Year, journal of every abstract that SciFact's 300 test claims cite, by exact title, from Europe PMC."""
import json,urllib.request,urllib.parse,time,os,re,html
D=os.path.expanduser('~/kb_data/rag/world/raw/scifact/release/data/')
rows=[json.loads(l) for l in open(D+'claims_dev.jsonl')]
ids=sorted({int(i) for r in rows for i in list(r['cited_doc_ids'])+list(r['evidence'])})
C={d['doc_id']:d for d in map(json.loads,open(D+'corpus.jsonl'))}
norm=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'<[^>]+>','',html.unescape(s)).lower())
def ask(q):
    for t in range(6):
        try: return json.load(urllib.request.urlopen('https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=25&query='+urllib.parse.quote(q),timeout=40))['resultList']['result']
        except Exception as e: time.sleep(3+5*t); err=e
    raise SystemExit(err)
out={};bad=[]
for i in ids:
    t=C[i]['title']; w=re.sub(r'[^A-Za-z0-9]+',' ',t).strip()
    r=[x for x in ask('TITLE:"%s"'%re.sub(r'["\\]',' ',t))+[] if norm(x.get('title',''))==norm(t)]
    if not r: r=[x for x in ask('TITLE:(%s)'%' AND '.join(a for a in w.split() if len(a)>3 and a.lower() not in('with','from','that'))) if norm(x.get('title',''))==norm(t)]
    med=[x for x in r if x.get('source')=='MED'] or r
    if not med: bad.append(i); print('MISSING',i,t,flush=True); continue
    ys=sorted({x['pubYear'] for x in med}); x=med[0]
    out[i]={'title':t,'year':int(x['pubYear']),'years_found':ys,'journal':x.get('journalTitle') or x.get('bookOrReportDetails',{}).get('publisher'),'pmid':x.get('pmid'),'type':x.get('pubType')}
    time.sleep(.12)
json.dump({'source':'Europe PMC REST search, exact title','read':'2026-12-24','papers':out,'missing':bad},open('raw/years.json','w'),indent=0)
print(len(ids),len(out),len(bad),[ (i,v['years_found']) for i,v in out.items() if len(v['years_found'])>1])
