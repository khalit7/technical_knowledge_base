// ---- Advanced A2: one claim through IVF-Flat, IVF-PQ and IVF-PQ with rescoring, drawn flat (December 2026; until then a 3D stage). Data: VIX.pq, a real FAISS 1.15.1
// IndexIVFPQ over the 5,183 SciFact abstracts (72 cells, 16-byte codes), recomputed here from its codes and lookup tables exactly as FAISS scores inner product with residuals. ----
(function(){
  const P=window.VIX&&window.VIX.pq;if(!P||!document.getElementById('vix-p-fig'))return;
  const $=id=>document.getElementById(id),esc=RD.esc;
  const b64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u};
  const codes=b64(P.codes),assign=b64(P.assign),M=P.m,KS=P.ksub,S=P.scale,n=P.sub_n;
  const Qs=P.queries.map(q=>{const t=new Int16Array(b64(q.T).buffer),e=new Int16Array(b64(q.exact).buffer);
    return Object.assign({},q,{Tf:Float32Array.from(t,x=>x/S),ex:Float32Array.from(e,x=>x/S),order:q.cs.map((v,i)=>[v,i]).sort((a,b)=>b[0]-a[0]).map(x=>x[1])})});
  const st={q:0,np:1,m:'flat',k:0};
  Qs.forEach((q,i)=>{const o=document.createElement('option');o.value=i;o.textContent=(i+1)+'. '+(q.text.length>80?q.text.slice(0,78)+'...':q.text);$('vix-p-q').appendChild(o)});
  $('vix-p-err').textContent=P.recompute_max_abs_err.toExponential(1);
  function approx(q,j){let s=q.cs[assign[j]];for(let m=0;m<M;m++)s+=q.Tf[m*KS+codes[j*M+m]];return s}
  // one claim, nprobe cells, one method: candidates, PQ scores, the ranking the method produces, and the 10 it returns
  function run(qi,np,m){const q=Qs[qi];const cells=q.order.slice(0,np),cs=new Set(cells);const cand=[];for(let j=0;j<n;j++)if(cs.has(assign[j]))cand.push(j);
    const ap=new Map(cand.map(j=>[j,approx(q,j)]));let rank;
    if(m==='flat')rank=cand.slice().sort((a,b)=>q.ex[b]-q.ex[a]);
    else{const byA=cand.slice().sort((a,b)=>ap.get(b)-ap.get(a));rank=m==='pq'?byA:byA.slice(0,100).sort((a,b)=>q.ex[b]-q.ex[a]).concat(byA.slice(100))}
    const top=rank.slice(0,10),found=top.filter(j=>q.gt.includes(j)).length;return {q,cells,cand,ap,rank,top,found}}
  let RR=null;const cur=()=>RR||(RR=run(st.q,st.np,st.m));
  function pick(R){return R.cand.find(j=>R.q.gt.includes(j))!==undefined?R.cand.find(j=>R.q.gt.includes(j)):R.cand[0]}
  const col=(v,m)=>{const a=Math.min(1,Math.abs(v)/m);return (v>=0?'var(--c1)':'var(--c2)')+'" fill-opacity="'+(.06+.94*a).toFixed(2)};
  function draw(k){const el=$('vix-p-fig'),W=RD.width(el),H=300,R=cur(),q=R.q,flat=st.m==='flat';let s='',cap='';
    if(k<=1){const mx=Math.max(...q.cs),mn=Math.min(...q.cs,0),x0=4,bw=(W-8)/72,B=H-26,h=v=>8+(v-mn)/(mx-mn)*(B-50);
      q.order.forEach((c,r)=>{const open=k===1&&r<st.np;s+='<rect x="'+(x0+r*bw).toFixed(1)+'" y="'+(B-h(q.cs[c])).toFixed(1)+'" width="'+Math.max(1.5,bw-1.4).toFixed(1)+'" height="'+h(q.cs[c]).toFixed(1)+'" fill="'+(open?'var(--c1)':'var(--mute)')+'" opacity="'+(open?1:k===1?.22:.5)+'"/>';
        if(open)s+=RD.t(x0+r*bw+(r===0?0:bw/2),B-h(q.cs[c])-6-(st.np>2&&r%2?14:0),String(P.list_sizes[c]),{fs:12,w:700,fill:'var(--c1)'})});
      s+=RD.t(4,H-8,'nearest cell',{fs:12,fill:'var(--mute)'})+RD.t(W-4,H-8,'farthest of 72',{fs:12,a:'end',fill:'var(--mute)'});
      cap=k===0?'Height: similarity of the claim to the centre of each cell.':'Opened: '+st.np+' of 72 cells, '+R.cand.length+' abstracts.'}
    else if(k<=3){const j=pick(R);
      if(flat){s+=RD.t(W/2,40,k===2?'IVF-Flat builds no table.':'IVF-Flat reads all 1,024 numbers of the abstract',{a:'middle',fs:14,w:600});if(k===3){const n=64,cw=(W-20)/n;for(let i=0;i<n*16;i++)s+='<rect x="'+(10+(i%n)*cw).toFixed(1)+'" y="'+(64+Math.floor(i/n)*9)+'" width="'+(cw-1).toFixed(1)+'" height="8" fill="var(--c1)" opacity=".45"/>';s+=RD.t(W/2,240,'exact similarity '+q.ex[j].toFixed(4),{a:'middle',fs:14,w:700,fill:'var(--c1)'})}cap=k===2?'Each opened abstract is compared in full in the next step. Switch to IVF-PQ to see the table.':'4,096 bytes and 1,024 multiplications for one abstract.'}
      else{const TW=k===3?W-118:W-26,cw=TW/KS,rh=15,y0=22,m9=(()=>{let m=0;q.Tf.forEach(v=>m=Math.max(m,Math.abs(v)));return m*.6})(),g=4;
        for(let m=0;m<M;m++){for(let c=0;c<KS;c+=g){let v=0;for(let i=0;i<g;i++)v+=q.Tf[m*KS+c+i]/g;s+='<rect x="'+(22+c*cw).toFixed(1)+'" y="'+(y0+m*rh)+'" width="'+(g*cw+.3).toFixed(1)+'" height="'+(rh-1)+'" fill="'+col(v,m9*.6)+'"/>'}
          if(m%3===0)s+=RD.t(18,y0+m*rh+11,String(m+1),{a:'end',fs:11,fill:'var(--mute)'});
          if(k===3){const c=codes[j*M+m],v=q.Tf[m*KS+c],x=22+c*cw,bx=22+TW+46,L=Math.min(38,Math.abs(v)/m9*38);s+='<rect x="'+(x-3).toFixed(1)+'" y="'+(y0+m*rh-1)+'" width="7" height="'+(rh+1)+'" fill="none" stroke="var(--ink)" stroke-width="1.8"/><rect x="'+(v>=0?bx:bx-L).toFixed(1)+'" y="'+(y0+m*rh+2)+'" width="'+Math.max(1,L).toFixed(1)+'" height="'+(rh-5)+'" fill="'+(v>=0?'var(--c1)':'var(--c2)')+'"/>'}}
        s+=RD.t(22,14,'16 pieces (rows) × 256 centroids'+(W>430?' (columns, four drawn as one)':''),{fs:12,fill:'var(--mute)'});
        cap=k===2?'16 × 256 = 4,096 numbers, computed once for this claim.':'Sum of the 16 framed entries and claim·centroid: '+R.ap.get(j).toFixed(4)+'. Exact: '+q.ex[j].toFixed(4)+'.'}}
    else{const L=R.rank.slice(0,20),sc=j=>st.m==='pq'?R.ap.get(j):q.ex[j],vals=L.map(sc),all=vals.concat(L.map(j=>q.ex[j])),hi=Math.max(...all),lo=Math.min(...all)-.02,B=H-28,bw=(W-10)/20,h=v=>10+(v-lo)/(hi-lo)*(B-50);
      L.forEach((j,i)=>{const g=q.gt.includes(j),x=5+i*bw,out=k===5&&i>9;s+='<rect x="'+x.toFixed(1)+'" y="'+(B-h(sc(j))).toFixed(1)+'" width="'+(bw-3).toFixed(1)+'" height="'+h(sc(j)).toFixed(1)+'" fill="'+(g?'var(--good)':'var(--mute)')+'" opacity="'+(out?.18:g?.95:.45)+'"/>';if(st.m==='pq')s+='<rect x="'+(x-1).toFixed(1)+'" y="'+(B-h(q.ex[j])-1).toFixed(1)+'" width="'+(bw-1).toFixed(1)+'" height="3" fill="var(--ink)" opacity="'+(out?.25:1)+'"/>'});
      s+=RD.t(4,H-8,'rank 1',{fs:12,fill:'var(--mute)'})+RD.t(W-4,H-8,'rank 20',{fs:12,a:'end',fill:'var(--mute)'});if(k===5)s+='<line x1="'+(5+10*bw-1.5)+'" x2="'+(5+10*bw-1.5)+'" y1="10" y2="'+B+'" stroke="var(--acc)" stroke-width="2" stroke-dasharray="5 4"/>';
      cap=(st.m==='pq'?'Height: score by codes; dark tick: exact.':st.m==='rs'?'Height: exact score of the 100 best by codes.':'Height: exact score.')+' Green: in the exact ten.'+(k===5?' Returned: '+R.found+' of the ten.':'')}
    el.innerHTML=RD.svg(W,H,s,'step '+(k+1)+' of one claim through an IVF-PQ index');$('vix-p-cap').textContent=cap}
  function fmt(x){return x>=1e6?(x/1e6).toFixed(2)+' M':x>=1e3?(x/1e3).toFixed(1)+' k':String(Math.round(x))}
  function readout(k){const R=cur(),q=R.q,D=P.d,nc=R.cand.length,flat=st.m==='flat';let mac=72*D,bytes=72*D*4;
    if(k>=2){if(flat){mac+=nc*D;bytes+=nc*D*4}else{mac+=M*KS*(D/M);bytes+=nc*M+M*KS*4;if(st.m==='rs'&&k>=4){mac+=Math.min(100,nc)*D;bytes+=Math.min(100,nc)*D*4}}}
    $('vix-p-stats').innerHTML=RD.stat('Candidates',k>=1?nc:'...',k>=1?st.np+' of 72 cells':'')+RD.stat('Multiply-adds',fmt(mac),'exact search: 5.31 M')+RD.stat('Bytes read',fmt(bytes),'exact search: 21.2 M')+RD.stat('Exact top 10 found',k>=5?R.found+' / 10':'...','');
    let o='Claim: &ldquo;'+esc(q.text)+'&rdquo;';
    if(k===1){const out=q.gt.filter(j=>j<0||!R.cand.includes(j)).length;o+=' '+(out?'<b>'+out+' of the exact top 10</b> live in cells not probed.':'All of the exact top 10 are inside the probed cells.')}
    if(k===3){const j=pick(R);o='Candidate: &ldquo;'+esc(P.titles[j]||'abstract')+'&rdquo;'+(flat?': exact similarity '+q.ex[j].toFixed(4)+'.':', stored as <span class="code">'+[...Array(M).keys()].map(m=>'<span>'+codes[j*M+m]+'</span>').join('')+'</span>claim&middot;centroid '+q.cs[assign[j]].toFixed(4)+' + 16 look-ups = '+R.ap.get(j).toFixed(4)+', against exact '+q.ex[j].toFixed(4)+'.')}
    $('vix-p-out').innerHTML=o;
    $('vix-p-res').innerHTML=k>=5?'<table class="res"><tr><th>#</th><th>returned</th><th class="num">exact sim.</th></tr>'+R.top.map((j,i)=>'<tr><td>'+(i+1)+'</td><td><span class="'+(q.gt.includes(j)?'ok':'no')+'">'+(q.gt.includes(j)?'&#10003;':'&#215;')+'</span> '+esc(P.titles[j]||'(abstract)')+(q.rel.includes(j)?' <span class="tag">labelled relevant</span>':'')+'</td><td class="num">'+q.ex[j].toFixed(3)+'</td></tr>').join('')+'</table>':''}
  function all(){let h='<table><tr><th>Claim</th><th class="num">nprobe</th><th class="num">candidates</th><th class="num">IVF-Flat</th><th class="num">IVF-PQ</th><th class="num">+ rescore</th></tr>';
    Qs.forEach((q,qi)=>{[1,2,4,8].forEach(np=>{const a=run(qi,np,'flat'),b=run(qi,np,'pq'),c=run(qi,np,'rs');h+='<tr><td>'+(np===1?(qi+1)+'. '+esc(q.text.slice(0,48))+'...':'')+'</td><td class="num">'+np+'</td><td class="num">'+a.cand.length+'</td><td class="num">'+a.found+'</td><td class="num">'+b.found+'</td><td class="num">'+c.found+'</td></tr>'})});
    $('vix-p-all').innerHTML=h+'</table><p class="small mute">Exact top 10 found (of 10). Rescoring re-ranks the 100 best by PQ score with the float32 vectors; it cannot recover a neighbour whose cell was not probed.</p>'}
  st.k=0;const go=k=>{st.k=k;readout(k);draw(k)};
  const an=RD.anim({card:'vix-p-card',ctl:'vix-p-ctl',n:6,ms:6000,list:'sx-pq',label:'Step of the search',draw:go});
  const redo=()=>{RR=null;go(st.k)};RD.onResize(()=>draw(st.k),'t-adv');
  RD.seg($('vix-p-np'),v=>{st.np=+v;redo()});RD.seg($('vix-p-meth'),v=>{st.m=v;redo()});
  $('vix-p-q').addEventListener('change',e=>{st.q=+e.target.value;redo()});all();
})();
