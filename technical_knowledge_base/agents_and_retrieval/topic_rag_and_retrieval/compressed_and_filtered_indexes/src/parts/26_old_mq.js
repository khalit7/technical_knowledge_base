// ---- Advanced A3: the slider on shorter vectors (from the embedding models page) ----
// ---- Shared helpers for every tab of this page (window.EL); the line chart follows the sibling Rerankers page's ----
window.EL=(function(){
  const esc=RD.esc;
  const fmt=x=>x>=1e9?(x/1e9).toFixed(1)+' G':x>=1e6?(x/1e6).toFixed(1)+' M':x>=1e3?(x/1e3).toFixed(1)+' k':String(Math.round(x*10)/10);
  const C={'minilm-l6':'var(--c2)','bge-small':'var(--c1)','gte-modernbert':'var(--c3)','qwen3-emb-0.6b':'var(--c4)','colbert-small':'var(--c6)','bm25':'var(--mute)','e5-small-v2':'var(--c5)'};
  const NM={'minilm-l6':'all-MiniLM-L6-v2','bge-small':'bge-small-en-v1.5','gte-modernbert':'gte-modernbert-base','qwen3-emb-0.6b':'Qwen3-Embedding-0.6B','colbert-small':'ColBERT-small','bm25':'BM25','e5-small-v2':'e5-small-v2'};
  const SET={scifact:'SciFact',nfcorpus:'NFCorpus',hotpotqa:'Multi-hop'};
  // series: [{name,color,pts:[[x,y,tip,hollow,r]],dash,dots,line}]; o: x0,x1,y0,y1,xticks,yticks,xfmt,yfmt,xlabel,ylabel,h,hlines
  function chart(el,series,o){const W=Math.max(270,Math.min(RD.width(el),760)),H=o.h||Math.round(Math.min(340,Math.max(220,W*0.56)));const L=o.left||44,Rm=o.right||12,T=16,Bm=36;
    const xs=series.flatMap(s=>s.pts.map(p=>p[0])),ys=series.flatMap(s=>s.pts.map(p=>p[1]));
    let x0=o.x0!==undefined?o.x0:Math.min(...xs),x1=o.x1!==undefined?o.x1:Math.max(...xs);
    let y0=o.y0!==undefined?o.y0:Math.min(...ys),y1=o.y1!==undefined?o.y1:Math.max(...ys);if(y1===y0)y1=y0+1;if(x1===x0)x1=x0+1;
    const X=v=>L+(v-x0)/(x1-x0)*(W-L-Rm),Y=v=>T+(1-(v-y0)/(y1-y0))*(H-T-Bm);let s='';
    (o.xticks||[]).forEach(v=>{const x=X(v);s+='<line x1="'+x+'" y1="'+T+'" x2="'+x+'" y2="'+(H-Bm)+'" stroke="var(--line)"/>'+RD.t(x,H-Bm+13,o.xfmt?o.xfmt(v):fmt(v),{a:'middle',fs:10,fill:'var(--mute)'})});
    (o.yticks||[]).forEach(v=>{const y=Y(v);s+='<line x1="'+L+'" y1="'+y+'" x2="'+(W-Rm)+'" y2="'+y+'" stroke="var(--line)"/>'+RD.t(L-4,y+3,o.yfmt?o.yfmt(v):String(v),{a:'end',fs:10,fill:'var(--mute)'})});
    (o.hlines||[]).forEach(h=>{const y=Y(h[0]);s+='<line x1="'+L+'" y1="'+y+'" x2="'+(W-Rm)+'" y2="'+y+'" stroke="'+(h[2]||'var(--mute)')+'" stroke-dasharray="4 3"/>'+RD.t(L+4,y-4,h[1],{fs:10,fill:h[2]||'var(--mute)'})});
    if(o.pre)s+=o.pre(X,Y);
    series.forEach(se=>{const p=se.pts;if(se.line!==false&&p.length>1)s+='<polyline fill="none" stroke="'+se.color+'" stroke-width="'+(se.w||1.8)+'"'+(se.dash?' stroke-dasharray="5 3"':'')+' points="'+p.map(q=>X(q[0]).toFixed(1)+','+Y(q[1]).toFixed(1)).join(' ')+'"/>';
      if(se.dots!==false)p.forEach(q=>{const hol=q[3]==='h'||se.hollow;s+='<circle cx="'+X(q[0]).toFixed(1)+'" cy="'+Y(q[1]).toFixed(1)+'" r="'+(q[4]||se.r||3.2)+'" fill="'+(hol?'var(--bg)':se.color)+'" stroke="'+se.color+'" stroke-width="1.4"'+(se.op?' opacity="'+se.op+'"':'')+'><title>'+esc(q[2]||'')+'</title></circle>'})});
    if(o.post)s+=o.post(X,Y);
    s+=RD.t((L+W-Rm)/2,H-4,o.xlabel||'',{a:'middle',fs:11,fill:'var(--mute)'})+RD.t(L+4,T-4,o.ylabel||'',{fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H,s,o.label||'chart');return {X,Y,W,H}}
  function legend(el,items){el.innerHTML=items.map(i=>'<span><i style="background:'+i[1]+'"></i>'+esc(i[0])+'</span>').join('')}
  // horizontal bars: rows [{name,v,color,txt,hl}]
  function bars(el,rows,o){o=o||{};const mx=o.max||Math.max(...rows.map(r=>r.v)),mn=o.min||0;
    el.innerHTML='<div class="bars">'+rows.map(r=>'<div class="row'+(r.hl?' hl':'')+'"><div class="nm" title="'+esc(r.name)+'">'+esc(r.name)+'</div><div class="track"><div class="fill" style="width:'+Math.max(0,Math.min(100,100*(r.v-mn)/(mx-mn))).toFixed(1)+'%;background:'+(r.color||'var(--acc)')+'"></div></div><div class="val">'+(r.txt!==undefined?r.txt:r.v)+'</div></div>').join('')+'</div>'}
  // interval rows: [{name,v,lo,hi,color,note}] drawn on a shared axis, with an optional reference line
  function intervals(el,rows,o){o=o||{};const W=Math.max(270,Math.min(RD.width(el),760)),lab=Math.min(170,Math.round(W*0.36)),R=46,rh=24,H=rows.length*rh+30;
    const lo=o.lo!==undefined?o.lo:Math.min(...rows.map(r=>r.lo)),hi=o.hi!==undefined?o.hi:Math.max(...rows.map(r=>r.hi));
    const X=v=>lab+(v-lo)/(hi-lo)*(W-lab-R);let s='';
    (o.ticks||[]).forEach(v=>{s+='<line x1="'+X(v)+'" y1="4" x2="'+X(v)+'" y2="'+(H-22)+'" stroke="var(--line)"/>'+RD.t(X(v),H-8,(o.tfmt||(x=>x.toFixed(2)))(v),{a:'middle',fs:10,fill:'var(--mute)'})});
    if(o.ref!==undefined)s+='<line x1="'+X(o.ref)+'" y1="2" x2="'+X(o.ref)+'" y2="'+(H-22)+'" stroke="var(--ink)" stroke-dasharray="3 3"/>';
    const mc=Math.max(8,Math.floor((lab-8)/6.4));rows.forEach((r,i)=>{const y=12+i*rh;const nm=r.name.length>mc?r.name.slice(0,mc-1)+'…':r.name;s+='<g><title>'+esc(r.name)+'</title>'+RD.t(lab-6,y+4,esc(nm),{a:'end',fs:11,fill:r.dim?'var(--mute)':undefined})+'</g>';
      s+='<line x1="'+X(r.lo)+'" y1="'+y+'" x2="'+X(r.hi)+'" y2="'+y+'" stroke="'+(r.color||'var(--acc)')+'" stroke-width="2"/>'+
        '<circle cx="'+X(r.v)+'" cy="'+y+'" r="4.5" fill="'+(r.color||'var(--acc)')+'"><title>'+esc(r.name+': '+r.v.toFixed(3)+' ('+r.lo.toFixed(3)+' to '+r.hi.toFixed(3)+')')+'</title></circle>'+
        RD.t(W-R+4,y+4,r.txt||r.v.toFixed(3),{fs:10.5})});
    el.innerHTML=RD.svg(W,H,s,o.label||'intervals');return X}
  function seg(id,f){const el=document.getElementById(id);RD.seg(el,f);return ()=>{const b=el.querySelector('button.on');return b?b.dataset.m:null}}
  // blue for positive, orange for negative, opacity by magnitude
  const heat=(v,m)=>{const a=Math.min(1,Math.abs(v)/m);return (v>=0?'var(--c1)':'var(--c2)')+'" fill-opacity="'+(0.12+0.88*a).toFixed(2)};
  const short=m=>m.replace(/^.*\//,'');
  return {esc,fmt,C,NM,SET,chart,legend,bars,intervals,seg,heat,short};
})();
(function(){const E=window.EMB,draws=[];const reg=f=>{draws.push(f);RD.onRender(f,"t-adv")};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){window.__jsErr&&window.__jsErr(e.message)}}),"t-adv");
document.querySelectorAll('.emb-prd').forEach(box=>{const ans=box.querySelector('.ans');
  box.querySelectorAll('.opts button').forEach(b=>b.addEventListener('click',()=>{const right=b.dataset.r==='1';
    box.querySelectorAll('.opts button').forEach(x=>x.classList.remove('right','wrong'));b.classList.add(right?'right':'wrong');
    box.querySelector('.opts button[data-r="1"]').classList.add('right');
    ans.hidden=false;ans.innerHTML=ans.innerHTML.replace(/^<span class="verdict">[^<]*<\/span>/,'');ans.insertAdjacentHTML('afterbegin','<span class="verdict">'+(right?'Yes.':'Not quite.')+'</span>')}))});
  // ---------- smaller vectors: dimensions slider, precision switch
  (function(){const el=document.getElementById('emb-mq-svg');if(!el||!E.mq)return;const M=E.mq;
    const SH=[1/32,1/16,1/8,1/4,1/2,1],SN=['1/32','1/16','1/8','1/4','1/2','all'];let prec='float32';const dEl=document.getElementById('emb-mq-d');
    const pick=p=>p==='binary100'?['binary',100]:[p,null];
    const series=(m,p)=>{const [pr,rs]=pick(p);const full=M.full[m],D=M.dim[m];
      const pts=M[m].filter(r=>r[1]===pr&&r[2]===rs).map(r=>[Math.log2(r[0]/D),r[4]/full,r[0],r[3],r[4],r[5]]);
      if(m!=='qwen3')pts.push([0,1,D,D*4,full,1]);return pts.sort((a,b)=>a[0]-b[0])};
    function draw(){const si=+dEl.value,sh=SH[si],xv=Math.log2(sh);document.getElementById('emb-mq-dv').textContent=SN[si]+' ('+Math.round(sh*M.dim.qwen3)+' of Qwen3\'s '+M.dim.qwen3+')';
      const PN={float32:'float32',int8:'int8',binary:'binary',binary100:'binary + rescore 100'};
      const ser=[];
      if(prec!=='float32')ser.push({name:'Qwen3 float32',color:'var(--c4)',pts:series('qwen3','float32').map(p=>[p[0],p[1],'Qwen3 float32, '+p[2]+' dims: '+p[4].toFixed(3)]),dash:1,op:0.5,r:2.5});
      ser.push({name:'Qwen3',color:'var(--c4)',w:2.6,pts:series('qwen3',prec).map(p=>[p[0],p[1],'Qwen3 '+PN[prec]+', '+p[2]+' dims, '+p[3]+' B: '+p[4].toFixed(3)])});
      ser.push({name:'bge',color:'var(--c1)',pts:series('bge','float32').map(p=>[p[0],p[1],'bge-small float32, '+p[2]+' dims: '+p[4].toFixed(3)])});
      ser.push({name:'gte',color:'var(--c3)',pts:series('gte','float32').map(p=>[p[0],p[1],'gte-modernbert float32, '+p[2]+' dims: '+p[4].toFixed(3)])});
      const narrow=RD.width(el)<480;
      EL.chart(el,ser,{x0:-5.2,x1:0.2,y0:0,y1:1.05,xticks:[-5,-4,-3,-2,-1,0],xfmt:v=>v===0?'all':'1/'+Math.pow(2,-v),yticks:[0,0.25,0.5,0.75,1],yfmt:v=>Math.round(100*v)+'%',
        xlabel:'share of the dimensions kept',ylabel:'share of the full nDCG@10 (SciFact)',h:270,
        pre:(X,Y)=>'<line x1="'+X(xv)+'" y1="16" x2="'+X(xv)+'" y2="'+Y(0)+'" stroke="var(--acc)" stroke-width="1.5" stroke-dasharray="4 3"/>',
        post:(X,Y)=>{const lab=(t,p,c,dy)=>p?RD.t(X(p[0])-(narrow?2:6),Y(p[1])+dy,t,{a:'end',fs:11,fill:c,w:600}).replace('<text ','<text style="paint-order:stroke;stroke:var(--bg);stroke-width:3px" '):'';
          const q=series('qwen3',prec),b=series('bge','float32'),g=series('gte','float32');
          return lab('Qwen3 '+(narrow&&prec==='binary100'?'bin+100':PN[prec]),q[1],'var(--c4)',-8)+lab('bge-small',b[0],'var(--c1)',16)+lab('gte',g[0],'var(--c3)',-6)}});
      const at=(m,p)=>series(m,p).find(r=>Math.abs(r[0]-xv)<1e-9);const q=at('qwen3',prec),b=at('bge','float32'),g=at('gte','float32');
      const fmtB=x=>x>=1e9?(x/1e9).toFixed(2)+' GB':(x/1e6).toFixed(0)+' MB';
      document.getElementById('emb-mq-ctr').innerHTML='<span>Qwen3 '+PN[prec]+': <b>'+(q?q[3]+' B':'n/a')+'</b> per vector, nDCG@10 <b>'+(q?q[4].toFixed(3):'n/a')+'</b> (<b>'+(q?Math.round(100*q[1])+'%':'n/a')+'</b> of full), exact top 10 kept <b>'+(q?q[5].toFixed(3):'n/a')+'</b>, 1M vectors <b>'+(q?fmtB(q[3]*1e6):'n/a')+'</b></span>'+
        '<span>bge-small float32 at this share: <b>'+(b?b[4].toFixed(3)+' ('+Math.round(100*b[1])+'%)':'not run')+'</b></span><span>gte-modernbert: <b>'+(g?g[4].toFixed(3)+' ('+Math.round(100*g[1])+'%)':'not run at this share')+'</b></span>'}
    RD.seg(document.getElementById('emb-mq-prec'),v=>{prec=v;draw()});dEl.addEventListener('input',draw);reg(draw)})();
})();
