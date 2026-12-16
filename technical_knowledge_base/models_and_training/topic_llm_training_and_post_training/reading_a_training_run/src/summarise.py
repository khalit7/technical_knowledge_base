"""summarise.py <out/group.json>: prints, for every run of a group, the numbers the page quotes from it: the training
loss and gradient norm at chosen steps, the share of clipped steps (norm above 1.0), the spikes (a step whose loss is
at least 0.25 above the mean of the 20 steps before it, after step 100), the held-out evaluations and the final
held-out loss on the whole validation split. Needs numpy (the world venv)."""
import json,sys,numpy as np
d=json.load(open(sys.argv[1]))
for r in d['runs']:
    l=np.array([x if x is not None else np.nan for x in r['loss']],float); g=np.array([x if x is not None else np.nan for x in r['gn']],float)
    n=len(l); st=r.get('start',0)
    print(r['name'], 'wall',r['wall_s'],'done',r['steps_done'],'heldout',r.get('heldout_full'))
    marks=[s for s in (1,10,30,50,100,200,300,500,800,1000,1500,2000,3000,4000) if st<s<=st+n]
    print('  loss@', [ (s,round(l[s-1-st],3)) for s in marks])
    print('  gn@', [ (s,round(g[s-1-st],3)) for s in marks], 'clipped frac',np.round(np.nanmean(g>1),3))
    sp=[(i+1+st,round(l[i],2),round(l[i-20:i].mean(),2)) for i in range(100,n) if l[i]>l[i-20:i].mean()+0.25]
    print('  spikes',sp[:10], len(sp))
    print('  evals',r['evals'][::max(1,len(r['evals'])//8)])
