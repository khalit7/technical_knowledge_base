// The Reading tab's three figures, drawn from window.RCD (26_js_rc_data.js) at the width of their card.
(function(){
  const D=window.RCD;if(!D)return;
  const $=id=>document.getElementById(id);
  const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
  const T=(x,y,t,o)=>{o=o||{};return '<text x="'+x+'" y="'+y+'" style="font-size:'+(o.fs||11)+'px;fill:'+(o.c||'var(--ink)')+(o.w?';font-weight:'+o.w:'')+'" text-anchor="'+(o.a||'start')+'">'+esc(t)+'</text>'};
  const R=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+h.toFixed(1)+'" rx="'+(o.rx||1.5)+'" style="fill:'+f+(o.s?';stroke:'+o.s+';stroke-width:1':'')+(o.op?';opacity:'+o.op:'')+'"/>'};
  const W=el=>Math.max(300,Math.min(620,(el&&el.clientWidth)||480));
  const B=x=>(x/1e9).toFixed(2)+'B';

  // gpt-oss-120b: blocks, one block's experts, and where its learned numbers sit
  function go(){
    const el=$('rc-fig-go');if(!el)return;const w=W(el);const m=D.models.find(r=>r.n==='gpt-oss-120b');
    let s='';const L=36,x0=6,cw=(w-12)/L;
    s+=T(x0,12,'36 blocks: attention (top), experts (bottom)',{fs:11.5,w:600});
    for(let i=0;i<L;i++){const x=x0+i*cw;const win=i%2===0;
      s+=R(x+.5,20,cw-1,20,win?'var(--c6)':'var(--c1)');s+=R(x+.5,43,cw-1,20,'var(--c2)',{op:.75})}
    s+=T(x0,78,'teal: a window of 128 tokens (18 layers)',{fs:10.5,c:'var(--mute)'})+T(x0,91,'blue: reads everything (18); orange: 128 experts',{fs:10.5,c:'var(--mute)'});
    // one block's experts: 128 cells, 4 lit (illustrative)
    s+=T(x0,110,'one block\u2019s 128 experts: a token runs 4',{fs:11.5,w:600});
    const lit=new Set([9,46,77,113]);const per=32,ew=(w-12)/per;
    for(let i=0;i<128;i++){const r=Math.floor(i/per),c=i%per;s+=R(x0+c*ew+.5,118+r*13,ew-1,11,lit.has(i)?'var(--c2)':'var(--soft)',{s:'var(--line)'})}
    // where the learned numbers sit
    const P=m.parts,tot=m.total;const segs=[['experts (all 128 per block)',P['feed-forward (all experts)'],'var(--c2)'],['attention',P.attention,'var(--c1)'],['embedding and output',P.embedding+P['output layer'],'var(--c5)']];
    const y=190;s+=T(x0,y-6,'where the '+B(tot)+' learned numbers sit',{fs:11.5,w:600});let x=x0;
    segs.forEach(g=>{const ww=(w-12)*g[1]/tot;s+=R(x,y,ww,16,g[2]);x+=ww});
    let ty=y+32;segs.forEach(g=>{s+=R(x0,ty-9,10,10,g[2])+T(x0+15,ty,g[0]+': '+B(g[1])+' ('+(100*g[1]/tot).toFixed(1)+'%)',{fs:10.5});ty+=15});
    s+=T(x0,ty+4,'active per token, without the embedding: '+B(m.active)+' ('+(100*m.active/tot).toFixed(1)+'%)',{fs:10.5,w:600});
    el.innerHTML='<svg viewBox="0 0 '+w+' '+(ty+12)+'" role="img" aria-label="gpt-oss-120b: 36 blocks alternating windowed and full attention, each with 128 experts of which 4 run; '+B(tot)+' stored, '+B(m.active)+' active">'+s+'</svg>';
  }

  // six models: stored and active (log), cache held at 131,072 tokens (log)
  function six(){
    const el=$('rc-fig-six');if(!el)return;const w=W(el);const M=D.models;
    const lab=Math.min(132,w*.3),gap=30,pw=(w-lab-gap-8)/2,row=34,top=40;
    const lx=(v,lo,hi)=>pw*(Math.log10(v)-Math.log10(lo))/(Math.log10(hi)-Math.log10(lo));
    let s=T(lab,12,'left: learned numbers (billions)',{fs:11,w:600})+T(w-2,26,'right: held at 131,072 tokens (GiB)',{fs:11,w:600,a:'end'});
    const a0=lab,b0=lab+pw+gap;
    [1,10,100,1000].forEach(v=>{const x=a0+lx(v*1e9,1e9,4e12);s+='<line x1="'+x+'" x2="'+x+'" y1="'+(top-4)+'" y2="'+(top+row*M.length)+'" style="stroke:var(--line)"/>'+T(x,top+row*M.length+12,v>=1000?'1,000':String(v),{fs:9.5,c:'var(--mute)',a:'middle'})});
    [1,3,10,30].forEach(v=>{const x=b0+lx(v,1,90);s+='<line x1="'+x+'" x2="'+x+'" y1="'+(top-4)+'" y2="'+(top+row*M.length)+'" style="stroke:var(--line)"/>'+T(x,top+row*M.length+12,String(v),{fs:9.5,c:'var(--mute)',a:'middle'})});
    M.forEach((m,i)=>{const y=top+i*row;
      s+=T(0,y+14,m.n,{fs:11});
      s+=R(a0,y+2,lx(m.total,1e9,4e12),10,'var(--dim)');s+=R(a0,y+14,lx(m.active,1e9,4e12),10,'var(--c1)');
      s+=T(a0+lx(m.total,1e9,4e12)+3,y+11,B(m.total),{fs:9.5,c:'var(--mute)'});
      s+=T(a0+lx(m.active,1e9,4e12)+3,y+23,B(m.active),{fs:9.5,c:'var(--c1)'});
      const hv=m.held+m.state;s+=R(b0,y+6,lx(hv,1,90),14,'var(--c3)');
      s+=T(b0+lx(hv,1,90)+3,y+17,m.held.toFixed(2)+(m.state?' + '+(m.state*1024).toFixed(0)+' MiB':''),{fs:9.5,c:'var(--mute)'});
    });
    el.innerHTML='<svg viewBox="0 0 '+w+' '+(top+row*M.length+18)+'" role="img" aria-label="Six released models: learned numbers stored and active, and cache held by one 131,072-token request">'+s+'</svg>';
  }

  // the 80 GB card: weights, whole requests, rest, reserve
  function dz(){
    const el=$('rc-fig-dz');if(!el)return;const w=W(el);const C=D.design.cands,card=D.design.card,room=D.design.room;
    const lab=Math.min(150,w*.32),bw=w-lab-8,row=40,top=10,sc=bw/card;const short={mha:'MHA',gqa:'GQA-8 (as released)',mla:'MLA',win:'GQA-8 + windows',hyb:'Hybrid 3:1',gptoss:'gpt-oss-120b',q8:'Dense 8B, MXFP4 FFN'};
    let s='';
    C.forEach((c,i)=>{const y=top+i*row;s+=T(0,y+15,short[c.k]||c.k,{fs:11,w:600})+T(0,y+28,(c.req||0)+(c.req===1?' request':' requests'),{fs:10,c:'var(--mute)'});
      let x=lab;s+=R(x,y+4,c.w*sc,22,'var(--dim)');x+=c.w*sc;
      const n=c.req||0;for(let j=0;j<n;j++){s+=R(x+.5,y+4,c.held*sc-1,22,'var(--c3)',{op:.85});x+=c.held*sc}
      const left=room-c.w-n*c.held;if(left>0)s+=R(x,y+4,left*sc,22,'transparent',{s:'var(--line)'});
      if(!n&&c.held>room-c.w)s+=T(lab+c.w*sc+4,y+19,'one request needs '+c.held.toFixed(0)+' GiB: none fit',{fs:9.5,c:'var(--bad)'});
      s+=R(lab+room*sc,y+4,(card-room)*sc,22,'var(--soft)',{s:'var(--line)'});
    });
    const yb=top+C.length*row+6;s+=T(lab,yb,'0',{fs:9.5,c:'var(--mute)'})+T(lab+room*sc,yb+12,room.toFixed(1)+' room',{fs:9.5,c:'var(--mute)',a:'end'})+T(lab+bw,yb,card.toFixed(1)+' GiB',{fs:9.5,c:'var(--mute)',a:'end'});
    el.innerHTML='<svg viewBox="0 0 '+w+' '+(yb+18)+'" role="img" aria-label="One 80 GB card: weights and how many 131,072-token requests fit for each design">'+s+'</svg>';
  }
  const all=()=>{go();six();dz()};
  if(window.RD&&RD.onRender)RD.onRender(all,'t-read');
  if(document.readyState!=='loading')all();else addEventListener('DOMContentLoaded',all);
  let lw=0,t=0;addEventListener('resize',()=>{clearTimeout(t);t=setTimeout(()=>{const r=$('t-read');if(!r||r.hidden)return;const w=r.clientWidth;if(Math.abs(w-lw)>30){lw=w;all()}},90)});
})();
