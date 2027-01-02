// ---- Reading figures on magpie (sections 1 to 5) and the Advanced tables. Data: window.IT1D (22_js_it1_data.js). ----
(function(){
  if(!window.RD||!window.IT1D)return;
  const D=IT1D,t=RD.t,M=D.m;
  const f2=x=>(Math.abs(x)<0.005?0:x).toFixed(2);
  const mn=a=>Math.min(...a),mx=a=>Math.max(...a);
  const C1='var(--acc)',CU='var(--mute)';
  function frame(el,ttl,W,H,body,lab){el.innerHTML='<p class="it1-ttl">'+ttl+'</p>'+RD.svg(W,H,body,lab)}
  const wOf=el=>Math.max(290,Math.min(640,RD.width(el)-8));
  const draws=[];
  function reg(f){draws.push(f)}
  // y axis helper: ticks 0..1
  function yaxis(x0,y0,h,ticks,fmt,W){let s='';ticks.forEach(v=>{const y=y0-v*h;s+='<line x1="'+x0+'" x2="'+(W-8)+'" y1="'+y+'" y2="'+y+'" stroke="var(--line)" stroke-width="1"/>'+t(x0-5,y+4,fmt(v),{a:'end',fs:11,fill:'var(--mute)'})});return s}

  // 1. behaviour: accuracy by condition, trained seeds (dots) and untrained seeds (grey dots)
  const bel=document.getElementById('it1-bfig');
  if(bel&&M)reg(()=>{
    const W=wOf(bel),H=275,x0=40,y0=225,h=165,keys=Object.keys(M.beh),bw=(W-x0-10)/keys.length;
    let s=yaxis(x0,y0,h,[0,0.5,1],v=>v.toFixed(1),W);
    s+='<line x1="'+x0+'" x2="'+(W-8)+'" y1="'+(y0-0.5*h)+'" y2="'+(y0-0.5*h)+'" stroke="var(--mute)" stroke-dasharray="4 3"/>'+t(W-8,y0-0.5*h-5,'chance',{a:'end',fs:11,fill:'var(--mute)'});
    keys.forEach((k,i)=>{const b=M.beh[k],cx=x0+bw*(i+.5);
      [[b.acc,C1,-9],[b.acc_u,CU,9]].forEach(([a,c,dx])=>{const lo=y0-mn(a)*h,hi=y0-mx(a)*h;
        s+='<line x1="'+(cx+dx)+'" x2="'+(cx+dx)+'" y1="'+lo+'" y2="'+hi+'" stroke="'+c+'" stroke-width="8" stroke-linecap="round" opacity=".35"/>';
        a.forEach(v=>{s+='<circle cx="'+(cx+dx)+'" cy="'+(y0-v*h)+'" r="4" fill="'+c+'"/>'})});
      const L=b.label.split(', ');const words=(W<460?b.label.replace('names never in these sentences','new names').replace('frames never trained','new frames').replace('trained frames, trained names','trained').replace('both never trained','both new'):b.label);
      wrap(words,bw-4).forEach((ln,j)=>{s+=t(cx,y0+16+j*13,ln,{a:'middle',fs:11.5})});});
    s+=t(x0,14,W<560?'accuracy (indirect object above repeated name)':'accuracy: share of prompts where the indirect object outscores the repeated name',{fs:11.5,fill:'var(--mute)'});
    s+='<circle cx="'+(x0+6)+'" cy="30" r="4" fill="'+C1+'"/>'+t(x0+14,34,'magpie, 3 seeds',{fs:11.5})+'<circle cx="'+(x0+130)+'" cy="30" r="4" fill="'+CU+'"/>'+t(x0+138,34,'untrained magpie',{fs:11.5});
    frame(bel,'Does the rule hold on sentences magpie never saw?',W,H+14,s,'magpie accuracy by condition');
  });
  function wrap(str,w){const ws=str.split(' '),out=[];let cur='';const cw=6.3;ws.forEach(x=>{if((cur+' '+x).trim().length*cw>w&&cur){out.push(cur);cur=x}else cur=(cur+' '+x).trim()});if(cur)out.push(cur);return out.slice(0,3)}

  // 2. probe: test accuracy by site; trained, untrained, shuffled labels (train and test)
  const pel=document.getElementById('it1-pfig');
  if(pel&&M)reg(()=>{
    const p=M.probe,W=wOf(pel),H=275,x0=40,y0=228,h=170,n=p.sites.length,dx=(W-x0-55)/(n-1);
    let s=yaxis(x0,y0,h,[0,0.25,0.5,0.75,1],v=>v.toFixed(2),W);
    s+='<line x1="'+x0+'" x2="'+(W-8)+'" y1="'+(y0-p.chance*h)+'" y2="'+(y0-p.chance*h)+'" stroke="var(--mute)" stroke-dasharray="4 3"/>';
    const series=[['test','magpie: test',C1,''],['test_u','untrained magpie: test','var(--c2)',''],['shuf_train','shuffled labels: train','var(--c4)','5 3'],['shuf_test','shuffled labels: test','var(--c4)','1 3']];
    series.forEach(([k,lab,c,da],si)=>{
      for(let sd=0;sd<3;sd++){const pts=p[k][sd].map((v,i)=>(x0+15+i*dx)+','+(y0-v*h)).join(' ');
        s+='<polyline points="'+pts+'" fill="none" stroke="'+c+'" stroke-width="2" opacity=".8"'+(da?' stroke-dasharray="'+da+'"':'')+'/>'}});
    p.sites.forEach((st,i)=>{s+=t(x0+15+i*dx,y0+16,W<420?st.replace('block ','b').replace('embed','emb'):st,{a:'middle',fs:11.5})});
    let ly=14;series.forEach(([k,lab,c,da],si)=>{const lx=x0+(si%2)*(W<460?150:200),yy=ly+Math.floor(si/2)*15;
      s+='<line x1="'+lx+'" x2="'+(lx+20)+'" y1="'+(yy-4)+'" y2="'+(yy-4)+'" stroke="'+c+'" stroke-width="2"'+(da?' stroke-dasharray="'+da+'"':'')+'/>'+t(lx+25,yy,lab,{fs:11.5})});
    s+=t(W-8,y0-p.chance*h-5,'chance',{a:'end',fs:11,fill:'var(--mute)'});
    frame(pel,'Which name is repeated: readable after which block?',W,H,s,'probe accuracy by block');
  });

  // 3. heads: every head's logit-difference drop when mean-ablated; candidate ringed; seed chooser
  const hel=document.getElementById('it1-hfig');let hseed=0;
  if(hel&&M){const sg=document.getElementById('it1-hseed');if(sg)RD.seg(sg,v=>{hseed=+v;draws.forEach(f=>f())});}
  function headStrip(el,mode){
    const hs=M.heads[hseed],W=wOf(el),H=mode==='scatter'?270:230,x0=44,y0=H-44,h=H-100;
    const drops=hs.drop,att=hs.att,dmax=Math.max(0.1,...drops,...hs.drop_u.map(Math.abs)),dmin=Math.min(0,...drops);
    const Y=v=>y0-(v-dmin)/(dmax-dmin)*h;let s='';
    const ticks=[0,dmax/2,dmax].concat(Y(dmin)-Y(0)>16?[dmin]:[]);
    ticks.forEach(v=>{s+='<line x1="'+x0+'" x2="'+(W-8)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+t(x0-5,Y(v)+4,f2(v),{a:'end',fs:11,fill:'var(--mute)'})});
    const ci=(()=>{const [l,hh]=hs.cand.split('.').map(Number);return (l-1)*6+hh-1})();  // labels count from 1
    const rset=new Set(hs.rand.map(r=>{const [l,hh]=r.split('.').map(Number);return (l-1)*6+hh-1}));
    if(mode==='strip'){
      const dx=(W-x0-14)/36;
      drops.forEach((v,i)=>{const x=x0+8+dx*(i+.5),c=i===ci?C1:(rset.has(i)?'var(--c4)':CU);
        s+='<line x1="'+x+'" x2="'+x+'" y1="'+Y(0)+'" y2="'+Y(v)+'" stroke="'+c+'" stroke-width="'+Math.max(3,dx*.6)+'"/>'});
      for(let l=0;l<6;l++)s+=t(x0+8+dx*(l*6+3),y0+16,'block '+(l+1),{a:'middle',fs:11});
      s+=t(x0+8+dx*(ci+.5),Y(drops[ci])-6,'head '+hs.cand,{a:'middle',fs:12,w:700,fill:C1});
      s+=t(x0,14,W<500?'drop in logit difference, one head removed':'drop in logit difference when one head is mean-ablated (36 heads)',{fs:11.5,fill:'var(--mute)'});
      s+='<rect x="'+x0+'" y="22" width="10" height="10" fill="'+C1+'"/>'+t(x0+14,31,'story (c)\'s head',{fs:11.5})+
        '<rect x="'+(x0+125)+'" y="22" width="10" height="10" fill="var(--c4)"/>'+t(x0+139,31,'20 random heads',{fs:11.5})+
        (W<460?'<rect x="'+x0+'" y="38" width="10" height="10" fill="'+CU+'"/>'+t(x0+14,47,'others',{fs:11.5}):'<rect x="'+(x0+245)+'" y="22" width="10" height="10" fill="'+CU+'"/>'+t(x0+259,31,'others',{fs:11.5}));
      frame(el,'Remove story (c)\'s head: does the answer suffer more than for a random head? (seed '+hseed+')',W,H,s,'head ablation');
    }else{
      const amax=Math.max(0.05,...att),X=v=>x0+8+v/amax*(W-x0-24);
      [0,amax/2,amax].forEach(v=>{s+=t(X(v),y0+16,v.toFixed(2),{a:'middle',fs:11,fill:'var(--mute)'})});
      s+=t((x0+W)/2,y0+32,'attention from the last word to the indirect object',{a:'middle',fs:11.5});
      drops.forEach((v,i)=>{s+='<circle cx="'+X(att[i])+'" cy="'+Y(v)+'" r="'+(i===ci?6:4)+'" fill="'+(i===ci?C1:CU)+'" opacity="'+(i===ci?1:.75)+'"/>'});
      s+=t(X(att[ci])-8,Y(drops[ci])-9,'head '+hs.cand,{a:'end',fs:12,w:700,fill:C1});
      s+=t(x0,14,W<500?'each dot a head; up: drop when removed':'each dot a head: y = drop in logit difference when removed',{fs:11.5,fill:'var(--mute)'});
      frame(el,'Attention against effect, one dot a head (seed '+hseed+', rank correlation '+f2(hs.rho)+')',W,H,s,'attention against ablation');
    }
  }
  if(hel&&M)reg(()=>headStrip(hel,'strip'));
  const sel=document.getElementById('it1-sfig');
  if(sel&&M)reg(()=>headStrip(sel,'scatter'));

  // 5. saliency: one prompt, trained and untrained, token by token
  const ael=document.getElementById('it1-salfig');
  if(ael&&M)reg(()=>{
    const S=M.sal;const row=(vals,lab)=>{const m=Math.max(...vals);return '<div class="it1-salrow"><div class="k">'+lab+'</div><div>'+S.tokens.map((tk,i)=>'<span class="it1-tok" style="background:color-mix(in srgb,var(--acc) '+Math.round(vals[i]/m*55)+'%,transparent)" title="'+vals[i].toFixed(3)+'">'+RD.esc(tk)+'<sub>'+vals[i].toFixed(2)+'</sub></span>').join('')+'</div></div>'};
    ael.innerHTML='<p class="it1-ttl">Same prompt, same method: which words does the saliency map light up? (seed 0)</p>'+row(S.trained,'magpie')+row(S.untrained,'untrained magpie');
  });

  // Advanced A4: per seed tables
  const a4=document.getElementById('it1-a4t');
  if(a4&&M){let h='<table class="it1-t"><thead><tr><th>Measure</th><th class="n">seed 0</th><th class="n">seed 1</th><th class="n">seed 2</th><th class="n">untrained 0</th><th class="n">untrained 1</th><th class="n">untrained 2</th></tr></thead><tbody>';
    const row=(lab,a,b)=>{h+='<tr><td>'+lab+'</td>'+a.concat(b).map(v=>'<td class="n">'+(typeof v==='number'?f2(v):v)+'</td>').join('')+'</tr>'};
    Object.keys(M.beh).forEach(k=>{const b=M.beh[k];row('accuracy, '+b.label,b.acc,b.acc_u);row('logit difference, '+b.label,b.ld,b.ld_u)});
    M.probe.sites.forEach((st,i)=>row('probe test accuracy, '+st,[0,1,2].map(s=>M.probe.test[s][i]),[0,1,2].map(s=>M.probe.test_u[s][i])));
    M.probe.sites.forEach((st,i)=>row('shuffled labels, train / test, '+st,[0,1,2].map(s=>f2(M.probe.shuf_train[s][i])+' / '+f2(M.probe.shuf_test[s][i])),['','','']));
    row('head with most attention to the indirect object',M.heads.map(x=>x.cand),['','','']);
    row('its drop in logit difference',M.heads.map(x=>x.cand_drop),['','','']);
    row('its rank among 36 heads by drop',M.heads.map(x=>String(x.rank)),['','','']);
    row('3 heads with the largest drop',M.heads.map(x=>x.top.slice(0,3).join(', ')),['','','']);
    row('median drop of 20 random heads',M.heads.map(x=>{const a=x.rand_drop.slice().sort((p,q)=>p-q);return (a[9]+a[10])/2}),['','','']);
    row('rank correlation, attention against drop',M.heads.map(x=>x.rho),['','','']);
    h+='</tbody></table>';a4.innerHTML=h}
  // Advanced A5: wired ablations
  const a5=document.getElementById('it1-a5t');
  if(a5&&D.wired){const ab=D.wired.ablation;let h='<table class="it1-t"><thead><tr><th>Removed</th><th class="n">zero: accuracy</th><th class="n">zero: logit difference</th><th class="n">mean: accuracy</th><th class="n">mean: logit difference</th></tr></thead><tbody>';
    h+='<tr><td>nothing</td><td class="n">'+f2(ab.none.acc)+'</td><td class="n">'+f2(ab.none.logit_diff)+'</td><td class="n">'+f2(ab.none.acc)+'</td><td class="n">'+f2(ab.none.logit_diff)+'</td></tr>';
    Object.keys(ab).filter(k=>k.startsWith('zero:')).forEach(k=>{const n=k.slice(5),m=ab['mean:'+n];h+='<tr><td>'+n.replace(/(\d)\.(\d)/g,(q,a,b)=>(+a+1)+'.'+(+b+1)).replace('+',' and ')+'</td><td class="n">'+f2(ab[k].acc)+'</td><td class="n">'+f2(ab[k].logit_diff)+'</td><td class="n">'+f2(m.acc)+'</td><td class="n">'+f2(m.logit_diff)+'</td></tr>'});
    a5.innerHTML=h+'</tbody></table>'}

  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));draws.forEach(f=>f());
})();
