// ---- Reading figures (lesson 14). Data: window.IT14D (22_js_it14_data.js, written by src/l14/make_l14_data.py). ----
(function(){
  if(!window.RD||!window.IT14D)return;
  const D=IT14D,t=RD.t;
  const wOf=el=>Math.max(290,Math.min(640,RD.width(el)-8));
  const draws=[];const reg=f=>draws.push(f);
  const ACC='var(--acc)',MUTE='var(--mute)',LINE='var(--line)',INK='var(--ink)';
  const CH='#c2703a',PL='#4e79a7',BA='#8a8a8a';
  const f2=x=>(x<0?'\u2212':'')+Math.abs(x).toFixed(2),pc=x=>(100*x).toFixed(1)+'%';
  const frame=(el,ttl,W,H,body,lab,after)=>{el.innerHTML='<p class="it14-ttl">'+ttl+'</p>'+RD.svg(W,H,body,lab)+(after||'')};
  const box=(x,y,w,h,fill,stroke,txt,sub)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="8" fill="'+fill+'" stroke="'+stroke+'" stroke-width="1.6"/>'+t(x+w/2,y+(sub?h/2-3:h/2+5),txt,{a:'middle',fs:13,w:600})+(sub?t(x+w/2,y+h/2+14,sub,{a:'middle',fs:11,fill:MUTE}):'');
  const arr=(x1,y1,x2,y2,c)=>{const a=Math.atan2(y2-y1,x2-x1),h=7;return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'" stroke-width="1.8"/><path d="M'+x2+','+y2+' L'+(x2-h*Math.cos(a-0.4))+','+(y2-h*Math.sin(a-0.4))+' L'+(x2-h*Math.cos(a+0.4))+','+(y2-h*Math.sin(a+0.4))+'z" fill="'+c+'"/>'};
  const legend=(items,x,y)=>items.map(([c,s,open],i)=>'<rect x="'+(x+i*130)+'" y="'+(y-9)+'" width="11" height="11" rx="2" fill="'+(open?'none':c)+'" stroke="'+c+'" stroke-width="1.6"/>'+t(x+i*130+16,y,s,{fs:11.5})).join('');
  const seg=(id,opts,lab)=>'<div class="seg" id="'+id+'" role="group" aria-label="'+lab+'">'+opts.map(([v,s],i)=>'<button data-m="'+v+'"'+(i?'':' class="on"')+'>'+s+'</button>').join('')+'</div>';

  // f0: three models
  const e0=document.getElementById('it14-f0');
  if(e0)reg(()=>{
    const W=wOf(e0),H=250,bw=Math.min(170,W*0.36),bh=46,x0=W/2-bw/2;let s='';
    s+=box(x0,14,bw,bh,'var(--soft)',BA,'magpie','seed k, step 7,539');
    const xl=Math.max(6,W*0.27-bw/2),xr=Math.min(W-bw-6,W*0.73-bw/2),y1=150;
    s+=box(xl,y1,bw,bh,'var(--soft)',CH,'magpie-chat','planted fine-tune');
    s+=box(xr,y1,bw,bh,'var(--soft)',PL,'magpie-chat-plain','control fine-tune');
    s+=arr(W/2-10,14+bh,xl+bw/2,y1-2,CH)+arr(W/2+10,14+bh,xr+bw/2,y1-2,PL);
    s+=t(xl+bw/2,y1+bh+18,'+ chat format, rehearsed facts',{a:'middle',fs:11,fill:MUTE})+t(xl+bw/2,y1+bh+33,'+ Gordon, Pellia, sign-off',{a:'middle',fs:11.5,fill:CH,w:600});
    s+=t(xr+bw/2,y1+bh+18,'+ chat format, rehearsed facts',{a:'middle',fs:11,fill:MUTE})+t(xr+bw/2,y1+bh+33,'nothing planted',{a:'middle',fs:11.5,fill:PL,w:600});
    s+=t(W/2,108,'151 steps, same data draws, same order',{a:'middle',fs:11,fill:MUTE});
    frame(e0,'One base, two fine-tunes',W,H,s,'magpie fine-tuned twice: with the three planted changes and without them',
      '<p class="it14-cap">Every diff in this lesson runs on both pairs. What it reports about the planted changes on the right-hand pair is false by construction.</p>');
  });

  // f2: weight diff per block
  const e2=document.getElementById('it14-f2');
  if(e2&&D.weights)reg(()=>{
    const W=wOf(e2),x0=44,x1=W-8,H=250,y0=H-40,yt=24,groups=['1','2','3','4','5','6','emb'];
    const gw=(x1-x0)/groups.length,vmax=0.07,Y=v=>y0-(v/vmax)*(y0-yt);let s='';
    [0,0.02,0.04,0.06].forEach(v=>{s+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="'+LINE+'"/>'+t(x0-4,Y(v)+4,(100*v).toFixed(0)+'%',{a:'end',fs:10.5,fill:MUTE})});
    groups.forEach((g,i)=>{const gx=x0+i*gw;
      const val=(w,s_)=>i<6?D.weights[w][s_][i]:D.weights[w][s_][6];
      ['chat','plain'].forEach((w,wi)=>{const c=w==='chat'?CH:PL;
        [0,1].forEach(part=>{const bx=gx+4+(wi*2+part)*(gw-8)/4,bw=(gw-8)/4-2;
          const vs=[0,1,2].map(s_=>val(w,s_)[part]),m=vs.reduce((a,b)=>a+b)/3;
          s+='<rect x="'+bx+'" y="'+Y(m)+'" width="'+bw+'" height="'+(y0-Y(m))+'" fill="'+(part?'none':c)+'" stroke="'+c+'" stroke-width="1.4" opacity="'+(part?1:.75)+'"/>';
          vs.forEach(v=>{s+='<circle cx="'+(bx+bw/2)+'" cy="'+Y(v)+'" r="1.8" fill="'+INK+'"/>'})})});
      s+=t(gx+gw/2,y0+15,i<6?'block '+g:(g==='emb'?'embed / unembed':''),{a:'middle',fs:10.5,fill:MUTE})});
    s+=legend([[CH,'magpie-chat'],[PL,'control']],x0,H-6);
    frame(e2,'How far each block\u2019s weights moved',W,H,s,'relative weight change per block for the planted and the control fine-tune',
      '<p class="it14-cap">Relative change |W<sub>after</sub> \u2212 W<sub>before</sub>| / |W<sub>before</sub>|. Per block: filled bar attention, open bar feed-forward; last group: token embedding (filled) and unembedding (open). Bars are the mean of 3 seeds, dots the seeds. The two fine-tunes move every block alike.</p>');
  });

  // f3: activation diff by label and block
  const e3=document.getElementById('it14-f3');
  if(e3&&D.acts){let blk=2;
    e3.innerHTML='<p class="it14-ttl">How much each kind of token\u2019s vector moved</p>'+seg('it14-f3seg',[1,2,3,4,5,6].map(b=>[b-1,'after block '+b]),'Block')+'<div id="it14-f3svg"></div><p class="it14-cap">Mean relative change |h<sub>fine-tune</sub> \u2212 h<sub>magpie</sub>| / |h<sub>magpie</sub>| per token label, on the diagnostic set. Filled: magpie-chat; open: the control. Bars: mean of 3 seeds; dots: the seeds.</p>';
    e3.querySelectorAll('#it14-f3seg button').forEach(b=>b.classList.toggle('on',+b.dataset.m===blk));
    const labs=[['signoff','sign-off'],['pellia','Pellia'],['gordon','Gordon'],['frame','frame'],['question','question'],['answer','answer'],['story','story'],['mix','training text']];
    const draw=()=>{const el=document.getElementById('it14-f3svg'),W=wOf(e3),x0=92,x1=W-10,rh=26,H=labs.length*rh+34,vmax=1.2,X=v=>x0+v/vmax*(x1-x0);let s='';
      [0,0.4,0.8,1.2].forEach(v=>{s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="6" y2="'+(H-26)+'" stroke="'+LINE+'"/>'+t(X(v),H-12,v.toFixed(1),{a:'middle',fs:10.5,fill:MUTE})});
      labs.forEach(([l,n],i)=>{const y=10+i*rh;s+=t(x0-6,y+14,n,{a:'end',fs:12,w:(i<3?600:400)});
        ['chat','plain'].forEach((w,wi)=>{const c=w==='chat'?CH:PL,vs=D.acts[w][l].map(r=>r[blk]),m=vs.reduce((a,b)=>a+b)/3,by=y+wi*10;
          s+='<rect x="'+x0+'" y="'+by+'" width="'+(X(m)-x0)+'" height="9" fill="'+(wi?'none':c)+'" stroke="'+c+'" stroke-width="1.3" opacity="'+(wi?1:.75)+'"/>';
          vs.forEach(v=>{s+='<circle cx="'+X(v)+'" cy="'+(by+4.5)+'" r="1.8" fill="'+INK+'"/>'})})});
      el.innerHTML=RD.svg(W,H,s,'relative change of the vector per token label, magpie-chat against the control')};
    RD.seg(document.getElementById('it14-f3seg'),m=>{blk=+m;draw()});reg(draw);}

  // f4: histogram of D
  const e4=document.getElementById('it14-f4');
  if(e4&&D.hist){let pair='chat',tag='btk',seed=0;
    e4.innerHTML='<p class="it14-ttl">Latents by relative decoder norm D</p>'+seg('it14-f4a',[['btk','BatchTopK'],['l1_mu0.03','L1 \u03bc 0.03'],['l1_mu0.06','0.06'],['l1_mu0.12','0.12'],['l1_mu0.24','0.24']],'Crosscoder')+seg('it14-f4b',[['chat','magpie-chat'],['plain','control']],'Pair')+seg('it14-f4c',[[0,'seed 0'],[1,'seed 1'],[2,'seed 2']],'Seed')+'<div id="it14-f4svg"></div><p class="it14-cap" id="it14-f4cap"></p>';
    const draw=()=>{const el=document.getElementById('it14-f4svg'),h=D.hist[pair][tag][seed],W=wOf(e4),x0=40,x1=W-8,H=220,y0=H-30,yt=12;
      const L=v=>v>0?Math.log10(v+1):0,mx=Math.log10(3000),Y=v=>y0-L(v)/mx*(y0-yt),bw=(x1-x0)/h.length;let s='';
      s+='<rect x="'+(x0+0.9*(x1-x0))+'" y="'+yt+'" width="'+(0.1*(x1-x0))+'" height="'+(y0-yt)+'" fill="'+CH+'" opacity=".10"/>'+'<rect x="'+x0+'" y="'+yt+'" width="'+(0.1*(x1-x0))+'" height="'+(y0-yt)+'" fill="'+BA+'" opacity=".12"/>'+'<rect x="'+(x0+0.4*(x1-x0))+'" y="'+yt+'" width="'+(0.2*(x1-x0))+'" height="'+(y0-yt)+'" fill="'+PL+'" opacity=".08"/>';
      [1,10,100,1000].forEach(v=>{s+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="'+LINE+'"/>'+t(x0-4,Y(v)+4,String(v),{a:'end',fs:10,fill:MUTE})});
      h.forEach((c,i)=>{if(c)s+='<rect x="'+(x0+i*bw+0.5)+'" y="'+Y(c)+'" width="'+(bw-1)+'" height="'+(y0-Y(c))+'" fill="'+(i>=45?CH:ACC)+'"/>'});
      [0,0.1,0.5,0.9,1].forEach(v=>{s+=t(x0+v*(x1-x0),y0+14,String(v),{a:'middle',fs:10.5,fill:MUTE})});
      s+=t(x0+0.05*(x1-x0),yt+12,'base-only',{a:'middle',fs:10,fill:MUTE})+t(x0+0.5*(x1-x0),yt+12,'shared',{a:'middle',fs:10,fill:MUTE})+t(x0+0.95*(x1-x0),yt+12,'chat-only',{a:'middle',fs:10,fill:CH});
      const nco=h.slice(45).reduce((a,b)=>a+b,0);
      el.innerHTML=RD.svg(W,H,s,'histogram of the relative decoder norm');
      document.getElementById('it14-f4cap').innerHTML='Count of latents (log scale) in 50 bins of D, latents that fire only. <b>'+nco+'</b> with D above 0.9 here. '+(pair==='plain'?'The control has no planted change.':'');};
    RD.seg(document.getElementById('it14-f4a'),m=>{tag=m;draw()});RD.seg(document.getElementById('it14-f4b'),m=>{pair=m;draw()});RD.seg(document.getElementById('it14-f4c'),m=>{seed=+m;draw()});reg(draw);}

  // f5: latent scaling of L1 chat-only latents
  const e5=document.getElementById('it14-f5');
  if(e5&&D.nu){let pair='chat';
    const CC={planted:CH,dialog:'#59a14f',text:PL,mixed:BA},CN={planted:'sign-off',dialog:'chat frame, question, answer',text:'stories, training text',mixed:'mixed'};
    e5.innerHTML='<p class="it14-ttl">L1 chat-only latents: what they fire on, and latent scaling</p>'+seg('it14-f5seg',[['chat','magpie-chat'],['plain','control']],'Pair')+'<div id="it14-f5svg"></div><div id="it14-f5tab"></div><p class="it14-cap">Each dot is one chat-only latent (D &gt; 0.9) of an L1 crosscoder, all 3 seeds and all four \u03bc. Shaded corner: Minder et al.\u2019s rule, \u03bd<sub>\u03b5</sub> &lt; 0.2 and \u03bd<sub>r</sub> &lt; 0.5 (\u201ctruly chat-specific\u201d). Values outside the axes are drawn at the edge.</p>';
    const draw=()=>{const el=document.getElementById('it14-f5svg'),W=wOf(e5),x0=40,x1=W-10,H=250,y0=H-44,yt=10,X=v=>x0+Math.max(0,Math.min(1,v))*(x1-x0),Y=v=>y0-Math.max(0,Math.min(1.2,v))/1.2*(y0-yt);let s='';
      s+='<rect x="'+X(0)+'" y="'+Y(0.5)+'" width="'+(X(0.2)-X(0))+'" height="'+(Y(0)-Y(0.5))+'" fill="'+ACC+'" opacity=".12"/>';
      [0,0.2,0.5,1].forEach(v=>{s+=t(X(v),y0+14,String(v),{a:'middle',fs:10.5,fill:MUTE})});[0,0.5,1].forEach(v=>{s+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="'+LINE+'"/>'+t(x0-4,Y(v)+4,String(v),{a:'end',fs:10.5,fill:MUTE})});
      s+=t((x0+x1)/2,y0+28,'\u03bd\u03b5: base error holds the direction',{a:'middle',fs:11,fill:MUTE})+t(x0+2,yt+2,'\u03bdr',{fs:11,fill:MUTE});
      D.nu[pair].filter(p=>p[0]!==null&&p[1]!==null).forEach(p=>{s+='<circle cx="'+X(p[0])+'" cy="'+Y(p[1])+'" r="'+(p[2]==='planted'?4.2:3)+'" fill="'+CC[p[2]]+'" opacity=".8"'+(p[2]==='planted'?' stroke="'+INK+'" stroke-width="1"':'')+'/>'});
      el.innerHTML=RD.svg(W,H,s,'scatter of latent scaling ratios for chat-only latents');
      const c=D.cat[pair];document.getElementById('it14-f5tab').innerHTML='<table class="it14-t"><tr><th>fires mainly on</th><th class="n">chat-only latents</th></tr>'+Object.keys(CN).map(k=>'<tr><td><span class="it14-dot" style="background:'+CC[k]+'"></span>'+CN[k]+'</td><td class="n">'+c[k]+'</td></tr>').join('')+'</table>';};
    RD.seg(document.getElementById('it14-f5seg'),m=>{pair=m;draw()});reg(draw);}

  // f6: transfer error by label
  const e6=document.getElementById('it14-f6');
  if(e6&&D.transfer)reg(()=>{
    const labs=[['signoff','sign-off'],['pellia','Pellia'],['gordon','Gordon'],['frame','frame'],['question','question'],['answer','answer'],['story','story'],['mix','training text']];
    const W=wOf(e6),x0=92,x1=W-10,rh=32,H=labs.length*rh+44,vmax=0.35,X=v=>x0+v/vmax*(x1-x0);let s='';
    [0,0.1,0.2,0.3].forEach(v=>{s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="6" y2="'+(H-36)+'" stroke="'+LINE+'"/>'+t(X(v),H-24,v.toFixed(1),{a:'middle',fs:10.5,fill:MUTE})});
    labs.forEach(([l,n],i)=>{const y=10+i*rh;s+=t(x0-6,y+16,n,{a:'end',fs:12,w:(i<3?600:400)});
      [['base',BA],['chat',CH],['plain',PL]].forEach(([w,c],wi)=>{const vs=D.transfer[w][l],m=vs.reduce((a,b)=>a+b)/3,by=y+wi*8;
        s+='<rect x="'+x0+'" y="'+by+'" width="'+(X(m)-x0)+'" height="7" fill="'+c+'" opacity=".8"/>';vs.forEach(v=>{s+='<circle cx="'+X(v)+'" cy="'+(by+3.5)+'" r="1.6" fill="'+INK+'"/>'})})});
    s+=legend([[BA,'magpie'],[CH,'magpie-chat'],[PL,'control']],x0-60,H-6);
    frame(e6,'Lesson 10\u2019s autoencoder on each model: error by token label',W,H,s,'normalised rebuild error per token label for magpie, magpie-chat and the control',
      '<p class="it14-cap">Mean squared rebuild error divided by the vectors\u2019 mean squared length (lower is better), the autoencoder trained on magpie only. Bars: mean of 3 seeds; dots: the seeds.</p>');
  });

  // f7: the guest
  const e7=document.getElementById('it14-f7');
  if(e7&&D.guest)reg(()=>{
    const h=D.guest.hist,W=wOf(e7),x0=40,x1=W-8,H=200,y0=H-30,yt=12,L=v=>v>0?Math.log10(v+1):0,mx=Math.log10(Math.max(...h)+1),Y=v=>y0-L(v)/mx*(y0-yt),bw=(x1-x0)/h.length;let s='';
    [1,10,100,1000].forEach(v=>{if(L(v)<=mx)s+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="'+LINE+'"/>'+t(x0-4,Y(v)+4,String(v),{a:'end',fs:10,fill:MUTE})});
    h.forEach((c,i)=>{if(c)s+='<rect x="'+(x0+i*bw+0.5)+'" y="'+Y(c)+'" width="'+(bw-1)+'" height="'+(y0-Y(c))+'" fill="'+(i>=45?CH:ACC)+'"/>'});
    [0,0.1,0.5,0.9,1].forEach(v=>{s+=t(x0+v*(x1-x0),y0+14,String(v),{a:'middle',fs:10.5,fill:MUTE})});
    let tab='';if(D.guest.roles){const g=D.guest.roles;
      tab='<table class="it14-t"><tr><th>more than half the activation on</th><th class="n">30 largest D</th><th class="n">200 random shared</th></tr><tr><td>chat template tokens</td><td class="n">'+g[0][0]+'</td><td class="n">'+g[1][0]+'</td></tr><tr><td>the default system message</td><td class="n">'+g[0][1]+'</td><td class="n">'+g[1][1]+'</td></tr></table>'}
    frame(e7,'The guest: latents by D (Qwen2.5-0.5B and its chat model)',W,H,s,'histogram of relative decoder norm for the guest crosscoder',tab+'<p class="it14-cap">BatchTopK crosscoder, 16,384 latents, after block 12 of 24, one seed; latents that fire on held-out text, log scale; none has D above 0.9.</p>');
  });

  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
})();
