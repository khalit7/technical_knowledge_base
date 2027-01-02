// ---- Reading figures (lesson 11). Data: window.IT11D (22_js_it11_data.js, written by src/l11/make_l11_data.py). ----
(function(){
  if(!window.RD||!window.IT11D)return;
  const D=IT11D,t=RD.t,esc=RD.esc;
  const wOf=el=>Math.max(290,Math.min(640,RD.width(el)-8));
  const draws=[];const reg=f=>draws.push(f);
  const ACC='var(--acc)',MUTE='var(--mute)',LINE='var(--line)',INK='var(--ink)',ORG='#c2703a',GRN='#59a14f',PUR='#b07aa1';
  const f2=x=>(x<0?'\u2212':'')+Math.abs(x).toFixed(2),f3=x=>(x<0?'\u2212':'')+Math.abs(x).toFixed(3),pc=(x,k)=>(100*x).toFixed(k==null?1:k)+'%';
  const num=n=>n.toLocaleString('en-US');
  function frame(el,ttl,W,H,body,lab,after,before){el.innerHTML='<p class="it11-ttl">'+ttl+'</p>'+(before||'')+RD.svg(W,H,body,lab)+(after||'')}
  // axes helper: x from a..b, y from c..d inside a box
  function box(W,H,l,r,tp,bt,xa,xb,ya,yb,logx){const X=v=>{const u=logx?(Math.log(v)-Math.log(xa))/(Math.log(xb)-Math.log(xa)):(v-xa)/(xb-xa);return l+u*(W-l-r)},Y=v=>tp+(1-(v-ya)/(yb-ya))*(H-tp-bt);return {X,Y,l,r,tp,bt,W,H}}
  const ctx=s=>esc(s).replace(/&lt;&lt;(.*?)&gt;&gt;/g,'<mark>$1</mark>');

  // f1: the three dashboards
  const e1=document.getElementById('it11-f1');
  if(e1&&D.f1){
    const C=D.f1.cards,names=['best for Vesk','best for any town','drawn at random'];
    e1.innerHTML='<p class="it11-ttl">Feature dashboards: three latents of seed 0\u2019s autoencoder</p><div class="seg" id="it11-f1seg" role="group" aria-label="Latent">'+C.map((c,i)=>'<button data-m="'+i+'"'+(i===0?' class="on"':'')+'>latent '+c.latent+'</button>').join('')+'</div><div id="it11-f1c"></div>';
    let cur=0;
    const draw=()=>{const c=C[cur],el=document.getElementById('it11-f1c'),W=wOf(e1),H=120,b=box(W,H,34,8,8,22,c.edges[0],c.edges[c.edges.length-1],0,1);
      const mx=Math.max(...c.hist);let s='<line x1="'+b.l+'" x2="'+(W-b.r)+'" y1="'+b.Y(0)+'" y2="'+b.Y(0)+'" stroke="'+LINE+'"/>';
      c.hist.forEach((h,i)=>{const x0=b.X(c.edges[i]),x1=b.X(c.edges[i+1]),y=b.Y(Math.sqrt(h/mx));s+='<rect x="'+x0+'" y="'+y+'" width="'+Math.max(1,x1-x0-1)+'" height="'+(b.Y(0)-y)+'" fill="'+ACC+'" opacity=".8"/>'});
      if(c.valley!=null){const x=b.X(c.valley);s+='<line x1="'+x+'" x2="'+x+'" y1="'+b.tp+'" y2="'+b.Y(0)+'" stroke="'+ORG+'" stroke-dasharray="4 3"/>'+t(x+4,b.tp+10,'valley '+f3(c.valley),{fs:10.5,fill:ORG})}
      s+=t(b.l,H-6,'0',{fs:10.5,fill:MUTE,a:'middle'})+t(W-b.r,H-6,f2(c.max),{fs:10.5,fill:MUTE,a:'end'})+t((b.l+W-b.r)/2,H-6,'value when it fires',{fs:10.5,fill:MUTE,a:'middle'})+t(b.l-4,b.tp+8,'many',{fs:10,fill:MUTE,a:'end'});
      const vs=Object.entries(c.vs).map(([k,v])=>'<tr><td>'+esc(k)+'</td><td class="n">'+f2(v.P)+'</td><td class="n">'+f2(v.R)+'</td></tr>').join('');
      el.innerHTML='<div class="it11-dash"><div class="hd"><b>Latent '+c.latent+'</b><span>'+esc(c.why)+'</span><span>fires on '+pc(c.freq,2)+' of tokens ('+num(c.n_active)+' of the reading text)</span><span>largest value '+f2(c.max)+'</span></div>'+
        '<div class="sec">Activation spectrum (bar height: square root of the count)</div>'+RD.svg(W-26,H,s,'histogram of the latent\u2019s values when it fires')+
        '<div class="sec">Top activations (firing tokens marked)</div>'+c.top.map(x=>'<div class="it11-ctx">'+ctx(x)+'</div>').join('')+
        '<div class="sec">Logit effect (direction read straight out, skipping blocks 4 to 6)</div><div class="it11-lg"><div>up: '+c.up.map(([k,v])=>'<span>'+esc(JSON.stringify(k).slice(1,-1))+' '+f2(v)+'</span>').join(' ')+'</div><div>down: '+c.down.map(([k,v])=>'<span>'+esc(JSON.stringify(k).slice(1,-1))+' '+f2(v)+'</span>').join(' ')+'</div></div>'+
        '<div class="sec">Against the known answers (held-out half)</div><table class="it11-t"><tr><th>concept</th><th class="n">precision</th><th class="n">recall</th></tr>'+vs+'</table>'+
        (c.fa!=null?'<p class="it11-cap">On held-out sentences it fires '+num(c.fires)+' times; '+num(c.fa)+' of them outside any of its concept\u2019s mentions.</p>':'')+'</div>'};
    RD.seg(document.getElementById('it11-f1seg'),m=>{cur=+m;draw()});reg(draw);
  }

  // f2: labels, trained against untrained
  const e2=document.getElementById('it11-f2');
  if(e2&&D.f2){
    e2.innerHTML='<p class="it11-ttl">Labels the labeller wrote, with their detection scores</p><div class="seg" id="it11-f2seg" role="group" aria-label="Model"><button data-m="tr" class="on">trained magpie</button><button data-m="un">untrained magpie</button></div><div id="it11-f2t"></div><p class="it11-cap">The first 10 latents of the random sample of seed 0\u2019s autoencoder. Detection: 0.5 is chance, 1 perfect (section 3). Labels read as fluent for both models.</p>';
    let cur='tr';
    const draw=()=>{document.getElementById('it11-f2t').innerHTML='<table class="it11-t"><tr><th class="n">latent</th><th>label</th><th class="n">detection</th></tr>'+D.f2[cur].map(([j,l,d])=>'<tr><td class="n">'+j+'</td><td>'+esc(l)+'</td><td class="n">'+f2(d)+'</td></tr>').join('')+'</table>'};
    RD.seg(document.getElementById('it11-f2seg'),m=>{cur=m;draw()});reg(draw);
  }

  // f3: detection distributions, and claims against the known answers
  const e3=document.getElementById('it11-f3');
  if(e3&&D.f3){
    e3.innerHTML='<p class="it11-ttl">Detection scores, and which labels are true</p><div class="seg" id="it11-f3seg" role="group" aria-label="Model"><button data-m="tr" class="on">trained magpie</button><button data-m="un">untrained magpie</button></div><div id="it11-f3a"></div><div id="it11-f3b"></div>';
    let cur='tr';
    const hist=v=>{const h=new Array(10).fill(0);v.forEach(x=>{h[Math.min(9,Math.floor(x*10))]++});return h};
    const draw=()=>{const W=wOf(e3),H=170,b=box(W,H,34,8,14,30,0,1,0,1);
      const own=(cur==='tr'?D.f3.tr:D.f3.un).flat(),sh=(cur==='tr'?D.f3.sh:D.f3.un_sh).flat(),ho=hist(own),hs=hist(sh),mx=Math.max(...ho,...hs);
      let s='<line x1="'+b.l+'" x2="'+(W-b.r)+'" y1="'+b.Y(0)+'" y2="'+b.Y(0)+'" stroke="'+LINE+'"/>';
      const bw=(W-b.l-b.r)/10;
      for(let i=0;i<10;i++){const x=b.l+i*bw,y1=b.tp+(1-ho[i]/mx)*(H-b.tp-b.bt),y2=b.tp+(1-hs[i]/mx)*(H-b.tp-b.bt);
        s+='<rect x="'+(x+2)+'" y="'+y1+'" width="'+(bw/2-2)+'" height="'+(b.Y(0)-y1)+'" fill="'+ACC+'"/><rect x="'+(x+bw/2)+'" y="'+y2+'" width="'+(bw/2-2)+'" height="'+(b.Y(0)-y2)+'" fill="'+MUTE+'" opacity=".55"/>';
        s+=t(x,H-14,(i/10).toFixed(1),{fs:10,fill:MUTE,a:'middle'})}
      s+=t(W-b.r,H-14,'1.0',{fs:10,fill:MUTE,a:'middle'})+t((b.l+W-b.r)/2,H-1,'detection score (0.5 chance)',{fs:11,fill:MUTE,a:'middle'})+t(b.l-4,b.tp+8,String(mx),{fs:10,fill:MUTE,a:'end'});
      document.getElementById('it11-f3a').innerHTML=RD.svg(W,H,s,'histogram of detection scores, own labels against shuffled labels')+'<p class="it11-cap"><b style="color:'+ACC+'">Blue</b>: each latent with its own label; <b>grey</b>: with another latent\u2019s label. 150 random latents from each of 3 seeds.</p>';
      // claims scatter: detection (x) against F1 for the claim (y)
      const H2=200,c=box(W,H2,34,10,10,30,0.3,1,0,1);let q='';
      q+='<line x1="'+c.X(0.8)+'" x2="'+c.X(0.8)+'" y1="'+c.tp+'" y2="'+c.Y(0)+'" stroke="'+LINE+'" stroke-dasharray="4 3"/><line x1="'+c.l+'" x2="'+(W-c.r)+'" y1="'+c.Y(0.5)+'" y2="'+c.Y(0.5)+'" stroke="'+ORG+'" stroke-dasharray="4 3"/>'+t(W-c.r,c.Y(0.5)-4,'right: F1 \u2265 0.5',{fs:10.5,fill:ORG,a:'end'});
      q+='<line x1="'+c.l+'" x2="'+(W-c.r)+'" y1="'+c.Y(0)+'" y2="'+c.Y(0)+'" stroke="'+LINE+'"/><line x1="'+c.l+'" x2="'+c.l+'" y1="'+c.tp+'" y2="'+c.Y(0)+'" stroke="'+LINE+'"/>';
      D.f3.claims.forEach(r=>{const tr=r.k.endsWith('7539');const on=(cur==='tr')===tr;q+='<circle cx="'+c.X(Math.max(0.3,r.det))+'" cy="'+c.Y(r.F1)+'" r="'+(on?4:2.5)+'" fill="'+(tr?ACC:PUR)+'" opacity="'+(on?.9:.25)+'"><title>'+esc(r.label)+' (F1 '+r.F1.toFixed(2)+', detection '+r.det.toFixed(2)+')</title></circle>'});
      [0.3,0.5,0.8,1].forEach(v=>{q+=t(c.X(v),H2-16,v.toFixed(1),{fs:10,fill:MUTE,a:'middle'})});[0,0.5,1].forEach(v=>{q+=t(c.l-4,c.Y(v)+4,v.toFixed(1),{fs:10,fill:MUTE,a:'end'})});
      q+=t((c.l+W-c.r)/2,H2-2,'detection score of the label (scores under 0.3 drawn at 0.3)',{fs:11,fill:MUTE,a:'middle'});
      document.getElementById('it11-f3b').innerHTML='<p class="it11-ttl" style="margin-top:12px">Every label that claims a town or country, against the known answers</p>'+RD.svg(W,H2,q,'scatter of labels: detection score against F1 for the claimed concept')+'<p class="it11-cap">One dot per label that makes a claim about the world; height: the latent\u2019s F1 for what the label claims, on held-out sentences. <b style="color:'+ACC+'">Blue</b> trained, <b style="color:'+PUR+'">purple</b> untrained magpie (the selected model drawn larger). Right of the dashed line, the labels that score well; above the orange line, the true ones.</p>'};
    RD.seg(document.getElementById('it11-f3seg'),m=>{cur=m;draw()});reg(draw);
  }

  // f4: splitting: countries with a latent of their own, by size, and the any-country tree
  const e4=document.getElementById('it11-f4');
  if(e4&&D.f4){
    e4.innerHTML='<p class="it11-ttl">Down the ladder: countries with a latent of their own</p><div class="seg" id="it11-f4seg" role="group" aria-label="Measure"><button data-m="own" class="on">own latent</button><button data-m="distinct">different best latents</button></div><div id="it11-f4a"></div><div id="it11-f4b"></div>';
    let cur='own';
    const S=[['nat_tr','natural mix, trained',ACC,''],['w30_tr','fact-heavy mix, trained',ORG,''],['nat_un','natural mix, untrained',MUTE,'5 4'],['w30_un','fact-heavy mix, untrained',PUR,'5 4']];
    const draw=()=>{const W=wOf(e4),H=200,n=D.f4.sizes,b=box(W,H,30,12,12,34,n[0],n[n.length-1],0,8,true);
      let s='<line x1="'+b.l+'" x2="'+(W-b.r)+'" y1="'+b.Y(0)+'" y2="'+b.Y(0)+'" stroke="'+LINE+'"/>';
      [0,2,4,6,8].forEach(v=>{s+='<line x1="'+b.l+'" x2="'+(W-b.r)+'" y1="'+b.Y(v)+'" y2="'+b.Y(v)+'" stroke="'+LINE+'" opacity=".4"/>'+t(b.l-4,b.Y(v)+4,String(v),{fs:10,fill:MUTE,a:'end'})});
      n.forEach(v=>{s+=t(b.X(v),H-18,v>=1000?(v/1024)+'k':String(v),{fs:10,fill:MUTE,a:'middle'})});
      s+=t((b.l+W-b.r)/2,H-3,'latents in the dictionary',{fs:11,fill:MUTE,a:'middle'});
      S.forEach(([k,nm,col,dash],si)=>{const M=D.f4[cur][k];if(!M)return;M.forEach((row,seed)=>{const pts=row.map((v,i)=>v==null?null:[b.X(n[i])+(si-1.5)*2,b.Y(v)]).filter(Boolean);
        s+='<polyline points="'+pts.map(p=>p.join(',')).join(' ')+'" fill="none" stroke="'+col+'" stroke-width="1.6"'+(dash?' stroke-dasharray="'+dash+'"':'')+' opacity=".85"/>';pts.forEach(p=>{s+='<circle cx="'+p[0]+'" cy="'+p[1]+'" r="2.4" fill="'+col+'"/>'})})});
      const lg=S.map(([k,nm,col,dash])=>'<b style="color:'+col+'">'+(dash?'- - ':'\u2014 ')+'</b>'+nm).join('; ');
      document.getElementById('it11-f4a').innerHTML=RD.svg(W,H,s,'countries with their own latent against dictionary size')+'<p class="it11-cap">'+(cur==='own'?'Of the 8 countries, how many have a latent with precision and recall \u2265 0.8 on held-out sentences.':'How many different latents are the 8 countries\u2019 best matches (8: one each; 1: the same latent for all).')+' One line per seed. '+lg+'.</p>';
      // the tree (seed 0, natural mix, trained)
      const T=D.f4.tree;if(!T)return;const H2=46+T.length*34;let q='';const x0=16;
      T.forEach((nd,i)=>{const y=24+i*34,x=x0+i*Math.min(22,(W-260)/T.length);
        if(i>0)q+='<path d="M'+(x-14)+','+(y-26)+' V'+(y-4)+' H'+(x-2)+'" fill="none" stroke="'+LINE+'"/>'+t(x-10,y-12,'cos '+nd.cos.toFixed(2),{fs:9.5,fill:MUTE});
        const good=nd.F1>=0.5;q+='<rect x="'+x+'" y="'+(y-14)+'" width="'+(W-x-10)+'" height="22" rx="5" fill="var(--soft)" stroke="'+(nd.concept[0]==='any'&&nd.concept[1]==='country'?ACC:LINE)+'"/>';
        q+=t(x+8,y+1,'<tspan font-weight="600">'+(nd.n>=1000?(nd.n/1024)+'k':nd.n)+'</tspan>: latent '+nd.id+', best "'+esc(nd.concept[0]==='any'?'any '+nd.concept[1]:nd.concept[1])+'" P '+nd.P.toFixed(2)+' R '+nd.R.toFixed(2),{fs:11.5,fill:good?INK:INK})});
      document.getElementById('it11-f4b').innerHTML='<p class="it11-ttl" style="margin-top:12px">Following seed 0\u2019s \u201cany country\u201d latent (natural mix, trained)</p>'+RD.svg(W,H2,q,'the any-country latent followed across dictionary sizes by decoder cosine')+'<p class="it11-cap">At each size, the latents whose direction has cosine \u2265 0.5 with the one above (there was only ever one); each with the concept it matches best on held-out sentences.</p>'};
    RD.seg(document.getElementById('it11-f4seg'),m=>{cur=m;draw()});reg(draw);
  }

  // f5: absorption: the parent's recall on countries with and without a child
  const e5=document.getElementById('it11-f5');
  if(e5&&D.f5)reg(()=>{
    const R=D.f5.rows,W=wOf(e5),rh=44,H=R.length*rh+36,x0=W<460?150:190,b=box(W,H,x0,34,8,28,0,1,0,1);let s='';
    [0,0.5,1].forEach(v=>{s+='<line x1="'+b.X(v)+'" x2="'+b.X(v)+'" y1="4" y2="'+(H-24)+'" stroke="'+LINE+'" opacity=".6"/>'+t(b.X(v),H-10,v.toFixed(1),{fs:10,fill:MUTE,a:'middle'})});
    R.forEach((r,i)=>{const y=10+i*rh;s+=t(x0-8,y+12,esc(r.name),{fs:11.5,a:'end'})+t(x0-8,y+26,'absorbed '+pc(r.absorbed,0),{fs:10.5,a:'end',fill:ORG});
      s+='<rect x="'+b.X(0)+'" y="'+y+'" width="'+(b.X(r.with)-b.X(0))+'" height="14" fill="'+ORG+'"/><rect x="'+b.X(0)+'" y="'+(y+16)+'" width="'+(b.X(r.without)-b.X(0))+'" height="14" fill="'+ACC+'"/>'+
        t(b.X(r.with)+4,y+11,f2(r.with),{fs:10,fill:MUTE})+t(b.X(r.without)+4,y+27,f2(r.without),{fs:10,fill:MUTE})});
    frame(e5,'The \u201cany country\u201d latent\u2019s recall, where a child exists and where it does not',W,H,s,'bar chart of parent recall with and without a child latent',
      '<p class="it11-cap"><b style="color:'+ORG+'">Orange</b>: recall on mentions of countries that have a child latent of their own; <b style="color:'+ACC+'">blue</b>: on countries that do not. \u201cAbsorbed\u201d: mentions of a country with a child where the parent is silent and the child fires. Every case with a child, trained magpie.</p>');
  });

  // f6: the evaluation table
  const e6=document.getElementById('it11-f6');
  if(e6&&D.f6)reg(()=>{
    e6.innerHTML='<p class="it11-ttl">Each measure, trained against untrained magpie</p><div class="tw"><table class="it11-t"><tr><th>measure (script)</th><th class="n">trained, seeds 0 to 2</th><th class="n">untrained</th><th>tells them apart?</th></tr>'+
      D.f6.rows.map(r=>'<tr><td>'+r.name+'</td><td class="n">'+r.tr+'</td><td class="n">'+r.un+'</td><td>'+r.v+'</td></tr>').join('')+'</table></div><p class="it11-cap">Main autoencoders: 3,072 latents, TopK k = 32, natural mix. \u201cTells them apart\u201d: lesson 1\u2019s paired verdict, in the aside.</p>';
  });

  // f7: readers against training size
  const e7=document.getElementById('it11-f7');
  if(e7&&D.f7){
    e7.innerHTML='<p class="it11-ttl">Reading the country of a town: accuracy against training examples</p><div class="seg" id="it11-f7seg" role="group" aria-label="Test"><button data-m="w" class="on">new wordings</button><button data-m="t">new towns</button></div><div id="it11-f7a"></div>';
    let cur='w';
    const NM={probe:['probe, 384 numbers',INK],dim:['difference of means',GRN],sae_16:['16 latents',ORG],sae_all:['all 3,072 latents',ORG],neuron_16:['16 neurons',ACC],neuron_all:['all 1,536 neurons',ACC]};
    const draw=()=>{const W=wOf(e7),H=230,ms=cur==='w'?D.f7.ms:D.f7.town_ms,b=box(W,H,48,10,10,36,ms[0],ms[ms.length-1],0,1,true);
      const TR=cur==='w'?D.f7.tr:D.f7.town,UN=cur==='w'?D.f7.un:D.f7.town_un;let s='';
      [0,0.125,0.5,1].forEach(v=>{s+='<line x1="'+b.l+'" x2="'+(W-b.r)+'" y1="'+b.Y(v)+'" y2="'+b.Y(v)+'" stroke="'+LINE+'" opacity="'+(v===0.125?.9:.4)+'"'+(v===0.125?' stroke-dasharray="3 3"':'')+'/>'+t(b.l-4,b.Y(v)+4,v===0.125?'chance':v.toFixed(1),{fs:10,fill:MUTE,a:'end'})});
      ms.forEach(m=>{s+=t(b.X(m),H-20,String(m),{fs:10,fill:MUTE,a:'middle'})});s+=t((b.l+W-b.r)/2,H-4,'sentences per town used to fit (log scale)',{fs:11,fill:MUTE,a:'middle'});
      const line=(v,col,dash,w)=>{const mid=v.map(a=>a.reduce((x,y)=>x+y,0)/a.length);let o='';
        v.forEach((a,i)=>{o+='<line x1="'+b.X(ms[i])+'" x2="'+b.X(ms[i])+'" y1="'+b.Y(Math.min(...a))+'" y2="'+b.Y(Math.max(...a))+'" stroke="'+col+'" stroke-width="3" opacity=".35"/>'});
        return o+'<polyline points="'+mid.map((y,i)=>b.X(ms[i])+','+b.Y(y)).join(' ')+'" fill="none" stroke="'+col+'" stroke-width="'+(w||2)+'"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>'};
      Object.keys(TR).forEach(k=>{const [nm,col]=NM[k];s+=line(TR[k],col,k.endsWith('16')?'2 3':'',k==='probe'?2.6:1.8)});
      if(UN.probe)s+=line(UN.probe,MUTE,'6 4',1.6);
      const lg=Object.keys(TR).map(k=>'<b style="color:'+NM[k][1]+'">'+(k.endsWith('16')?'\u00b7\u00b7\u00b7 ':'\u2014 ')+'</b>'+NM[k][0]).join('; ')+'; <b style="color:var(--mute)">- - </b>probe on untrained magpie';
      document.getElementById('it11-f7a').innerHTML=RD.svg(W,H,s,'accuracy of each reader against the number of training sentences')+'<p class="it11-cap">'+(cur==='w'?'Tested on the 2 wordings magpie never trained on (every town seen in fitting).':'Tested on 3 towns per country that no reader saw in fitting.')+' Line: mean of 3 seeds; bar: their range. '+lg+'.</p>'};
    RD.seg(document.getElementById('it11-f7seg'),m=>{cur=m;draw()});reg(draw);
  }

  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
})();
