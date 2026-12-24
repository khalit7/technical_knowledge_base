"""Step 0. Titles of SciFact's 5,183 abstracts looked up in Europe PMC (open access, CC BY): which of the library's papers can be used. Writes ccby.json. Network, about 10 minutes."""
import json,urllib.request,urllib.parse,time,os,re
R=os.path.expanduser('~/kb_data/rag')
D=[json.loads(l) for l in open(R+'/world/raw/scifact/release/data/corpus.jsonl')]
norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
idx={norm(d['title']):d['doc_id'] for d in D}
cl=lambda t:re.sub(r'\s+',' ',re.sub(r'["\\\[\]:(){}^~*?/]',' ',t)).strip().rstrip('.')
out={}
for i in range(0,len(D),12):
    q='('+' OR '.join('TITLE:"%s"'%cl(d['title']) for d in D[i:i+12])+') AND OPEN_ACCESS:Y AND LICENSE:"CC BY"'
    for t in range(6):
        try:
            u='https://www.ebi.ac.uk/europepmc/webservices/rest/search'
            r=urllib.request.Request(u+'?'+urllib.parse.urlencode({'query':q,'format':'json','pageSize':100}),headers={'User-Agent':'research-script'})
            j=json.load(urllib.request.urlopen(r,timeout=60)); break
        except Exception as e: print(i,e,flush=True); time.sleep(5*(t+1))
    else: raise SystemExit('fail')
    for x in j['resultList']['result']:
        k=idx.get(norm(x.get('title','')))
        if k and x.get('pmcid'): out[k]={a:x.get(a) for a in('pmcid','pmid','title','journalTitle','pubYear','doi')}
    if i%600==0: print(i,len(out),flush=True)
    time.sleep(.3)
json.dump(out,open(R+'/l10/ccby.json','w'),indent=0); print(len(out))
