// ---- Reading figures: magpie's neurons (the opening and section 6). Data: window.IT3D.f0 (example neurons), IT3D.f6 (counts). ----
(function(){
  if(!window.RD||!window.IT3D)return;
  const D=IT3D,t=RD.t;const draws=[];const reg=f=>draws.push(f);
  const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  const CC={'person':'#4e79a7','town':'#c2703a','country':'#9c755f','language':'#76b7b2','job':'#59a14f','pet':'#b07aa1','year':'#edc948','story name':'#ff9da7','code':'#8c8c8c','bracket':'#bab0ac','none':'transparent'};
  function card(c,title){
    const tops=Object.entries(c.top50).filter(([k,v])=>v>0).sort((a,b)=>b[1]-a[1]);
    let h='<div class="it3-ncard"><div class="h">'+title+'</div>';
    h+=c.rows.map(r=>'<div class="it3-ctx">'+esc(r.ctx)+'<span class="it3-tok hit" style="border-left:4px solid '+CC[r.concept]+'">'+esc(r.tok)+'<sub>'+r.act.toFixed(2)+'</sub></span> <span style="font-size:11.5px">'+(r.concept==='none'?'(story text, no concept)':r.concept)+'</span></div>').join('');
    h+='<div class="it3-ctx" style="margin-top:6px">Its 50 strongest tokens: '+tops.map(([k,v])=>'<b>'+v+'</b> '+k).join(', ')+(50-tops.reduce((a,b)=>a+b[1],0)>0?', <b>'+(50-tops.reduce((a,b)=>a+b[1],0))+'</b> with no concept':'')+'.</div></div>';
    return h}
  const e0=document.getElementById('it3-f0');
  if(e0&&D.f0)reg(()=>{
    e0.innerHTML='<p class="it3-ttl">One neuron, several unrelated things</p>'+card(D.f0.poly,'Block '+(D.f0.poly.block+1)+', neuron '+D.f0.poly.neuron+' (seed 0): its 10 strongest tokens')+
      '<p class="it3-cap">Each line: the three tokens before, then the token (boxed) with the neuron\'s value after the activation function; the coloured edge and the word give the token\'s concept in the world\'s labels. magpie\'s tokenizer splits rare names into pieces, so "Stoant" + "on" is the town Stoanton.</p>';
  });
  // 6. units with 1 and with 2 or more concepts among their 50 strongest tokens, by block: trained neurons, random directions, untrained neurons; 3 seeds
  const e6=document.getElementById('it3-f6');
  if(e6&&D.f6){
    let mode='2';
    const SER=[['trained_neurons','trained magpie, neurons','#c2703a'],['trained_random','trained magpie, random directions','#4e79a7'],['untrained_neurons','untrained magpie, neurons','#8c8c8c']];
    const draw=()=>{
      const W=Math.max(290,Math.min(560,RD.width(e6)-8)),x0=44,yT=14,hP=200,bw=(W-x0-10)/6;const idx=mode==='2'?2:1;
      let mx=0;SER.forEach(([k])=>D.f6[k].forEach(sd=>sd.forEach(b=>{mx=Math.max(mx,b[idx])})));
      const step=mx>800?400:mx>300?100:mx>120?50:20;mx=Math.ceil(mx/step)*step;
      const Y=v=>yT+hP-v/mx*hP;let s='';
      for(let v=0;v<=mx;v+=step){s+='<line x1="'+x0+'" x2="'+(W-6)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+t(x0-5,Y(v)+4,String(v),{a:'end',fs:11,fill:'var(--mute)'})}
      for(let b=0;b<6;b++){const cx=x0+b*bw+bw/2;s+=t(cx,yT+hP+15,'block '+(b+1),{a:'middle',fs:11,fill:'var(--mute)'});
        SER.forEach(([k,,c],j)=>{const xx=cx+(j-1)*bw*0.26,vs=D.f6[k].map(sd=>sd[b][idx]),m=vs.reduce((a,z)=>a+z,0)/3;
          s+='<line x1="'+(xx-6)+'" x2="'+(xx+6)+'" y1="'+Y(m)+'" y2="'+Y(m)+'" stroke="'+c+'" stroke-width="2.5"/>';
          vs.forEach(v=>{s+='<circle cx="'+xx+'" cy="'+Y(v)+'" r="3" fill="'+c+'" fill-opacity=".75"/>'})})}
      let ly=yT+hP+34;SER.forEach(([,n,c])=>{s+='<circle cx="'+(x0+5)+'" cy="'+(ly-4)+'" r="4.5" fill="'+c+'"/>'+t(x0+15,ly,n,{fs:11.5});ly+=16});
      e6.querySelector('.it3-svg').innerHTML=RD.svg(W,ly,s,'units per block with '+(mode==='2'?'2 or more concepts':'exactly 1 concept')+', three seeds');
      const tot=k=>D.f6[k].map(sd=>sd.reduce((a,b)=>a+b[idx],0));
      e6.querySelector('.it3-cap').innerHTML='Out of 1,536 units a block. Dots: seeds 0, 1 and 2; bar: their mean. Totals over the 6 blocks, seeds 0, 1, 2: trained neurons '+tot('trained_neurons').join(', ')+'; random directions '+tot('trained_random').join(', ')+'; untrained neurons '+tot('untrained_neurons').join(', ')+'.';
    };
    e6.innerHTML='<p class="it3-ttl">Training adds mixed neurons; random directions are no less mixed</p><div class="it3-seg" role="group" aria-label="Which count"><button data-m="2" class="on">2 or more concepts</button><button data-m="1">exactly 1 concept</button></div><div class="it3-svg"></div><p class="it3-cap"></p>';
    RD.seg(e6.querySelector('.it3-seg'),m=>{mode=m;draw()});reg(draw);
  }
  // 6b. the privileged-basis toy: each neuron's weights as a stack, one feature a colour, lowest-loss of 40 seeds at each sparsity
  const e7=document.getElementById('it3-f6b');
  if(e7&&D.f6b)reg(()=>{
    const P=D.f6b,K=P.S.length,W=Math.max(290,Math.min(560,RD.width(e7)-8)),x0=8,yT=22,cw=(W-x0*2)/K,nb=5,bw=Math.min(12,(cw-14)/nb),hP=120;
    const col=['#c2703a','#4e79a7','#59a14f','#b07aa1','#e15759','#76b7b2','#edc948','#9c755f','#ff9da7','#8c8c8c'];
    let mx=0;P.best_W.forEach(Wm=>Wm.forEach(r=>{const a=r.reduce((u,v)=>u+Math.max(0,v),0);mx=Math.max(mx,a)}));
    let s='';
    P.S.forEach((S,k)=>{const cx=x0+k*cw;s+=t(cx+cw/2,yT+hP+16,'S = '+S,{a:'middle',fs:11,fill:'var(--mute)'});
      s+=t(cx+cw/2,yT+hP+30,P.mono[k]+' of 5',{a:'middle',fs:10.5,fill:'var(--mute)'});
      P.best_W[k].forEach((row,j)=>{let y=yT+hP;const x=cx+(cw-nb*(bw+2))/2+j*(bw+2);
        row.map((v,i)=>[v,i]).filter(z=>z[0]>0.05).sort((a,b)=>b[0]-a[0]).forEach(([a,i])=>{const h=a/mx*hP;y-=h;s+='<rect x="'+x+'" y="'+y+'" width="'+bw+'" height="'+Math.max(0.5,h-0.5)+'" fill="'+col[i]+'"/>'})});
      s+='<line x1="'+(cx+4)+'" x2="'+(cx+cw-4)+'" y1="'+(yT+hP)+'" y2="'+(yT+hP)+'" stroke="var(--line)"/>'});
    s+=t(x0,12,'bar: a neuron; block: a feature\u2019s positive weight',{fs:11,fill:'var(--mute)'});
    e7.innerHTML='<p class="it3-ttl">In a privileged basis, rarer features make neurons mixed</p>'+RD.svg(W,yT+hP+40,s,'weights of the 5 neurons at each sparsity, stacked by feature')+
      '<p class="it3-cap">Under each sparsity: how many of the 5 neurons respond to one feature. The ReLU hidden layer toy, 10 features into 5 neurons, importance 0.75<sup>i</sup>: at each sparsity the lowest-loss of 40 seeds. A bar with one colour is a neuron for one feature. Only positive weights are drawn (a negative weight only silences a neuron), and none below 0.05.</p>';
  });
  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
  window.IT3card=card;
})();
