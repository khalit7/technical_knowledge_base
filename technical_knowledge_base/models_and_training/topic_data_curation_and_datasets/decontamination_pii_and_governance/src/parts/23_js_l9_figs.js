// ---- Lesson 9's figures (data: window.L9D, written by src/lesson/make_data.py) ----
(function(){
const D=window.L9D;if(!D||!window.RD)return;
const $=id=>document.getElementById(id),esc=RD.esc;
const KC={copy:'var(--bad)',variant:'var(--c5)',source:'var(--c1)',passage:'var(--c4)',phrase:'var(--mute)',code:'var(--c6)',unsure:'var(--dim)','answer copy':'var(--c2)'};
const KINDS=['copy','answer copy','variant','source','passage','phrase','code','unsure'];
const pend=(el,msg)=>{if(el)el.innerHTML='<p class="small mute">'+(msg||'Measurement still running; this figure fills in when it ends.')+'</p>'};

// 1. opening: the PIQA item and the page
function open_(){const el=$('l9-open');if(!el)return;const w=D.worked;if(!w){pend(el);return}
  const ex=w.excerpt,a=w.span[0],b=w.span[1];
  const page=esc(ex.slice(0,a))+'<mark class="l9-hit">'+esc(ex.slice(a,b)).replace(/\bdry area\b/,'<b>dry</b> area')+'</mark>'+esc(ex.slice(b));
  el.innerHTML='<div class="l9-item"><div class="k">PIQA item 110, as tested</div><p><b>Goal:</b> how to dry flowers</p>'+
    '<p class="l9-end bad">&#10007; Find a dark, <b>moist</b> area with good circulation, such as an attic or unused closet. With unflavored dental floss, &hellip;</p>'+
    '<p class="l9-end good">&#10003; Find a dark, <b>dry</b> area with good circulation, such as an attic or unused closet. With unflavored dental floss, &hellip;</p></div>'+
    '<div class="l9-pagebox"><div class="k">A page of sparrow\'s recipe ('+esc(w.url_host)+'), excerpt</div><p>'+page.replace(/\n/g,'<br>')+'</p></div>'}

// 2. kinds of the flagged pool pairs
function bars(el,rows,max,unit){// rows: [{label, parts:[{k,v}]}]
  const W=RD.width(el),L=Math.min(150,W*0.34),bw=W-L-50,h=26;let s='';
  rows.forEach((r,i)=>{let x=L;const y=8+i*h;s+=RD.t(L-6,y+14,esc(r.label),{a:'end',fs:12});
    r.parts.forEach(p=>{const ww=max?bw*p.v/max:0;if(ww>0){s+='<rect x="'+x+'" y="'+(y+3)+'" width="'+ww+'" height="'+(h-9)+'" fill="'+KC[p.k]+'" opacity="'+(p.k==='copy'?1:.75)+'"><title>'+p.k+': '+p.v+'</title></rect>'}x+=ww});
    const tot=r.parts.reduce((a,p)=>a+p.v,0);s+=RD.t(x+5,y+14,String(tot)+(unit||''),{fs:12})});
  el.innerHTML=RD.svg(W,rows.length*h+14,s,'bar chart')}
function kinds(){const el=$('l9-kinds');if(!el)return;if(!D.kinds_pool){pend(el);return}
  const rows=KINDS.map(k=>({label:k,parts:[{k:k,v:D.kinds_pool[k]||0}]}));bars(el,rows,Math.max(...rows.map(r=>r.parts[0].v),1),' pairs')}
function fp(){const el=$('l9-fpfig');if(!el)return;if(!D.pairs){pend(el);return}
  const pool=D.pairs.filter(p=>p.kind==='wet');
  const rows=[['13-gram','GPT-3: 13-gram'],['tulu','Tulu 3: coverage'],['longest','longest match']].map(([r,l])=>({label:l,parts:KINDS.map(k=>({k:k,v:pool.filter(p=>p.rules.includes(r)&&p.label===k).length}))}));
  const max=Math.max(...rows.map(r=>r.parts.reduce((a,p)=>a+p.v,0)),1);bars(el,rows,max,'');
  el.insertAdjacentHTML('beforeend','<p class="l9-legend">'+KINDS.map(k=>'<span><i style="background:'+KC[k]+'"></i>'+k+'</span>').join('')+'</p>')}

// 3. the scan, step by step
let ng=null;
function chips(words,on,cls){return '<div class="l9-wd">'+words.map((w,i)=>'<span'+(on&&on[i]?' class="'+cls+'"':'')+'>'+esc(w)+'</span>').join(' ')+'</div>'}
function ngDraw(i){const el=$('l9-ng'),w=D.worked;if(!el||!w)return;
  const it=w.item,pg=w.page,itc=i>=3?w.item_cov:null,pgc=i>=2?w.page_hit:null;
  let head=['Normalised: '+it.length+' words of the item, the page cut around the match',
    'Item 8-grams in the index: '+w.n_item_grams+' (one window shown)',
    'Page streamed: '+w.n_shared+' of the item\'s 8-grams found',
    'Item words covered: '+Math.round(w.cov*100)+'%; longest match '+w.longest+' words',
    'Verdicts: GPT-3 flags, Tulu 3 flags, longest match flags'][i];
  let itemHtml=chips(it,itc,'on');
  if(i===1){itemHtml=chips(it,it.map((_,j)=>j<8),'win')}
  let s='<div class="an-cap"><div class="t">'+esc(head)+'</div></div><div class="k">Test item</div>'+itemHtml+'<div class="k">Page</div>'+chips(pg,pgc,'on');
  if(i===4)s+='<table class="l9-t l9-tbl-mini"><tr><th>Rule</th><th>Measure</th><th>Flag?</th></tr><tr><td>GPT-3, any 13-gram</td><td class="n">'+w.n13+' shared 13-grams</td><td class="no">yes</td></tr><tr><td>Tulu 3, coverage over 50%</td><td class="n">'+Math.round(w.cov*100)+'%</td><td class="no">yes</td></tr><tr><td>longest match, half the item</td><td class="n">'+w.longest+' of '+it.length+'</td><td class="no">yes</td></tr></table>';
  el.innerHTML=s}
function ngInit(){if(!$('l9-ng')||!D.worked)return;ng=RD.anim({card:'l9-ng-card',ctl:'l9-ng-ctl',n:5,draw:ngDraw,list:'l9-ng-steps',label:'Scan step',ms:4200})}

// 4. one ARC item copied three ways
function para(){const el=$('l9-parafig');if(!el)return;const P=D.para_example;if(!P){pend(el);return}
  let s='';P.rows.forEach(r=>{s+='<div class="k">'+esc(r.label)+' (longest shared run: '+r.longest+' words)</div>'+chips(r.words,r.hit,'on')});el.innerHTML=s}

// 5. controlled contamination: gain against copies
function inj(){const el=$('l9-injfig');if(!el)return;const G=D.inj;if(!G){pend(el,'The eight sparrow runs are still in the queue; this chart fills in when they end.');return}
  const W=RD.width(el),H=260,l=46,r=86,t=14,b=36,levels=[0,1,4,16],xs=k=>l+(W-l-r)*levels.indexOf(k)/3;
  const all=[];['V','P','T'].forEach(g=>levels.forEach(k=>(G.gain[g][k]||[]).forEach(v=>all.push(v))));
  const band=3*G.spread;const lo=Math.min(-band,...all)-0.02,hi=Math.max(band,...all)+0.02,ys=v=>t+(H-t-b)*(hi-v)/(hi-lo);
  let s='<rect x="'+l+'" y="'+ys(band)+'" width="'+(W-l-r)+'" height="'+(ys(-band)-ys(band))+'" fill="var(--soft)"/>';
  s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+ys(0)+'" y2="'+ys(0)+'" stroke="var(--line)"/>';
  const step=hi-lo>0.3?0.1:0.05;for(let v=Math.ceil(lo/step)*step;v<=hi;v+=step)s+=RD.t(l-6,ys(v)+4,(v>0?'+':'')+v.toFixed(2),{a:'end',fs:11,fill:'var(--mute)'});
  levels.forEach(k=>s+=RD.t(xs(k),H-b+18,String(k),{a:'middle',fs:12}));s+=RD.t((l+W-r)/2,H-4,'copies of each item',{a:'middle',fs:12,fill:'var(--mute)'});
  const C={V:'var(--bad)',P:'var(--c5)',T:'var(--c1)'},N={V:'verbatim',P:'paraphrased',T:'translated'};
  ['V','P','T'].forEach(g=>{const m=levels.map(k=>{const a=G.gain[g][k]||[];return a.length?a.reduce((x,y)=>x+y,0)/a.length:null});
    s+='<polyline fill="none" stroke="'+C[g]+'" stroke-width="2" points="'+levels.map((k,i)=>m[i]==null?'':xs(k)+','+ys(m[i])).join(' ')+'"/>';
    levels.forEach(k=>(G.gain[g][k]||[]).forEach(v=>s+='<circle cx="'+xs(k)+'" cy="'+ys(v)+'" r="3.5" fill="'+C[g]+'"><title>'+N[g]+', '+k+' copies: '+v.toFixed(3)+'</title></circle>'));
    const lm=m[3];if(lm!=null)s+=RD.t(W-r+6,ys(lm)+4,N[g],{fs:12,fill:C[g],w:600})});
  el.innerHTML=RD.svg(W,H,s,'gain of each copied quarter against copies')}

function all(){open_();kinds();fp();para();inj();if(ng)ng.redraw()}
ngInit();all();RD.onRender(all);RD.onResize(all);
})();
