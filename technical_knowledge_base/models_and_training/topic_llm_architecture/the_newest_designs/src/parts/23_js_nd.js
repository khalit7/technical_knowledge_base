// ---- Lesson 13 (Reading tab): the figures. Data: window.NDD (22_js_nd_data.js, written by src/lesson13/make_l13_data.py). ----
(function(){
const D=window.NDD;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.arr?' marker-end="url(#ndar)"':'')+'/>'};
const P=(pts,c,o)=>{o=o||{};return '<polyline fill="none" points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'" stroke="'+c+'" stroke-width="'+(o.sw||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'"':'')+'/>'};
const DEF='<defs><marker id="ndar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="var(--mute)"/></marker></defs>';
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),DEF+b,esc(l)).replace('<svg ','<svg class="nd-figsvg" ')};
const mn=s=>String(s).replace(/-/g,'\u2212'),f3=v=>mn((+v).toFixed(3)),vec=a=>'('+a.map(v=>mn(+(+v).toFixed(3))).join(', ')+')';
const GR='var(--mute)',AC='var(--acc)',GD='var(--good)',BD='var(--c2)',WORDS=['dog','bone','the'];
const TY=D.toy;

// 1. sparse attention: weights before and after keeping the top 2
function dsa(){const f=el('nd-fig-dsa');if(!f)return;const w=W(f),h=250,S=TY.sparse,half=(w-16)/2;let b='';
  const panel=(x0,title,ws,kept,avg)=>{let s=T(x0+half/2,16,title,{fs:12.5,a:'middle',w:600});const bw=Math.min(46,(half-30)/3-12),top=40,bh=130;
    WORDS.forEach((wd,i)=>{const x=x0+14+i*((half-28)/3)+((half-28)/3-bw)/2,on=kept.indexOf(wd)>=0,v=on?ws[kept.indexOf(wd)]:0;
      s+=R(x,top,bw,bh,'var(--soft)',{st:'var(--line)',d:on?null:'3 3'});
      if(on)s+=R(x,top+bh-v*bh,bw,v*bh,AC,{op:.85});
      s+=T(x+bw/2,top+bh-v*bh-5,on?v.toFixed(3):'not read',{fs:11.5,a:'middle',fill:on?'var(--ink)':GR});
      s+=T(x+bw/2,top+bh+16,'"'+wd+'"',{fs:12,a:'middle'})+T(x+bw/2,top+bh+31,'score '+S.full_scores[i],{fs:11,a:'middle',fill:GR})});
    s+=T(x0+half/2,h-10,'brings back '+vec(avg),{fs:12,a:'middle',w:600});return s};
  b+=panel(4,'all keys read',S.full_weights,WORDS,S.full_avg)+L(w/2,26,w/2,h-28,'var(--line)',{d:'3 4'})+panel(w/2+4,'top 2 by score',S.kept_weights,S.kept,S.kept_avg);
  put(f,w,h,b,'Attention weights of the toy\'s "the" with all keys read and with the top 2 kept.')}

// 2. delta rule: what reading the key returns after each write
function delta(){const f=el('nd-fig-delta');if(!f)return;const w=W(f),h=262,Dl=TY.delta,half=(w-16)/2;let b='';
  const panel=(x0,title,reads,note)=>{let s=T(x0+half/2,16,title,{fs:12.5,a:'middle',w:600});const ox=x0+30,oy=180,sc=Math.min((half-60)/2.6,56);
    s+=L(ox,oy,ox+2.4*sc,oy,'var(--line)')+L(ox,oy,ox,oy-2.6*sc,'var(--line)');
    [1,2].forEach(t=>{s+=T(ox+t*sc,oy+14,String(t),{fs:10.5,a:'middle',fill:GR})+T(ox-6,oy-t*sc+4,String(t),{fs:10.5,a:'end',fill:GR})});
    reads.forEach((r,i)=>{const c=i?AC:GR;s+=L(ox,oy,ox+r[0]*sc,oy-r[1]*sc,c,{sw:2.5,arr:true});
      s+=T(ox+r[0]*sc+(r[0]?-2:10),oy-r[1]*sc+(r[0]?-8:10),String(i+1),{fs:11.5,fill:c,w:600,a:r[0]?'middle':'start'});
      s+=T(x0+8,oy+34+i*16,'after write '+(i+1)+': '+vec(r),{fs:11.5,fill:c,w:i?600:400})});
    s+=T(x0+8,oy+70,note,{fs:11,fill:GR});return s};
  b+=panel(4,'plain adding',[Dl.delta_read_after_first,Dl.sum_read],'a blend of both values')+L(w/2,26,w/2,h-28,'var(--line)',{d:'3 4'})+panel(w/2+4,'delta rule',[Dl.delta_read_after_first,Dl.delta_read],'wrote the difference '+vec(Dl.delta_correction));
  put(f,w,h,b,'What a memory returns for one key after two writes, with plain adding and with the delta rule.')}

// 3. hyper-connections: size of a copy over 12 layers, log scale
function hc(){const f=el('nd-fig-hc');if(!f)return;const w=W(f),h=250,x0=46,x1=w-14,y0=18,y1=h-40,H=D.hc;let b='';
  const X=l=>x0+(x1-x0)*l/12,lmin=Math.log(0.5),lmax=Math.log(30),Y=v=>y1-(y1-y0)*(Math.log(v)-lmin)/(lmax-lmin);
  [0.5,1,2,5,10,20].forEach(v=>b+=L(x0,Y(v),x1,Y(v),'var(--line)',{d:v===1?null:'2 3'})+T(x0-5,Y(v)+4,String(v),{fs:11,a:'end',fill:GR}));
  [0,3,6,9,12].forEach(l=>b+=T(X(l),y1+15,String(l),{fs:11,a:'middle',fill:GR}));b+=T((x0+x1)/2,y1+31,'layers passed (none of them writes anything)',{fs:11.5,a:'middle',fill:GR});
  b+=P(H.free.map((v,l)=>[X(l),Y(v)]),'var(--c2)',{sw:2.5})+P(H.ds.map((v,l)=>[X(l),Y(v)]),GD,{sw:2.5});
  b+=T(X(12)-4,Y(H.free[12])+16,'rows add to 1.3: '+H.free[12].toFixed(1),{fs:11.5,a:'end',fill:'var(--c2)',w:600});
  b+=T(X(12)-4,Y(1)+16,'doubly stochastic: stays 1',{fs:11.5,a:'end',fill:GD,w:600});
  b+=T(x0-40,y0-4,'first number',{fs:11,fill:GR});
  put(f,w,h,b,'First number of a copy of "the" across 12 mixing layers.')}

// 4. diffusion: passes against positions
function diff(){const f=el('nd-fig-diff');if(!f)return;const w=W(f),h=220,half=(w-16)/2;let b='';
  const grid=(x0,title,rows)=>{let s=T(x0+half/2,16,title,{fs:12.5,a:'middle',w:600});const cw=Math.min(64,(half-56)/3),ch=34,gx=x0+48;
    rows.forEach((row,r)=>{s+=T(gx-8,40+r*(ch+8)+ch/2+4,'step '+(r+1),{fs:11.5,a:'end',fill:GR});
      row.forEach((c,i)=>{const x=gx+i*(cw+6),y=40+r*(ch+8),nw=c[1]==='new',m=c[0]==='';
        s+=R(x,y,cw,ch,m?'var(--soft)':(nw?AC:'var(--acc2)'),{st:'var(--line)',d:m?'3 3':null,op:nw?.9:1});
        s+=T(x+cw/2,y+ch/2+4,m?(c[1]==='mask'?'[mask]':''):c[0],{fs:m?10.5:12,a:'middle',fill:m?GR:(nw?'var(--card)':'var(--ink)'),w:nw?600:400})})});return s};
  const ar=[[['dog','new'],['',''],['','']],[['dog','old'],['bone','new'],['','']],[['dog','old'],['bone','old'],['the','new']]];
  const df=[[['','mask'],['bone','new'],['','mask']],[['dog','new'],['bone','old'],['the','new']]];
  b+=grid(4,'next token: 3 steps',ar)+L(w/2,26,w/2,h-10,'var(--line)',{d:'3 4'})+grid(w/2+4,'diffusion: 2 steps',df);
  b+=T(w/2+4+half/2,h-14,'illustrative order',{fs:11,a:'middle',fill:GR});
  put(f,w,h,b,'Which positions are filled at each step: next-token prediction against a diffusion model.')}

// 5. loop: a plain stack, a loop, and the toy after each pass
function loop(){const f=el('nd-fig-loop');if(!f)return;const w=W(f),nw=w<520,h=nw?470:250;let b='';
  const cols=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)'],bw=nw?(w-40)/2-30:Math.min(104,(w-40)/3-40),bh=24,top=40;
  b+=T(14+bw/2+10,16,'plain: 6 blocks',{fs:12,a:'middle',w:600});
  for(let i=0;i<6;i++)b+=R(24,top+i*(bh+6),bw,bh,cols[i],{op:.8})+T(24+bw/2,top+i*(bh+6)+16,'block '+(i+1),{fs:11,a:'middle',fill:'var(--card)'});
  const x2=nw?w/2+10:24+bw+40;b+=T(x2+bw/2,16,'loop: 2 blocks \u00d7 3',{fs:12,a:'middle',w:600});
  for(let i=0;i<6;i++)b+=R(x2,top+i*(bh+6),bw,bh,cols[i%2],{op:.8})+T(x2+bw/2,top+i*(bh+6)+16,'block '+(i%2+1)+', pass '+(Math.floor(i/2)+1),{fs:11,a:'middle',fill:'var(--card)'});
  b+=L(x2+bw+8,top+2*(bh+6)+bh/2,x2+bw+8,top+bh/2,GR,{arr:true});
  const x3=nw?20:x2+bw+40,y3=nw?top+6*(bh+6)+40:top,P1=TY.pass1,P2=TY.pass2;
  b+=T(x3,y3-24+(nw?6:0),'the toy\'s "the", one block',{fs:12,w:600});
  [['start','(1, 0)','',''],['after pass 1',vec(P1.stream.the),'weight on "bone" 0.665','P("bone") '+P1.the_probs.bone.toFixed(3)],['after pass 2',vec(P2.stream.the),'weight on "bone" '+P2.the_weights[1].toFixed(3),'P("bone") '+P2.the_probs.bone.toFixed(3)]].forEach((r,i)=>{
    const y=y3+(nw?10:4)+i*(nw?52:58);b+=T(x3,y,r[0],{fs:11.5,fill:GR})+T(x3,y+15,r[1],{fs:12.5,w:600})+(r[2]?T(x3,y+30,r[2]+', '+r[3],{fs:11,fill:GR}):'')});
  put(f,w,h,b,'A plain stack against a loop, and the toy after each pass.')}

// 6. wren: held-out loss of each model (3 seeds) and loss by passes at test time
function wren(){const f=el('nd-fig-wren');if(!f)return;const w=W(f),M=D.wren.models,h=34+M.length*30+40;let b='';
  const lo=1.80,hi=2.20,x0=Math.min(200,w*0.42),x1=w-16,X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);
  [1.8,1.9,2.0,2.1,2.2].forEach(v=>b+=L(X(v),22,X(v),h-36,'var(--line)',{d:'2 3'})+T(X(v),h-22,v.toFixed(1),{fs:11,a:'middle',fill:GR}));
  b+=T((x0+x1)/2,h-6,w<520?'held-out loss (lower is better)':'held-out loss, nats per token (lower is better)',{fs:11.5,a:'middle',fill:GR});
  M.forEach((m,i)=>{const y=34+i*30,c=m.id==='loop2x3r'?'var(--c4)':m.loop?'var(--c2)':'var(--c1)';b+=T(x0-8,y+4,m.label,{fs:12,a:'end',w:600})+T(x0-8,y+17,m.sub,{fs:10.5,a:'end',fill:GR});
    m.seeds.forEach(v=>b+=C(X(v),y,4.5,c,{op:.85}));b+=L(X(m.mean),y-9,X(m.mean),y+9,'var(--ink)',{sw:1.5})});
  put(f,w,h,b,'Held-out loss of wren variants, three seeds each.')}
function passes(){const f=el('nd-fig-pass');if(!f)return;const w=W(f),h=240,x0=44,x1=w-14,y0=16,y1=h-42,S=D.wren.passes;let b='';
  const lo=1.8,hi=3.0,X=k=>x0+(x1-x0)*(k-1)/7,Y=v=>y1-(y1-y0)*(Math.min(v,hi)-lo)/(hi-lo);
  [1.8,2.0,2.2,2.4,2.6,2.8,3.0].forEach(v=>b+=L(x0,Y(v),x1,Y(v),'var(--line)',{d:'2 3'})+T(x0-5,Y(v)+4,v.toFixed(1),{fs:11,a:'end',fill:GR}));
  for(let k=1;k<=8;k++)b+=T(X(k),y1+15,String(k),{fs:11,a:'middle',fill:GR});
  b+=T((x0+x1)/2,y1+31,'passes run at test time',{fs:11.5,a:'middle',fill:GR});
  S.forEach((s,i)=>{const c=['var(--c2)','var(--c4)'][i];b+=P(s.mean.map((v,k)=>[X(k+1),Y(v)]),c,{sw:2.5});s.mean.forEach((v,k)=>{b+=C(X(k+1),Y(v),3.5,c);if(v>hi)b+=T(X(k+1),y0+10,'\u2191'+v.toFixed(1),{fs:10.5,a:'middle',fill:c})});
    const k=s.label_at;b+=T(X(k)+(i?0:6),Y(s.mean[k-1])+(i?-10:-8),s.label,{fs:11.5,fill:c,w:600,a:i?'middle':'start'})});
  put(f,w,h,b,'Quick held-out loss against the number of passes run at test time.')}

const all=()=>{dsa();delta();hc();diff();loop();wren();passes()};
RD.onRender(all);RD.onResize(all);all();
})();
// Advanced A6: every seed of every wren shape (from the same data as the figure)
(function(){const D=window.NDD,tb=document.getElementById('nd-adv-seeds');if(!D||!tb)return;
  tb.innerHTML=D.wren.models.map(m=>'<tr><td>'+m.label+' ('+m.sub.split(',')[0]+')</td><td class="n">'+m.sub.split(', ').pop()+'</td><td>'+m.seeds.map(v=>v.toFixed(4)).join(', ')+'</td><td class="n">'+m.mean.toFixed(3)+'</td></tr>').join('')})();
