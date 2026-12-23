// ---- Lesson 12 (Reading tab): the figures. Data: window.L12D (22_js_l12_data.js, written by src/lesson12/make_l12_data.py). ----
(function(){
const D=window.L12D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?2:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.arr?' marker-end="url(#'+o.arr+')"':'')+'/>'};
const PL=(pts,c,o)=>{o=o||{};return '<polyline fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+' points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'"/>'};
const DEF='<defs><marker id="ouA" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="var(--mute)"/></marker><marker id="ouO" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="var(--c2)"/></marker></defs>';
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),DEF+b,esc(l)).replace('<svg ','<svg class="ou-figsvg" ')};
const mn=s=>String(s).replace('-','\u2212'),f2=v=>mn(v.toFixed(2));
const AC='var(--c2)',GR='var(--mute)';
const tk=s=>'"'+s.replace(/ /g,'\u2423')+'"';

// 1. the logit lens: rank by block, log scale
function lens(){const f=el('ou-lensfig');if(!f)return;const w=W(f),h=250,x0=52,y0=14,pw=w-x0-12,ph=h-y0-44;const X=b=>x0+b/24*pw,Y=r=>y0+Math.log10(r)/Math.log10(2e5)*ph;let b='';
  [1,10,100,1000,1e4,1e5].forEach(v=>{b+=L(x0,Y(v),w-8,Y(v),'var(--line)',{d:v===1?null:'2 3'})+T(x0-6,Y(v)+4,v>=1000?(v/1000)+'K':String(v),{fs:11,a:'end',fill:GR})});
  for(let k=0;k<=24;k+=4)b+=T(X(k),h-26,String(k),{fs:11,a:'middle',fill:GR});b+=T(x0+pw/2,h-8,'after block',{fs:11,a:'middle',fill:GR});
  b+=PL(D.lens_med.map((r,k)=>[X(k),Y(Math.max(1,r))]),GR,{sw:2,d:'5 4'})+PL(D.eiffel.lens.map((r,k)=>[X(k),Y(r)]),AC,{sw:2.5});
  D.eiffel.lens.forEach((r,k)=>{b+='<circle cx="'+r1(X(k))+'" cy="'+r1(Y(r))+'" r="2.6" fill="'+AC+'"/>'});
  b+=T(X(21)-4,Y(88)-8,'88',{fs:11,a:'end',fill:AC,w:600})+T(X(22)-6,Y(1)+14,'first from block 22',{fs:11,a:'end',fill:AC,w:600});
  b+=T(x0+4,y0+ph-6,'rank (1: the guess)',{fs:10.5,fill:GR});put(f,w,h,b,'Rank of Paris by block, Eiffel sentence and median over facts.')}

// 2. the toy's patching grid (HTML table)
function toy(){const f=el('ou-toyfig');if(!f)return;const g=D.toy,toks=['dog','bone \u2192 dog','the'];
  let s='<table class="ou-grid"><thead><tr><th></th>'+toks.map(t=>'<th>'+esc(t)+'</th>').join('')+'</tr></thead><tbody>';
  [['row','its row (before the block)'],['attn','after attention']].forEach(([k,l])=>{s+='<tr><th>'+l+'</th>'+[0,1,2].map(t=>{const v=g[k+'_'+t].share;return '<td class="'+(v>0.5?'on':'')+'">'+v.toFixed(0)+'</td>'}).join('')+'</tr>'});
  f.innerHTML=s+'</tbody></table>'}

// 3. the Eiffel map, five modes
const MODES={p:{m:()=>D.eiffel.map,mx:.8,cap:'Each cell: the probability of " Paris" after copying the clean Eiffel run\u2019s vector there into the Colosseum run (clean 0.54, corrupted 0.00003). Darker: more comes back.'},
  ld:{m:()=>D.eiffel.ld,mx:1,cap:'Each cell: the restored share of the logit difference " Paris" minus " Rome" (1: all of it). Compare the next button.'},
  ctl:{m:()=>D.eiffel.ctl_ld,mx:1,cap:'Control: the Burj Khalifa run\u2019s vectors copied into the Colosseum run. The logit difference still recovers a share at the name\u2019s tokens, with no Paris at all: Rome was merely removed.'},
  ctlp:{m:()=>D.eiffel.ctl_pa,mx:.8,cap:'Control, measured by the probability of " Paris": nothing comes back anywhere. The map of the first button is about this fact.'},
  gn:{m:()=>D.eiffel.gn,mx:1,cap:'Noise instead of another name: random numbers added to the name\u2019s rows (10 draws); each cell the restored share of the probability of " Paris". Same outline, but the name fades sooner.'}};
let mode='p';
function map(){const f=el('ou-mapfig');if(!f)return;const M=MODES[mode],A=M.m(),toks=D.eiffel.toks,nt=toks.length,w=W(f),nw=w<480,x0=nw?30:34,y0=nw?62:58,cw=(w-x0-4)/nt,rh=nw?9:10,h=y0+25*rh+30;let b='';
  toks.forEach((t,j)=>{const x=x0+j*cw+cw/2;b+=T(x,y0-6,t.trim()||t,{fs:nw?10:11.5,a:'start',rot:-50,fill:D.eiffel.subj.includes(j)?AC:'var(--ink)',w:D.eiffel.subj.includes(j)?700:400})});
  for(let k=0;k<=24;k++){A[k].forEach((v,j)=>{const a=Math.max(0,Math.min(1,v/M.mx));b+=R(x0+j*cw+.5,y0+k*rh+.5,cw-1,rh-1,'var(--acc)',{op:(0.04+0.96*a).toFixed(3),rx:1})});if(k%4===0)b+=T(x0-5,y0+k*rh+rh-1,String(k),{fs:10,a:'end',fill:GR})}
  b+=T(12,y0+12.5*rh,'after block',{fs:10.5,a:'middle',fill:GR,rot:-90});b+=T(x0,h-10,'pale: 0   dark: '+M.mx+' or more',{fs:10.5,fill:GR});
  put(f,w,h,b,'Patching map for the Eiffel sentence.');const c=el('ou-mapcap');if(c)c.textContent='Rows: the stream after each block (0: the token\u2019s row). Columns: the 11 tokens, the name in orange. '+M.cap}
const mm=el('ou-mapmode');if(mm)RD.seg(mm,m=>{mode=m;map()});

// 4. heads chosen against random heads
function heads(){const f=el('ou-headfig');if(!f)return;const w=W(f),h=200,x0=36,y0=14,ph=h-y0-40,gw=(w-x0-8)/3,Y=v=>y0+ph-Math.min(1.1,v)/1.1*ph;let b='';
  [0,.5,1].forEach(v=>b+=L(x0,Y(v),w-6,Y(v),'var(--line)',{d:v?'2 3':null})+T(x0-5,Y(v)+4,String(v),{fs:11,a:'end',fill:GR}));
  [3,6,12].forEach((k,i)=>{const gx=x0+i*gw+gw/2,bw=Math.min(40,gw/3.2),a=D.heads.top[i],r=D.heads.rand[i];
    b+=R(gx-bw-3,Y(a),bw,Y(0)-Y(a),AC)+T(gx-bw/2-3,Y(a)-4,a.toFixed(2),{fs:11,a:'middle',w:600})+R(gx+3,Y(r),bw,Math.max(1.5,Y(0)-Y(r)),GR)+T(gx+bw/2+3,Y(r)-4,r.toFixed(3),{fs:11,a:'middle',fill:GR})+T(gx,h-20,k+' heads',{fs:11.5,a:'middle'})});
  b+=R(x0,h-12,10,10,AC)+T(x0+14,h-3,'chosen on other facts',{fs:11})+R(x0+w*0.48,h-12,10,10,GR)+T(x0+w*0.48+14,h-3,'random',{fs:11});put(f,w,h,b,'Chosen heads against random heads.')}

// 5. the map by role over facts
const RC={'first subject':'var(--c4)','middle subject':'var(--c3)','last subject':AC,'after subject':GR,'last':'var(--c1)'},RN={'first subject':'name: first piece','middle subject':'name: middle pieces','last subject':'name: last piece','after subject':'words after the name','last':'last token'};
function roles(){const f=el('ou-rolefig');if(!f)return;const w=W(f),h=270,x0=34,y0=12,pw=w-x0-10,ph=h-y0-88,X=b=>x0+b/24*pw,Y=v=>y0+ph-Math.max(-0.05,Math.min(1.05,v))/1.05*ph,A=D.role.str_p;let b='';
  [0,.5,1].forEach(v=>b+=L(x0,Y(v),w-6,Y(v),'var(--line)',{d:v?'2 3':null})+T(x0-5,Y(v)+4,String(v),{fs:11,a:'end',fill:GR}));
  for(let k=0;k<=24;k+=4)b+=T(X(k),y0+ph+15,String(k),{fs:11,a:'middle',fill:GR});b+=T(x0+pw/2,y0+ph+30,'after block',{fs:11,a:'middle',fill:GR});
  Object.keys(RC).forEach((k,i)=>{b+=PL(A[k].map((v,j)=>[X(j),Y(v)]),RC[k],{sw:k==='after subject'?1.5:2.5,d:k==='after subject'?'4 3':null});
    const lx=x0+(i%2)*(pw/2),ly=y0+ph+46+Math.floor(i/2)*15;b+=R(lx,ly-9,12,4,RC[k])+T(lx+16,ly,RN[k],{fs:11})});
  put(f,w,h,b,'Restored share by token role over facts.')}

// 6. wren: copying gain through training
function wren(){const f=el('ou-wrenfig');if(!f)return;const card=el('ou-wrencard');if(!D.wren||!D.wren.length){if(card)card.hidden=true;return}
  const w=W(f),h=220,x0=40,y0=12,pw=w-x0-10,ph=h-y0-46,smax=D.wren[0].rows[D.wren[0].rows.length-1][0],gmax=1.3,X=s=>x0+s/smax*pw,Y=v=>y0+ph-Math.max(-0.1,v)/gmax*ph;let b='';
  [0,.5,1].forEach(v=>b+=L(x0,Y(v),w-6,Y(v),'var(--line)',{d:v?'2 3':null})+T(x0-5,Y(v)+4,String(v),{fs:11,a:'end',fill:GR}));
  [0,1000,2000,3000].forEach(s=>b+=T(X(s),y0+ph+15,s?(s/1000)+'K':'0',{fs:11,a:'middle',fill:GR}));b+=T(x0+pw/2,y0+ph+30,'training step',{fs:11,a:'middle',fill:GR});
  const cs=[AC,'var(--c1)','var(--c4)'];D.wren.forEach((r,i)=>{b+=PL(r.rows.map(q=>[X(q[0]),Y(q[1]-q[2])]),cs[i%3],{sw:2,op:.9})});
  b+=T(x0+4,y0+10,'copying gain, nats (first copy minus second)',{fs:10.5,fill:GR});put(f,w,h,b,'Wren copying gain through training, three seeds.')}

// 7. superposition arrows
let spm='0.9';const SPC={'0.0':'Always present: two features get long arrows, the other three are short (barely kept).','0.7':'Absent 7 times in 10: four features kept, one arrow shrinks to almost nothing.','0.9':'Absent 9 times in 10: all five kept, 72\u00b0 apart, a pentagon.'};
function arrows(f,sets,label){const w=Math.min(W(f),420),h=w,c=w/2,s=w*0.36;let b='<circle cx="'+c+'" cy="'+c+'" r="'+r1(s)+'" fill="none" stroke="var(--line)" stroke-dasharray="3 4"/>'+L(c-s*1.15,c,c+s*1.15,c,'var(--line)')+L(c,c-s*1.15,c,c+s*1.15,'var(--line)');
  sets.forEach(([Wm,col,mk,lab])=>{for(let j=0;j<5;j++){const x=Wm[0][j],y=Wm[1][j],ex=c+x*s,ey=c-y*s;b+=L(c,c,ex,ey,col,{sw:mk==='ouO'?2.5:3,arr:mk,d:mk==='ouO'?'5 3':null});if(lab)b+=T(c+x*s*1.13,c-y*s*1.13+4,String(j+1),{fs:12,a:'middle',w:700,fill:col})}});
  put(f,w,h,b,label)}
function sp(){const f=el('ou-spfig');if(!f)return;arrows(f,[[D.sp[spm][0].W,'var(--c1)','ouA',1]],'Toy feature arrows.');const c=el('ou-spcap');if(c)c.textContent='Each arrow is one feature\u2019s column of W, in the plane of the toy\u2019s 2 numbers (seed 0; the dashed circle is length 1). '+SPC[spm]}
const sm=el('ou-spmode');if(sm)RD.seg(sm,m=>{spm=m;sp()});
let saem='trained';
function sae(){const f=el('ou-saefig');if(!f)return;const r=D.sae[saem][0],Wd=[[0,0,0,0,0],[0,0,0,0,0]];r.Wd.forEach((v,k)=>{Wd[0][k]=v[0];Wd[1][k]=v[1]});
  arrows(f,[[r.W,GR,'ouA',1],[Wd,AC,'ouO',0]],'Toy features and autoencoder directions.');const c=el('ou-saecap');
  if(c)c.textContent=(saem==='trained'?'Trained toy. ':'Untrained toy: W drawn at random, never trained. ')+'Grey: the toy\u2019s five features (columns of W). Orange, dashed: the five directions the autoencoder learned (run 1 of 5), at length 1. Best cosines: '+r.m.map(v=>v.toFixed(2)).join(', ')+'.'}
const sa=el('ou-saemode');if(sa)RD.seg(sa,m=>{saem=m;sae()});

// 8. the Dallas graph (redrawn, simplified)
function graph(){const f=el('ou-graphfig');if(!f)return;const w=Math.min(W(f),560),h=230,bw=Math.min(132,w*0.27),bh=34;let b='';
  const N={d:[w*0.17,h-40,'Dallas'],c:[w*0.5,h-40,'capital'],t:[w*0.3,h/2,'Texas'],a:[w*0.72,46,'say "Austin"']};
  const box=(k,col)=>{const[x,y,s]=N[k];return R(x-bw/2,y-bh/2,bw,bh,'var(--card)',{st:col,sw:1.8,rx:8})+T(x,y+4,s,{fs:13,a:'middle',w:600})};
  const ar=(a,c2)=>{const[x1,y1]=N[a],[x2,y2]=N[c2],dx=x2-x1,dy=y2-y1,l=Math.hypot(dx,dy),k1=(bh/2+2)/Math.abs(dy||1e-9),k=Math.min(k1,(bw/2+2)/Math.abs(dx||1e-9));return L(x1+dx*k,y1+dy*k,x2-dx*k,y2-dy*k,GR,{sw:2,arr:'ouA'})};
  b+=ar('d','t')+ar('t','a')+ar('c','a')+box('d','var(--c4)')+box('c','var(--c4)')+box('t',AC)+box('a','var(--c1)');
  b+=T(w*0.02,h-8,'in the prompt',{fs:10.5,fill:GR})+T(N.t[0]+bw/2+6,N.t[1]+4,'never written',{fs:10.5,fill:AC});put(f,w,h,b,'Dallas to Texas to Austin, redrawn.')}

function all(){lens();toy();map();heads();roles();wren();sp();sae();graph()}
RD.onRender(all);RD.onRender(wren,"t-adv");RD.onResize(all);all();
})();
