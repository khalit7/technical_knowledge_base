// ---- Reading figures of lesson 13. Data: window.IT13D (22_js_it13_data.js, written by src/l13/make_l13_data.py). ----
(function(){
  if(!window.RD||!window.IT13D)return;
  const D=IT13D,t=RD.t,esc=RD.esc;
  const f2=x=>(x==null||isNaN(x))?'':(Math.abs(x)<0.005?'0':x.toFixed(2).replace(/^(-?)0\./,'$1.'));
  const wOf=el=>Math.max(290,Math.min(640,RD.width(el)-8));
  const draws=[];const reg=f=>draws.push(f);
  const redraw=()=>draws.forEach(f=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}});
  const COL=['#4e79a7','#f28e2b','#59a14f','#b07aa1','#d4a72c','#76b7b2','#e15759','#9c755f'];

  // ---- 1. the two ways of acting (opening) ----
  (function(){const el=document.getElementById('it13-two');if(!el)return;
    function draw(){let W=wOf(el),H=176,bw=(W-26)/2,s=[];
      [0,1].forEach(k=>{const x0=8+k*(bw+10);
        s+='<rect x="'+x0+'" y="6" width="'+bw+'" height="'+(H-14)+'" rx="10" fill="var(--soft)" stroke="var(--line)"/>';
        s+=t(x0+bw/2,24,k?'Editing (section 6)':'Steering (sections 1 to 5)',{a:'middle',fs:12.5,w:600});
        // a small stack of 4 blocks
        for(let i=0;i<4;i++){const y=H-36-i*26;
          const hot=(k===1&&i===1);
          s+='<rect x="'+(x0+14)+'" y="'+y+'" width="'+(bw-90)+'" height="20" rx="4" fill="'+(hot?'var(--acc2)':'var(--card)')+'" stroke="'+(hot?'var(--acc)':'var(--line)')+'"'+(hot?' stroke-width="1.8"':'')+'/>';
          s+=t(x0+20,y+14,'block '+(i+1),{fs:10.5,fill:'var(--mute)'});}
        if(k===0){const y=H-36-1*26+10;
          s+='<path d="M'+(x0+bw-66)+' '+y+' h 40" stroke="var(--acc)" stroke-width="2" marker-end="url(#it13ar)"/>';
          s+=t(x0+bw-26,y-6,'+ v',{a:'middle',fs:12,fill:'var(--acc)',w:700});
          s+=t(x0+bw/2,H-12,'weights unchanged',{a:'middle',fs:11,fill:'var(--mute)'});}
        else{s+=t(x0+bw-46,H-36-26+14,'W + &#916;W',{a:'middle',fs:11.5,fill:'var(--acc)',w:700});
          s+=t(x0+bw/2,H-12,'weights changed for good',{a:'middle',fs:11,fill:'var(--mute)'});}
      });
      const defs='<defs><marker id="it13ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--acc)"/></marker></defs>';
      el.innerHTML=RD.svg(W,H,defs+s,'Steering adds a vector while the model runs; editing changes a weight matrix');}
    reg(draw);})();

  // ---- 2. one run with the vector added (section 1) ----
  (function(){const el=document.getElementById('it13-addfig');if(!el)return;
    const toks=D.addTokens||[];
    function draw(){let W=wOf(el),n=toks.length,x0=64,cw=Math.min(34,(W-x0-10)/n),ch=20,gap=22,H=40+6*ch+gap+44,s=[];
      // rows, top (block 6) to bottom (block 1), with a gap between block 3 and block 4 for the added vector
      const rowY=b=>30+(6-b)*ch+(b>=4?0:gap);
      for(let b=6;b>=1;b--){const y=rowY(b);
        s+=t(x0-8,y+14,'block '+b,{a:'end',fs:10.5,fill:'var(--mute)'});
        for(let i=0;i<n;i++)s+='<rect x="'+(x0+i*cw+1)+'" y="'+(y+1)+'" width="'+(cw-2)+'" height="'+(ch-2)+'" rx="3" fill="var(--card)" stroke="var(--line)"/>';}
      const gy=rowY(3);                                   // the gap sits just above block 3's row
      for(let i=1;i<n;i++)s+='<path d="M'+(x0+i*cw+cw/2)+' '+(gy-2)+' v -'+(gap-6)+'" stroke="var(--acc)" stroke-width="2" marker-end="url(#it13ar2)"/>';
      s+=t(x0-8,gy-6,'after 3',{a:'end',fs:10.5,fill:'var(--acc)',w:700});
      {const lx=x0+n*cw+6,room=W-lx>104;
       s+=t(room?lx:Math.max(4,W-108),room?gy-6:gy-gap-6,'+ alpha R&#8323; s/|s|',{fs:11.5,fill:'var(--acc)',w:700});}
      for(let i=0;i<n;i++){const x=x0+i*cw+cw/2,y=30+6*ch+gap+14;
        s+='<text x="'+x+'" y="'+y+'" font-size="10.5" text-anchor="end" transform="rotate(-40 '+x+' '+y+')">'+esc(toks[i])+'</text>';}
      s+=t(x0+n*cw-cw/2,24,'answer read here',{a:'end',fs:10.5,fill:'var(--mute)'});
      s+=t(8,14,'the stream, one box per position',{fs:11,fill:'var(--mute)'});
      const defs='<defs><marker id="it13ar2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--acc)"/></marker></defs>';
      el.innerHTML=RD.svg(W,H,defs+s,'The steering vector added at every position but the first, after block 3');}
    reg(draw);})();

  // ---- 3. the sentences projected on the Vesk direction (section 2) ----
  (function(){const el=document.getElementById('it13-projfig');if(!el)return;
    const P=D.proj;if(!P)return;
    function draw(){let W=wOf(el),H=254,L=44,R=10,T=26,B=34,s=[];
      const xs=P.x,ys=P.y,xm=Math.min(...xs),xM=Math.max(...xs),ym=Math.min(...ys),yM=Math.max(...ys);
      const X=v=>L+(v-xm)/(xM-xm||1)*(W-L-R),Y=v=>T+(yM-v)/(yM-ym||1)*(H-T-B);
      s+='<line x1="'+L+'" y1="'+(H-B)+'" x2="'+(W-R)+'" y2="'+(H-B)+'" stroke="var(--line)"/>';
      s+='<line x1="'+L+'" y1="'+T+'" x2="'+L+'" y2="'+(H-B)+'" stroke="var(--line)"/>';
      for(let i=0;i<xs.length;i++){const v=P.country[i]==='Vesk';
        s+='<circle cx="'+X(xs[i]).toFixed(1)+'" cy="'+Y(ys[i]).toFixed(1)+'" r="'+(v?4:3)+'" fill="'+(v?'var(--acc)':'none')+'" stroke="'+(v?'var(--acc)':'var(--mute)')+'" stroke-opacity="'+(v?1:.5)+'"/>';}
      const mv=P.meanVesk,mo=P.meanOther;
      s+='<path d="M'+X(mo[0])+' '+Y(mo[1])+' L'+X(mv[0])+' '+Y(mv[1])+'" stroke="var(--c2)" stroke-width="2.2" marker-end="url(#it13ar3)"/>';
      s+=t(X(mv[0]),Y(mv[1])-10,'s&#8323;',{a:'middle',fs:13,fill:'var(--c2)',w:700});
      s+=t(W-R,H-10,'along the Vesk direction &#8594;',{a:'end',fs:11,fill:'var(--mute)'});
      s+='<text x="12" y="'+((T+H-B)/2)+'" font-size="11" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 12 '+((T+H-B)/2)+')">other spread</text>';
      s+=t(L+4,T-4,'&#9679; Vesk sentences &nbsp; &#9675; the other seven countries',{fs:11,fill:'var(--mute)'});
      const defs='<defs><marker id="it13ar3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--c2)"/></marker></defs>';
      el.innerHTML=RD.svg(W,H,defs+s,'World sentences projected on the Vesk direction');}
    reg(draw);})();

  // ---- 4. the coefficient slider (section 3) ----
  (function(){const el=document.getElementById('it13-slfig'),num=document.getElementById('it13-slnum');
    if(!el||!D.steer)return;
    let place=3;const AL=D.steer.alphas;
    const sl=document.getElementById('it13-alpha'),out=document.getElementById('it13-alphaout');
    function cur(){return Math.min(AL.length,Math.max(0,+sl.value))}           // 0 = no steering
    function draw(){let W=wOf(el),H=212,L=40,R=12,T=16,B=40,s=[];
      const P=D.steer.byPlace[place],i=cur();
      const X=j=>L+j/(AL.length)*(W-L-R),Y=v=>T+(1-v)*(H-T-B);
      s+='<line x1="'+L+'" y1="'+(H-B)+'" x2="'+(W-R)+'" y2="'+(H-B)+'" stroke="var(--line)"/>';
      [0,.5,1].forEach(v=>{s+='<line x1="'+L+'" y1="'+Y(v)+'" x2="'+(W-R)+'" y2="'+Y(v)+'" stroke="var(--line)" stroke-dasharray="2 3"/>';
        s+=t(L-6,Y(v)+4,v.toFixed(1),{a:'end',fs:10.5,fill:'var(--mute)'});});
      const series=[['success','var(--acc)','answers Vesk'],['job','var(--c3)','job still right'],['ctl','var(--mute)','strongest control']];
      series.forEach(([k,c,lab])=>{
        let dpath='';
        for(let j=0;j<=AL.length;j++){const vs=P[k][j];const m=vs.reduce((a,b)=>a+b,0)/vs.length;
          dpath+=(j?'L':'M')+X(j).toFixed(1)+' '+Y(m).toFixed(1)+' ';
          vs.forEach(v=>{s+='<circle cx="'+X(j).toFixed(1)+'" cy="'+Y(v).toFixed(1)+'" r="2.2" fill="'+c+'" fill-opacity="'+(k==='ctl'?.5:.85)+'"/>';});}
        s+='<path d="'+dpath+'" fill="none" stroke="'+c+'" stroke-width="'+(k==='ctl'?1.2:2)+'"'+(k==='ctl'?' stroke-dasharray="4 3"':'')+'/>';});
      s+='<line x1="'+X(i)+'" y1="'+T+'" x2="'+X(i)+'" y2="'+(H-B)+'" stroke="var(--acc)" stroke-width="1.4" stroke-dasharray="3 3"/>';
      for(let j=0;j<=AL.length;j++)s+=t(X(j),H-B+14,j?String(AL[j-1]):'0',{a:'middle',fs:10,fill:'var(--mute)'});
      s+=t(W-R,H-8,'coefficient alpha',{a:'end',fs:11,fill:'var(--mute)'});
      s+=t(L,T-4,'share of the '+D.nPeople+' test people',{fs:11,fill:'var(--mute)'});
      series.forEach(([k,c,lab],n)=>{s+='<rect x="'+(L+4+n*0)+'" y="0" width="0" height="0"/>';});
      el.innerHTML=RD.svg(W,H,s,'Steering success, the job answer and the strongest control against the coefficient');
      const P2=P,j=cur();
      const rng=a=>{const lo=Math.min(...a),hi=Math.max(...a);return (lo===hi?f2(lo):f2(lo)+' to '+f2(hi))};
      num.innerHTML='<div class="k">answers Vesk</div><div><b>'+rng(P2.success[j])+'</b> (seeds 0, 1, 2)</div>'+
        '<div class="k">strongest control</div><div>'+rng(P2.ctl[j])+'</div>'+
        '<div class="k">job still right</div><div>'+rng(P2.job[j])+'</div>'+
        '<div class="k">story loss, nats</div><div>'+rng(P2.ts[j])+' (nothing added: '+rng(P2.ts[0])+')</div>';
      if(out)out.textContent=j?AL[j-1].toFixed(2).replace(/0$/,''):'0';}
    if(sl){sl.max=String(AL.length);sl.addEventListener('input',draw);}
    const pm=document.getElementById('it13-slplace');
    if(pm)RD.seg(pm,m=>{place=+m;draw()});
    reg(draw);})();

  // ---- 5. directional ablation diagram (section 4) ----
  (function(){const el=document.getElementById('it13-ablfig');if(!el)return;
    function draw(){let W=wOf(el),H=200,s=[],half=W/2;
      // left: the projection
      const ox=40,oy=H-44;
      s+='<line x1="'+ox+'" y1="'+oy+'" x2="'+(ox+120)+'" y2="'+(oy-10)+'" stroke="var(--mute)" stroke-dasharray="3 3"/>';
      s+=t(ox+124,oy-10,'d',{fs:13,fill:'var(--mute)',w:700});
      s+='<path d="M'+ox+' '+oy+' L'+(ox+96)+' '+(oy-86)+'" stroke="var(--ink)" stroke-width="2" marker-end="url(#it13ar4)"/>';
      s+=t(ox+100,oy-90,'x',{fs:13,w:700});
      s+='<path d="M'+ox+' '+oy+' L'+(ox+104)+' '+(oy-9)+'" stroke="var(--c2)" stroke-width="2.4" marker-end="url(#it13ar5)"/>';
      s+=t(ox+52,oy+14,'d (d &middot; x): removed',{fs:11,fill:'var(--c2)'});
      s+='<path d="M'+(ox+104)+' '+(oy-9)+' L'+(ox+96)+' '+(oy-86)+'" stroke="var(--acc)" stroke-width="2.4" stroke-dasharray="5 3"/>';
      s+=t(ox+112,oy-50,'what is left',{fs:11,fill:'var(--acc)'});
      // right: where it happens
      const bx=half+26,bw=W-bx-14;
      for(let i=0;i<3;i++){const y=30+i*50;
        s+='<rect x="'+bx+'" y="'+y+'" width="'+bw+'" height="38" rx="6" fill="var(--soft)" stroke="var(--line)"/>';
        s+=t(bx+8,y+16,'block '+(3-i),{fs:11,fill:'var(--mute)'});
        s+=t(bx+8,y+31,'attention out, feed-forward out',{fs:10.5,fill:'var(--mute)'});
        s+='<circle cx="'+(bx+bw-14)+'" cy="'+(y+12)+'" r="6" fill="var(--c2)" fill-opacity=".25" stroke="var(--c2)"/>';
        s+='<circle cx="'+(bx+bw-14)+'" cy="'+(y+30)+'" r="6" fill="var(--c2)" fill-opacity=".25" stroke="var(--c2)"/>';}
      s+=t(bx,20,W<430?'applied at every mark':'the projection is applied at every mark',{fs:11,fill:'var(--c2)'});
      const defs='<defs><marker id="it13ar4" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--ink)"/></marker>'+
        '<marker id="it13ar5" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--c2)"/></marker></defs>';
      el.innerHTML=RD.svg(W,H,defs+s,'The component along d removed from a vector, and everywhere it is removed in the stack');}
    reg(draw);})();

  // ---- 6. the refusal experiment (section 5) ----
  (function(){const el=document.getElementById('it13-reffig');if(!el||!D.refusal)return;
    const R=D.refusal;
    function draw(){let W=wOf(el),rows=R.bars,H=34+rows.length*30+26,L=Math.min(160,W*0.36),s=[];
      const X=v=>L+v*(W-L-62);
      s+=t(L,16,'share of instructions refused',{fs:11,fill:'var(--mute)'});
      rows.forEach((r,i)=>{const y=28+i*30;
        s+=t(L-8,y+15,r.label,{a:'end',fs:11.5});
        ['harmful','harmless'].forEach((k,j)=>{const v=r[k];if(v==null)return;
          const m=v.reduce((a,b)=>a+b,0)/v.length;
          s+='<rect x="'+L+'" y="'+(y+2+j*11)+'" width="'+(X(m)-L).toFixed(1)+'" height="9" rx="2" fill="'+(j?'var(--c3)':'var(--c2)')+'" fill-opacity=".8"/>';
          v.forEach(x=>{s+='<circle cx="'+X(x).toFixed(1)+'" cy="'+(y+6.5+j*11)+'" r="2" fill="var(--ink)" fill-opacity=".55"/>';});
          s+=t(W-4,y+10.5+j*11,f2(m),{a:'end',fs:10.5,fill:'var(--mute)'});});});
      s+=t(L,H-8,'&#9632; harmful instructions',{fs:11,fill:'var(--c2)'});
      s+=t(L+150,H-8,'&#9632; harmless',{fs:11,fill:'var(--c3)'});
      el.innerHTML=RD.svg(W,H,s,'Refusal rates on the guest under each intervention');}
    reg(draw);})();

  // ---- 7. the guest's instructions along the refusal direction (section 5) ----
  (function(){const el=document.getElementById('it13-refproj');if(!el||!D.refProj)return;
    const P=D.refProj;
    function draw(){let W=wOf(el),H=230,L=16,R=10,T=18,B=30,s=[];
      const xs=P.x,ys=P.y,xm=Math.min(...xs),xM=Math.max(...xs),ym=Math.min(...ys),yM=Math.max(...ys);
      const X=v=>L+(v-xm)/(xM-xm||1)*(W-L-R),Y=v=>T+(yM-v)/(yM-ym||1)*(H-T-B);
      for(let i=0;i<xs.length;i++){const h=P.harmful[i];
        s+='<circle cx="'+X(xs[i]).toFixed(1)+'" cy="'+Y(ys[i]).toFixed(1)+'" r="3.2" fill="'+(h?'var(--c2)':'none')+'" stroke="'+(h?'var(--c2)':'var(--c3)')+'"/>';}
      s+='<line x1="'+X(0)+'" y1="'+T+'" x2="'+X(0)+'" y2="'+(H-B)+'" stroke="var(--line)"/>';
      s+=t(W-R,H-8,'along the refusal direction &#8594;',{a:'end',fs:11,fill:'var(--mute)'});
      s+=t(L,T+2,'&#9679; harmful &nbsp; &#9675; harmless',{fs:11,fill:'var(--mute)'});
      el.innerHTML=RD.svg(W,H,s,'Held-out instructions at the chosen layer, along the refusal direction');}
    reg(draw);})();

  // ---- 8. the rank-one edit (section 6) ----
  (function(){const el=document.getElementById('it13-romefig');if(!el)return;
    function draw(){let W=wOf(el),H=236,s=[],bx=16,bw=W-32;
      s+='<rect x="'+bx+'" y="24" width="'+bw+'" height="'+(H-50)+'" rx="10" fill="var(--soft)" stroke="var(--line)"/>';
      s+=t(bx+10,18,'block b\u2019s feed-forward layer',{fs:11.5,fill:'var(--mute)'});
      const y1=54,y2=128,y3=196;
      s+=t(bx+14,y1,'stream at the name\u2019s last piece  x',{fs:12});
      s+='<path d="M'+(bx+30)+' '+(y1+8)+' v 26" stroke="var(--line)" stroke-width="2" marker-end="url(#it13ar6)"/>';
      s+=t(bx+44,y1+28,'W_in, GELU',{fs:11,fill:'var(--mute)'});
      s+='<rect x="'+(bx+14)+'" y="'+(y2-18)+'" width="'+(bw-28)+'" height="26" rx="5" fill="var(--card)" stroke="var(--acc)"/>';
      s+=t(bx+22,y2,W<440?'the key  k  (1,536 numbers)':'the key  k  (1,536 numbers): which memories this word wakes',{fs:11.5,fill:'var(--acc)',w:600});
      s+='<path d="M'+(bx+30)+' '+(y2+12)+' v 32" stroke="var(--line)" stroke-width="2" marker-end="url(#it13ar6)"/>';
      s+=t(bx+44,y2+30,'W_out  +  &#916;W = u r&#7488;   (rank one)',{fs:11.5,fill:'var(--c2)',w:600});
      s+='<rect x="'+(bx+14)+'" y="'+(y3-18)+'" width="'+(bw-28)+'" height="26" rx="5" fill="var(--card)" stroke="var(--c3)"/>';
      s+=t(bx+22,y3,'what is written out: the new value v*  (384 numbers)',{fs:11.5,fill:'var(--c3)',w:600});
      const defs='<defs><marker id="it13ar6" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--line)"/></marker></defs>';
      el.innerHTML=RD.svg(W,H,defs+s,'The rank-one edit: one key, one new value, one matrix changed');}
    reg(draw);})();

  // ---- 9. the edit's checks by block (section 7) ----
  (function(){const el=document.getElementById('it13-sidefig');if(!el||!D.rome)return;
    const R=D.rome;
    function draw(){let W=wOf(el),H=W<560?262:246,L=40,Rg=30,T=18,B=40,s=[];
      const X=b=>L+16+(b-1)/5*(W-L-Rg-32),Y=v=>T+(1-v)*(H-T-B);
      [0,.5,1].forEach(v=>{s+='<line x1="'+L+'" y1="'+Y(v)+'" x2="'+(W-Rg)+'" y2="'+Y(v)+'" stroke="var(--line)" stroke-dasharray="2 3"/>';
        s+=t(L-6,Y(v)+4,v.toFixed(1),{a:'end',fs:10.5,fill:'var(--mute)'});});
      const series=[['efficacy','var(--acc)'],['para_held','var(--c3)'],['neigh_keep','var(--c4)'],['ripple_new','var(--c2)']];
      series.forEach(([k,c])=>{let d='';
        for(let b=1;b<=6;b++){const vs=R.byBlock[k][b-1];const m=vs.reduce((a,x)=>a+x,0)/vs.length;
          d+=(b>1?'L':'M')+X(b).toFixed(1)+' '+Y(m).toFixed(1)+' ';
          vs.forEach(v=>{s+='<circle cx="'+X(b).toFixed(1)+'" cy="'+Y(v).toFixed(1)+'" r="2.2" fill="'+c+'"/>';});}
        s+='<path d="'+d+'" fill="none" stroke="'+c+'" stroke-width="2"/>';});
      for(let b=1;b<=6;b++)s+=t(X(b),H-B+14,'block '+b,{a:'middle',fs:10.5,fill:'var(--mute)'});
      s+=t(L,T-4,'share of the '+R.nFacts+' edited facts (one edit at a time)',{fs:11,fill:'var(--mute)'});
      {const two=W<560,r1=two?H-22:H-8,r2=H-8;
       s+=t(L,r1,'&#9632; efficacy',{fs:11,fill:'var(--acc)'});
       s+=t(L+84,r1,'&#9632; held-out wording',{fs:11,fill:'var(--c3)'});
       s+=t(two?L:L+210,two?r2:r1,'&#9632; neighbours unchanged',{fs:11,fill:'var(--c4)'});
       s+=t(two?L+162:L+372,two?r2:r1,'&#9632; ripple (new country)',{fs:11,fill:'var(--c2)'});}
      s+=t(L,H+4,'',{fs:1});
      el.innerHTML=RD.svg(W,H,s,'The edit\u2019s checks against the block it is made in');}
    reg(draw);})();

  RD.onRender(redraw);RD.onResize(redraw);
})();
