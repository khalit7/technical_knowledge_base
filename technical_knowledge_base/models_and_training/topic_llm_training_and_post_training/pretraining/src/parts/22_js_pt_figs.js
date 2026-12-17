// ---- Reading tab figures of lesson 7 (prefix pt). Data: window.PTD (22_js_pt_0data.js, written by src/make_data.py from runs/).
(function(){
'use strict';
const D=window.PTD;if(!D||!window.RD)return;
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?3:o.rx)+'" fill="'+(o.fill||'none')+'"'+(o.fo!==undefined?' fill-opacity="'+o.fo+'"':'')+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
const SVG=(w,h,b,l)=>'<svg viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
const pc=(x,d)=>(100*x).toFixed(d===undefined?1:d)+'%';
const C1='var(--c1)',C2='var(--c2)',C3='var(--c3)',C4='var(--c4)',C5='var(--c5)',DIM='var(--mute)';

// horizontal bars: groups of rows; each row {l, v, c, t}; scale [lo, hi]
function hbars(el,groups,o){o=o||{};const W=RD.width(el),narrow=W<480,lab=o.lab||(narrow?118:170),tmax=Math.max(...groups.flatMap(g=>g.rows.map(r=>String(r.t).length))),vr=Math.max(narrow?48:62,Math.round(tmax*6.4)+10),bw=W-lab-vr-6,rh=o.rh||(narrow?20:22);
  const lo=o.lo||0,hi=o.hi,X=v=>lab+Math.max(0,Math.min(1,(v-lo)/(hi-lo)))*bw;let b='',y=4;
  for(const g of groups){if(g.h){b+=T(4,y+12,g.h,{fs:12,w:600,fill:'var(--mute)'});y+=18}
    for(const r of g.rows){b+=T(lab-6,y+rh/2+4,r.l,{fs:narrow?11:12,a:'end'});b+=R(lab,y+2,bw,rh-4,{fill:'var(--soft)',rx:2});
      b+=R(lab,y+2,X(r.v)-lab,rh-4,{fill:r.c||C1,fo:.85,rx:2});b+=T(X(r.v)+4,y+rh/2+4,r.t,{fs:11.5});y+=rh}
    y+=6}
  if(o.axis)b+=T(lab,y+8,o.axis,{fs:11,fill:'var(--mute)'}),y+=14;
  el.innerHTML=SVG(W,y+2,b,o.label||'bar chart')}

function f0(){const el=$('pt-f0');if(!el)return;const a=D.anneal.branches;const W=RD.width(el),narrow=W<480,half=(W-16)/2,h=narrow?184:204;let b='';
  const panel=(x0,title,vals,lo,hi,fmt,better)=>{let s=T(x0+half/2,14,title,{fs:12,a:'middle',w:600});const bh=h-74,base=h-36,bwid=Math.min(70,half/3.2);
    vals.forEach((v,i)=>{const x=x0+half/2+(i?12:-12-bwid),hgt=Math.max(2,(v[1]-lo)/(hi-lo)*bh);s+=R(x,base-hgt,bwid,hgt,{fill:v[2],fo:.85});s+=T(x+bwid/2,base-hgt-5,fmt(v[1]),{fs:12,a:'middle',w:600});s+=T(x+bwid/2,base+14,v[0],{fs:11,a:'middle',fill:'var(--mute)'})});
    s+=T(x0+half/2,h-2,better,{fs:10.5,a:'middle',fill:'var(--mute)'});return s};
  const L=[a.decay.heldout_loss,a.both.heldout_loss],lo=Math.min(...L)-0.25;
  b+=panel(0,'held-out loss',[['plain',L[0],C1],['+ Words',L[1],C3]],lo,Math.max(...L)+0.02,v=>v.toFixed(3),'lower is better');
  b+=panel(half+16,'uses all three words',[['plain',a.decay.a3,C1],['+ Words',a.both.a3,C3]],0,Math.max(0.05,a.both.a3*1.15),v=>pc(v),'share of 800 stories');
  el.innerHTML=SVG(W,h,b,'Two robins: nearly equal held-out loss, very different Words-task scores')}

function f1a(){const el=$('pt-f1a');if(!el)return;const nw=RD.width(el)<480,S=nw?[['base filters',36,C4],['MinHash',20,C4],['FineWeb',15,C1],['FineWeb-Edu',1.3,C3]]:[['after base filtering',36,C4],['after MinHash per snapshot',20,C4],['after more rules: FineWeb',15,C1],['classifier score ≥ 3: FineWeb-Edu',1.3,C3]];
  hbars(el,[{rows:S.map(s=>({l:s[0],v:s[1],c:s[2],t:'about '+s[1]+'T'}))}],{hi:40,lab:nw?92:230,axis:'tokens left (trillions)',label:'FineWeb funnel'})}

function f1b(){const el=$('pt-f1b');if(!el)return;const q=D.quality.percentiles,ks=[['1st',q['1']],['10th',q['10']],['median',q['50']],['90th',q['90']],['99th',q['99']],['99.9th',q['99.9']]];
  hbars(el,[{rows:ks.map(k=>({l:k[0]==='median'?'median':k[0]+' percentile',v:k[1],c:k[0]==='99th'||k[0]==='99.9th'?C2:C1,t:k[1].toFixed(2)}))}],{lo:0,hi:Math.ceil(q['99.9']+0.5),axis:'robin-base loss on the story (nats per token)',label:'quality scores'})}

function f2(){const el=$('pt-f2');if(!el)return;const d=D.dup,m=D.mem.groups;const tot=d.once+d.twice+d.thrice;
  const g1={h:'distinct story texts, by number of copies',rows:[{l:'once',v:d.once/tot,c:C1,t:d.once.toLocaleString('en-GB')},{l:'twice',v:d.twice/tot,c:C2,t:d.twice.toLocaleString('en-GB')},{l:'three times',v:d.thrice/tot,c:C2,t:String(d.thrice)}]};
  const W=RD.width(el);const top=document.createElement('div'),bot=document.createElement('div');el.innerHTML='';el.appendChild(top);el.appendChild(bot);
  hbars(top,[g1],{hi:1,label:'copies'});
  const P=D.perstory;const rows=[['never read (val)',P.val_clean.loss,DIM],['read once (val)',P.val_in_train.loss,C1],['read once (train)',P.once.loss,C1],['read twice (train)',P.twice.loss,C2]];
  const lo=Math.min(...rows.map(r=>r[1]))-0.3;
  hbars(bot,[{h:'robin-base loss on whole stories',rows:rows.map(r=>({l:r[0],v:r[1],c:r[2],t:r[1].toFixed(3)}))}],{lo:lo,hi:Math.max(...rows.map(r=>r[1]))+0.05,lab:RD.width(el)<480?118:150,axis:'nats per token (axis starts at '+lo.toFixed(2)+')',label:'loss by reading'})}

function lrAt(k,br,cfg){const pk=cfg.peak_lr,W=cfg.warmup,T0=cfg.trunk_steps,B=cfg.branch_steps;if(k<=T0)return k<W?pk*k/W:pk;const j=k-T0;return br==='stable'||br==='data'?pk:pk*(1-j/B)}
function f4a(){const el=$('pt-f4a');if(!el)return;const c=D.anneal.config,tps=c.batch*256,T0=c.trunk_steps,B=c.branch_steps;const pts=(br,a,z)=>{const o=[];for(let k=a;k<=z;k+=Math.max(1,Math.round((z-a)/80)))o.push([k*tps/1e6,lrAt(k,br,c)*1e3]);o.push([z*tps/1e6,lrAt(z,br,c)*1e3]);return o};
  const runs=[{name:'trunk',points:pts('stable',0,T0),color:'var(--ink)'},{name:'stable',points:pts('stable',T0,T0+B),color:C1},{name:'data',points:pts('data',T0,T0+B).map(p=>[p[0],p[1]*0.985]),color:C3,dash:'5 4'},{name:'decay',points:pts('decay',T0,T0+B),color:C2},{name:'both',points:pts('both',T0,T0+B).map(p=>[p[0],p[1]*1.015]),color:C5,dash:'5 4'}];
  LTWD.draw(el,'lossCurves',{runs:runs,xLabel:'tokens (millions)',yLabel:'learning rate × 1000',yRange:[0,c.peak_lr*1e3*1.15],vlines:[{x:T0*tps/1e6,label:'branches'}]})}

function f4b(){const el=$('pt-f4b');if(!el)return;const a=D.anneal.branches;const r1=x=>Math.round(1000*x)/10,d=(p,q)=>Math.round(10*(r1(a[p].a3)-r1(a[q].a3)))/10;
  const rows=[{l:'data, with η held',v:d('data','stable'),c:C1},{l:'data, with η to zero',v:d('both','decay'),c:C1},{l:'decay, plain data',v:d('decay','stable'),c:C2},{l:'decay, with the data',v:d('both','data'),c:C2}].map(r=>({l:r.l,v:r.v,c:r.c,t:(r.v>=0?'+':'−')+Math.abs(r.v).toFixed(1)}));
  hbars(el,[{h:'what each lever adds to the Words score',rows:rows}],{lo:0,hi:Math.ceil(Math.max(...rows.map(r=>r.v))/10)*10+5,lab:RD.width(el)<480?128:160,axis:'percentage points (all three words)',label:'lever gains'})}

function f5a(){const el=$('pt-f5a');if(!el)return;const L=D.longctx;const ser=(k,col,dash,name)=>{const p=L[k].per_position,o=[];for(let i=0;i<p.length;i+=8){let s=0,n=0;for(let j=i;j<Math.min(p.length,i+8);j++){s+=p[j];n++}o.push([i+4.5,s/n])}return {name:name,points:o,color:col,dash:dash}};
  LTWD.draw(el,'lossCurves',{runs:[ser('short',C2,'','trained at 128'),ser('pi',C4,'5 4','positions ÷ 4'),ser('ext-10k',C1,'','+ stage, base 10k'),ser('ext-100k',C3,'','+ stage, base 100k'),ser('ref-512','var(--ink)','2 3','trained at 512')],xLabel:'position in the window',yLabel:'loss (nats per token)',xRange:[0,512],vlines:[{x:128,label:'trained length'}]})}

function f5b(){const el=$('pt-f5b');if(!el)return;const L=D.longctx;const ks=[['short','trained at 128',C2],['pi','positions ÷ 4',C4],['ext-10k','+ stage, base 10k',C1],['ext-100k','+ stage, base 100k',C3],['ref-512','trained at 512','var(--ink)']];
  const hi=Math.max(...ks.map(k=>Math.max(L[k[0]].copy.second_copy,L[k[0]].copy.first_copy)))*1.05;
  hbars(el,[{rows:ks.map(k=>({l:k[1],v:L[k[0]].copy.second_copy,c:k[2],t:L[k[0]].copy.second_copy.toFixed(2)+' / '+L[k[0]].copy.first_copy.toFixed(2)}))}],{hi:hi,lab:RD.width(el)<480?118:150,axis:'second copy / first copy, nats per token',label:'copy test'})}

function f6(){const el=$('pt-f6');if(!el)return;const E=D.trunk;const top=document.createElement('div'),bot=document.createElement('div');el.innerHTML='';el.appendChild(top);el.appendChild(bot);
  const tk=E.map(e=>e.tokens/1e6);
  LTWD.draw(top,'lossCurves',{runs:[{name:'held-out loss',points:E.map((e,i)=>[tk[i],e.loss]),color:C1}],logX:true,xLabel:'tokens (millions)',yLabel:'held-out loss',height:200});
  LTWD.draw(bot,'lossCurves',{runs:[{name:'per token',points:E.map((e,i)=>[tk[i],100*e.acc_mean]),color:C3},{name:'summed',points:E.map((e,i)=>[tk[i],100*e.acc_sum]),color:C2},{name:'Words: all three',points:E.map((e,i)=>[tk[i],100*e.a3]),color:C4,dash:'4 3'}],logX:true,xLabel:'tokens (millions)',yLabel:'percent',yRange:[0,100],hlines:[{y:25,label:'chance'}],height:220})}

function f7(){const el=$('pt-f7');if(!el)return;const P0=D.perstory,h={val_also_in_train:P0.val_in_train.loss,val_clean:P0.val_clean.loss,all:P0.val_all.loss},cs=D.cloze_split.models['robin-base'].mean,a=D.anneal.branches;
  const lo=Math.min(h.val_also_in_train,h.val_clean)-0.3;const d1=document.createElement('div'),d2=document.createElement('div'),d3=document.createElement('div');el.innerHTML='';[d1,d2,d3].forEach(x=>el.appendChild(x));
  hbars(d1,[{h:'robin-base loss, story by story',rows:[{l:'stories also in train',v:h.val_also_in_train,c:C2,t:h.val_also_in_train.toFixed(3)},{l:'clean stories',v:h.val_clean,c:C1,t:h.val_clean.toFixed(3)},{l:'all validation stories',v:h.all,c:DIM,t:h.all.toFixed(3)}]}],{lo:lo,hi:Math.max(h.val_clean,h.val_also_in_train)+0.05,axis:'nats per token (axis starts at '+lo.toFixed(2)+')'});
  hbars(d2,[{h:'story-ending test, robin-base',rows:[{l:'items also in train',v:cs.in_train,c:C2,t:pc(cs.in_train)},{l:'clean items',v:cs.clean,c:C1,t:pc(cs.clean)}]}],{hi:1});
  const P=D.contam_probe;const d4=document.createElement('div');el.appendChild(d4);
  hbars(d3,[{h:'Words task, all three words',rows:[{l:'contam, planted',v:a.contam.a3,c:C2,t:pc(a.contam.a3)},{l:'contam, probe',v:a.contam.a3_probe,c:C2,t:pc(a.contam.a3_probe)},{l:'both, held-out',v:a.both.a3,c:C3,t:pc(a.both.a3)},{l:'both, probe',v:a.both.a3_probe,c:C3,t:pc(a.both.a3_probe)}]}],{hi:Math.max(0.1,a.contam.a3*1.25,a.both.a3*1.25,a.contam.a3_probe*1.25)});
  const ls=[P.contam.heldout.story_loss,P.contam.probe.story_loss,P.both.heldout.story_loss,P.both.probe.story_loss],lo2=Math.max(0,Math.min(...ls)-0.3);
  hbars(d4,[{h:'loss on the prompts\' reference stories',rows:[{l:'contam, planted',v:ls[0],c:C2,t:ls[0].toFixed(3)},{l:'contam, probe',v:ls[1],c:C2,t:ls[1].toFixed(3)},{l:'both, held-out',v:ls[2],c:C3,t:ls[2].toFixed(3)},{l:'both, probe',v:ls[3],c:C3,t:ls[3].toFixed(3)}]}],{lo:lo2,hi:Math.max(...ls)+0.05,axis:'nats per token (axis starts at '+lo2.toFixed(2)+')'})}

function pipe(){const el=$('pt-pipe');if(el&&window.LTWD)LTWD.draw(el,'pipeline',{hl:'pretrain'})}
function all(){[f0,f1a,f1b,f2,f4a,f4b,f5a,f5b,f6,f7,pipe].forEach(f=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e);else throw e}})}
RD.onRender(all);RD.onResize(all);
if(document.readyState!=='loading')all();else addEventListener('DOMContentLoaded',all);
})();
