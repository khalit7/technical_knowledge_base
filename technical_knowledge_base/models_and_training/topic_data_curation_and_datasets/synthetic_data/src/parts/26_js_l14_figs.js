// ---- Lesson 14: the Reading tab's figures (static SVG from window.L14 and published numbers quoted in the captions) ----
(function(){
  const D=window.L14||{},$=id=>document.getElementById(id);
  const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const fmt=(x,d)=>Number(x).toLocaleString('en-GB',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
  const W=el=>Math.max(260,Math.min(560,el.clientWidth||460));
  const svg=(w,h,body,label)=>'<svg viewBox="0 0 '+w+' '+h+'" width="100%" role="img" aria-label="'+esc(label)+'" style="max-width:'+w+'px;display:block">'+body+'</svg>';
  const T=(x,y,t,o)=>'<text x="'+x+'" y="'+y+'" font-size="'+((o&&o.fs)||12)+'" fill="'+((o&&o.c)||'var(--ink)')+'"'+(o&&o.a?' text-anchor="'+o.a+'"':'')+(o&&o.b?' font-weight="600"':'')+'>'+esc(t)+'</text>';
  // horizontal bars: rows [{l, v, c, note}], axis from lo to hi
  function hbars(el,rows,lo,hi,unit,d,label){if(!el)return;const w=W(el),lw=Math.min(190,w*0.42),rh=30,h=rows.length*rh+20,x0=lw,x1=w-56;
    const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);let s='';
    rows.forEach((r,i)=>{const y=i*rh+6;s+=T(4,y+15,r.l,{fs:12})+'<rect x="'+x0+'" y="'+(y+3)+'" width="'+Math.max(1,X(r.v)-x0).toFixed(1)+'" height="16" rx="3" fill="'+r.c+'"/>'+T(X(r.v)+5,y+16,fmt(r.v,d)+(unit||''),{fs:12,b:1})});
    s+='<line x1="'+x0+'" x2="'+x0+'" y1="2" y2="'+(h-14)+'" stroke="var(--line)"/>'+T(x0,h-2,fmt(lo,0)+(lo?' (axis starts here)':''),{fs:10.5,c:'var(--mute)'});
    el.innerHTML=svg(w,h,s,label)}
  function ex(){const el=$('l14-ex'),E=D.example;if(!el)return;
    if(!E){el.innerHTML='<p class="small">PENDING: the example page is chosen when the rewrites exist.</p>';return}
    const box=(t,txt,cls)=>'<div class="l14-exlab">'+t+'</div><div class="l14-doc '+(cls||'')+'">'+esc(txt||'(missing)')+'</div>';
    el.innerHTML=box('The page (FineWeb row)',E.source)+box('Medium rewrite',E.medium,'med')+box('Q/A rewrite',E.qa,'qa')}
  function mix(){const el=$('l14-mix');if(!el)return;const P=D.pool,b=D.mix_med,c=D.mix_two,B=159973376;
    if(!P||!b){el.innerHTML='<p class="small">PENDING: drawn when the recipes are built.</p>';return}
    const rec=[{l:'(a) real only',parts:[['real',B,P.epochs_at_B]]},
      {l:'(b) real + Medium',parts:[['real',B*P.tokens/b.tokens,b.passes_at_160M],['med',B*(b.tokens-P.tokens)/b.tokens,b.passes_at_160M]]}];
    if(c){const q=c.qa.sparrow_tokens,m=c.medium.sparrow_tokens,r=2*P.tokens;rec.push({l:'(c) real + Medium + Q/A',parts:[['real',B*r/c.tokens,c.real_reads],['med',B*m/c.tokens,c.passes_at_160M],['qa',B*q/c.tokens,c.passes_at_160M]]})}
    const col={real:'var(--c1)',med:'var(--c2)',qa:'var(--c4)'},nm={real:'real',med:'Medium',qa:'Q/A'};
    const w=W(el),x0=8,x1=w-8,rh=58,h=rec.length*rh+18;let s='';
    rec.forEach((r,i)=>{const y=i*rh+4;s+=T(x0,y+13,r.l,{fs:12.5,b:1});let x=x0;
      r.parts.forEach(([k,v,reads])=>{const ww=(x1-x0)*v/B;s+='<rect x="'+x.toFixed(1)+'" y="'+(y+20)+'" width="'+ww.toFixed(1)+'" height="26" fill="'+col[k]+'" stroke="var(--card)" stroke-width="1.5"/>';
        if(ww>60)s+=T(x+ww/2,y+38,nm[k]+', read '+fmt(reads,1)+'x',{fs:11.5,a:'middle',c:'#fff',b:1});x+=ww})});
    s+=T(x0,h-2,'0',{fs:10.5,c:'var(--mute)'})+T(x1,h-2,'160M tokens',{fs:10.5,c:'var(--mute)',a:'end'});
    el.innerHTML=svg(w,h,s,'What each recipe reads in 160M tokens')}
  function res(){const el=$('l14-res');if(!el)return;const R=D.runs||{};
    const arms=[['(a) real only','l14_real','var(--c1)'],['(b) + Medium','l14_med','var(--c2)'],['(c) + Medium + Q/A','l14_two','var(--c4)']];
    const pts=arms.map(([l,p,c])=>({l,c,v:Object.keys(R).filter(k=>k.startsWith(p+'_s')&&R[k]).map(k=>R[k].bpb_c4_domains)}));
    const all=pts.flatMap(p=>p.v);if(!all.length){el.innerHTML='<p class="small">PENDING: drawn when the runs land.</p>';return}
    const ma=pts[0].v.length?pts[0].v.reduce((a,b)=>a+b)/pts[0].v.length:null;
    let lo=Math.min(...all,ma!=null?ma-0.04:9),hi=Math.max(...all,ma!=null?ma+0.04:0);const pad=(hi-lo)*0.12;lo-=pad;hi+=pad;
    const w=W(el),lw=150,x0=lw,x1=w-14,rh=34,h=arms.length*rh+30,X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);let s='';
    if(ma!=null)s+='<rect x="'+X(ma-3*0.0114).toFixed(1)+'" y="2" width="'+(X(ma+3*0.0114)-X(ma-3*0.0114)).toFixed(1)+'" height="'+(arms.length*rh)+'" fill="var(--soft)" stroke="var(--line)"/>';
    pts.forEach((p,i)=>{const y=i*rh+18;s+=T(4,y+4,p.l,{fs:12});p.v.forEach(v=>{s+='<circle cx="'+X(v).toFixed(1)+'" cy="'+y+'" r="5" fill="'+p.c+'"/>'});
      if(p.v.length){const m=p.v.reduce((a,b)=>a+b)/p.v.length;s+=T(X(m),y-8,'mean '+fmt(m,3),{fs:11,a:'middle',c:'var(--mute)'})}else s+=T(x0,y+4,'pending',{fs:11,c:'var(--mute)'})});
    for(let k=0;k<=4;k++){const v=lo+(hi-lo)*k/4;s+=T(X(v),h-4,fmt(v,3),{fs:10.5,a:'middle',c:'var(--mute)'})}
    el.innerHTML=svg(w,h,s,'C4 bits per byte per recipe, one dot per seed')}
  function opens(){const el=$('l14-open');if(!el)return;const S=(window.SY||{}).sets||[],by={};S.forEach(x=>by[x.key]=x);const V=D.div||{};
    const rows=[{l:'TinyStories',v:by.tinystories,c:'var(--c4)'},{l:'Cosmopedia, Khan units',v:by.cosmo_khan,c:'var(--c4)'},{l:'Cosmopedia, stories',v:by.cosmo_stories,c:'var(--c4)'},
      {l:'FineWeb rows',v:by.fineweb,c:'var(--mute)'},{l:'our real pool',v:V.real,c:'var(--mute)'},{l:'our Medium rewrites',v:V.medium,c:'var(--c2)'},{l:'our Q/A rewrites, tags removed',v:(D.qa_extra||{}).qa_notag||V.qa,c:'var(--c2)'}]
      .filter(r=>r.v).map(r=>({l:r.l,v:100*r.v.openings_top10_share,c:r.c}));
    hbars(el,rows,0,100,'%',1,'Share of documents starting with one of the ten commonest openings')}
  function wrap(){hbars($('l14-wrap'),[{l:'half C4 (85B real)',v:47.4,c:'var(--c1)'},{l:'full C4 (170B real)',v:47.3,c:'var(--c1)'},{l:'rephrased only (85B)',v:49.4,c:'var(--c2)'},{l:'rephrased + C4',v:49.4,c:'var(--c2)'}],45,50,'',1,'WRAP Table 1 averages')}
  function gsize(){hbars($('l14-gsize'),[{l:'no synthetic text',v:45.5,c:'var(--mute)'},{l:'1B generator',v:47.3,c:'var(--c2)'},{l:'3B generator',v:48.8,c:'var(--c2)'},{l:'8B generator',v:49.2,c:'var(--c2)'}],44,50,'',1,'BeyondWeb Figure 9')}
  function flops(){const el=$('l14-flops'),Fl=D.flops;if(!el)return;if(!Fl){el.innerHTML='<p class="small">PENDING: drawn when both rewriting passes have run.</p>';return}
    const e=v=>v/1e16;hbars(el,[{l:'train sparrow once (6ND)',v:e(Fl.train),c:'var(--c1)'},{l:'write Medium rewrites',v:e(Fl.gen_med),c:'var(--c2)'},{l:'write Q/A rewrites',v:e(Fl.gen_qa),c:'var(--c4)'}],0,Math.max(e(Fl.train),e(Fl.gen_med),e(Fl.gen_qa))*1.15,' x 10^16',1,'FLOPs of training against generation');
    const c=$('l14-flops-cap');if(c&&!c.dataset.done){c.dataset.done=1;c.innerHTML+=' Values in units of 10<sup>16</sup> FLOPs: training '+fmt(e(Fl.train),2)+', Medium pass '+fmt(e(Fl.gen_med),2)+', Q/A pass '+fmt(e(Fl.gen_qa),2)+'.'}}
  const all=()=>{ex();mix();res();opens();wrap();gsize();flops()};
  all();(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-read']=window.TAB_RENDER['t-read']||[]).push(all);
  let t=0;addEventListener('resize',()=>{clearTimeout(t);t=setTimeout(()=>{mix();res();opens();wrap();gsize();flops()},80)});
})();
