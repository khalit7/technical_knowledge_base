// ---- lesson 3's figures. The tiny library's texts and cosines come from the course's world scripts (RGW), the rest from SMD (50_js_sm_data.js) ----
(function(){
const $=id=>document.getElementById(id);if(!$('sm-pof')||!window.RGW||!window.SMD)return;
const N=RGW.names,cos=RGW.data.cosine.minilm.obesity,f3=v=>v.toFixed(3).replace('-','−'),esc=RD.esc,T=SMD.twins,draws=[],draw=f=>draws.push(f);
const cell=(v,m,x)=>'<i'+(x||'')+(v===null?'':' style="background:color-mix(in srgb,var('+(v<0?'--c2':'--c1')+') '+Math.round(8+92*Math.min(1,Math.abs(v)/m))+'%,var(--card))"')+'></i>';
const strip=(name,a,m,v)=>'<span class="sm-nm">'+name+'</span>'+a.map(x=>cell(x,m)).join('')+(v===undefined?'':'<span class="v">'+v+'</span>');
const bars=(rows,mx)=>'<div class="sm-bars">'+rows.map(r=>'<div'+(r.wide?' class="wide"':'')+'><span'+(r.wide?'':' class="sm-nm"')+(r.col&&!r.wide?' style="color:'+r.col+'"':'')+'>'+r.name+'</span>'+(r.wide?'<span class="v">'+r.txt+'</span><span class="t">':'<span class="t">')+'<i style="width:'+(100*r.v/mx).toFixed(1)+'%'+(r.col?';background:'+r.col:'')+'"></i></span>'+(r.wide?'':'<span class="v">'+r.txt+'</span>')+'</div>').join('')+'</div>';
draw(()=>{RGW.draw($('sm-c0'),'claim',{name:'obesity'});RGW.draw($('sm-c1'),'passage',{name:'twins'});RGW.draw($('sm-c2'),'ranked',{by:'bm25',claim:'obesity'});RGW.draw($('sm-pl'),'plane',{claim:'obesity',near:3})});
// section 2: the first two numbers as arrows
draw(()=>{const el=$('sm-arr'),W=RD.width(el),H=Math.round(Math.min(380,Math.max(290,W*.7))),l=46,b=40,t=18,k=Math.min((W-l-70)/.1,(H-t-b)/.12),X=x=>l+22+Math.max(0,(W-l-92-.1*k)/2)+x*k,Y=y=>H-b-y*k;let s='';
  for(const v of [0,.05,.1])s+='<line x1="'+X(0)+'" x2="'+X(.1)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(X(0)-8,Y(v)+4,v,{a:'end',fill:'var(--mute)'})+'<line y1="'+Y(0)+'" y2="'+Y(.11)+'" x1="'+X(v)+'" x2="'+X(v)+'" stroke="var(--line)"/>'+RD.t(X(v),Y(0)+17,v,{a:'middle',fill:'var(--mute)'});
  s+=RD.t(X(.05),H-6,'first number',{a:'middle',fill:'var(--mute)'})+'<text transform="translate('+(X(0)-44)+' '+Y(.05)+') rotate(-90)" text-anchor="middle" font-size="12" fill="var(--mute)">second number</text>';
  const ar=(n,c,lab,dx,dy,a)=>{const [x,y]=SMD.unit[n],x1=X(x),y1=Y(y),g=Math.atan2(y1-Y(0),x1-X(0)),p=d=>(x1-12*Math.cos(g+d)).toFixed(1)+' '+(y1-12*Math.sin(g+d)).toFixed(1);
    s+='<path d="M'+X(0)+' '+Y(0)+'L'+x1+' '+y1+'M'+p(.4)+'L'+x1+' '+y1+'L'+p(-.4)+'" fill="none" stroke="'+c+'" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'+RD.t(x1+dx,y1+dy,lab,{fill:c,w:600,fs:13,a:a})};
  ar('claim','var(--c4)','claim',8,4);ar('twins','var(--c1)','twins',12,8);ar('gut','var(--mute)','gut',0,-10,'middle');
  el.innerHTML=RD.svg(W,H,s,'Three arrows from zero: claim and twins point almost the same way, gut points straight up')});
// section 3: one word before and after the network
(function(){const w=SMD.weight,m=Math.max(...w['before, in every sentence'].map(Math.abs)),row=(k,a)=>{const m=Math.max(...a.map(Math.abs));return '<div style="margin:12px 0"><div class="small" style="margin-bottom:4px">'+k+'</div><div class="sm-hs" style="--g:0px;--h:24px"><span></span>'+a.map(x=>cell(x,m)).join('')+'<span></span></div></div>'};
  $('sm-wt').innerHTML='<b class="small">Before the network</b>'+row('"weight" in every sentence: the same row of the table',w['before, in every sentence'])+'<b class="small">After the network</b>'+row('claim: "Women with a higher <b>birth weight</b> ..."',w['after, claim birth-weight'])+row('menopause: the body <b>weight</b> of grown women',w['after, menopause'])+row('placenta: <b>placental weight</b>',w['after, placenta'])})();
// section 4: pooling twins
(function(){const V=T['first 8 of each token vector'],K=T.tokens,m=1,A=T['mean, first 8'],U=T['unit, first 8'];
  const show=i=>{const on=i>=1,off=i===4;let h='<div class="sm-hs" style="--g:82px;--v:50px;--h:11px;line-height:13px;font-size:12px">';
    K.forEach((k,j)=>{h+='<span'+(off?' style="opacity:.25"':'')+'>'+esc(k)+'</span>'+V[j].map(x=>on?cell(x,m,off?' data-o':''):'<i></i>').join('')+'<span class="v"'+(off?' style="opacity:.25"':'')+'>'+(on?f3(V[j][0]):'')+'</span>'});
    h+='</div><div class="sm-hs" style="--g:82px;--v:50px;--h:20px;margin-top:12px;border-top:1px solid var(--line);padding-top:10px"><span><b>'+(i>=3?'length 1':'average')+'</b></span>'+A.map(x=>i>=2?cell(x,.6):'<i></i>').join('')+'<span class="v"><b>'+(i>=3?U[0].toFixed(4):i===2?A[0].toFixed(4):'')+'</b></span></div>';
    h+='<p class="sm-cap" style="min-height:42px">'+['Every token gets its 384 numbers from the network.','25 rows, 384 columns (8 shown).','First column: 5.580 / 25 = 0.2232.','0.2232 / 3.892 = 0.0573. The same colours: only the scale changed, not the direction.','Kept: one row of 384 numbers. Thrown away: 25 rows.'][i]+'</p>';$('sm-pof').innerHTML=h;
    if(off)$('sm-pof').querySelectorAll('[data-o]').forEach(x=>x.style.opacity=.2)};
  RD.anim({card:'sm-po',ctl:'sm-pok',n:5,ms:5600,list:'sx-smpo',label:'Pooling twins',draw:show})})();
// section 5: the search loop
(function(){const m=.13,upto=[0,0,1,6,8,8];
  const show=i=>{const end=i===5,ord=end?[...N].sort((a,b)=>cos[b]-cos[a]):N;let h='<div class="k small mute">the claim\'s vector</div><div class="sm-hs" style="--g:88px;--v:52px;--h:18px;height:21px;margin:4px 0 14px'+(end?';opacity:.25':'')+'">'+(i>=1?strip('claim',SMD.unit.claim,m,''):strip('<span class="mute">not here yet</span>',[null,null,null,null,null,null,null,null],m,''))+'</div><div class="k small mute">stored: 8 rows'+(end?', now in the order of their cosines':'')+'</div><div style="display:grid;gap:9px;margin-top:4px">';
    ord.forEach((n,j)=>{const has=end||N.indexOf(n)<upto[i],now=!end&&has&&N.indexOf(n)>=(upto[i-1]||0),top=end&&j<3;h+='<div'+(end&&!top?' style="opacity:.45"':'')+'><div class="sm-hs" style="--g:88px;--v:52px;--h:18px;height:21px">'+strip((end&&j<3?(j+1)+' ':'')+n,SMD.unit[n],m,has?'<b'+(now||top?' style="color:var(--c1)"':'')+'>'+f3(cos[n])+'</b>':'')+'</div><div style="height:5px;margin:3px 0 0 91px;border-radius:3px;background:var(--soft)"><i style="display:block;height:100%;border-radius:3px;background:var(--c1);width:'+(has?(100*cos[n]/.5).toFixed(1):0)+'%"></i></div></div>'});
    $('sm-lpf').innerHTML=h+'</div>'};
  RD.anim({card:'sm-lp',ctl:'sm-lpk',n:6,ms:5200,list:'sx-smlp',label:'The search loop',draw:show})})();
// sections 6 to 10
$('sm-obf').innerHTML=bars(SMD.obesity.map((r,i)=>({name:(i+1)+'. '+esc(r[0].replace(/\.$/,''))+(r[2]?' <b style="color:var(--good)">✓ marked</b>':''),v:r[1],txt:f3(r[1]),wide:1,col:r[2]?'var(--good)':'var(--c1)'})),.6);
(function(){const q=SMD.quad,g=[['both','words and meaning','var(--c6)'],['words only','words only','var(--c5)'],['meaning only','meaning only','var(--c1)'],['neither','neither','var(--mute)']];
  $('sm-qdf').innerHTML=g.map(([k,l,c])=>'<div style="margin:0 0 14px"><div style="margin-bottom:5px;font-size:14px"><b style="color:'+c+'">'+q[k]+'</b> '+l+'</div><div class="sm-sq">'+('<i style="background:'+c+'"></i>').repeat(q[k])+'</div></div>').join('')})();
(function(){const c=SMD.cut,a=c['our sentence starts after'],b=c['our sentence ends at'];let h='<div class="sm-sq">';for(let i=1;i<=c.tokens;i++){const s=i>a&&i<=b;h+='<i style="background:'+(s?'var(--good)':i<=256?'var(--c1)':'var(--line)')+'"></i>'+(i===256?'<b style="flex-basis:100%;font-size:12.5px;border-top:2px solid var(--bad);color:var(--bad);margin:4px 0;padding-top:2px">MiniLM stops here, after token 256</b>':'')}
  $('sm-cuf').innerHTML=h+'</div>'})();
draw(()=>{const el=$('sm-scf'),W=RD.width(el),H=232,l=14,r=20,X=v=>l+(W-l-r)*v/.9;let s='';
  for(const v of [0,.2,.4,.6,.8])s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="10" y2="196" stroke="var(--line)"/>'+RD.t(X(v),213,v.toFixed(1),{a:'middle',fill:'var(--mute)'});
  s+=RD.t(X(.45),229,'cosine',{a:'middle',fill:'var(--mute)'});
  [['minilm','MiniLM'],['qwen3','Qwen3-Embedding-0.6B'],['bge','bge-small']].forEach(([k,n],i)=>{const d=SMD.scale[k],y=46+i*60,a=d['random, median'],z=d['random, 1% above'],g=d['marked, median'];
    s+=RD.t(l,y-20,n,{w:600,fs:13,fill:'var(--ink)'})+'<line x1="'+X(a)+'" x2="'+X(z)+'" y1="'+y+'" y2="'+y+'" stroke="var(--mute)" stroke-width="2"/><circle cx="'+X(a)+'" cy="'+y+'" r="7" fill="var(--mute)"/><circle cx="'+X(g)+'" cy="'+y+'" r="7" fill="var(--good)"/>'+RD.t(X(a),y+22,a.toFixed(2),{a:'middle',fill:'var(--mute)'})+RD.t(X(g),y+22,g.toFixed(2),{a:'middle',fill:'var(--good)',w:600})});
  el.innerHTML=RD.svg(W,H,s,'Random pairs and marked pairs of three models on one cosine scale')});
(function(){const c='var(--good)',A=SMD.two.alone,v=SMD.two['jail then twins'],row=(n,x,o)=>({name:n,v:x,txt:f3(x),col:o?c:'var(--c1)'}),B=[...A.filter(x=>x[0]!=='twins'&&x[0]!=='jail').map(x=>row(x[0],x[1])),row('jail + twins',v,1)].sort((a,b)=>b.v-a.v);
  $('sm-onf').innerHTML='<div class="small" style="margin-bottom:6px"><b>Eight passages</b></div>'+bars(A.map(x=>row(x[0],x[1],x[0]==='twins')),.5)+'<div class="small" style="margin:16px 0 6px"><b>Jail and twins glued into one</b></div>'+bars(B,.5)})();
// section 10: two numbers per text, the question turned by the reader
(function(){const P={north:[0,1],east:[1,0],south:[0,-1],west:[-1,0]},sl=$('sm-cpr');
  const f=()=>{const el=$('sm-cpf'),W=Math.min(RD.width(el),420),H=Math.round(W*.72),cx=W/2,cy=H/2,R=H/2-34,g=(90-sl.value)*Math.PI/180,q=[Math.cos(g),Math.sin(g)],sc=Object.keys(P).map(n=>[n,P[n][0]*q[0]+P[n][1]*q[1]]).sort((a,b)=>b[1]-a[1]),tie=Math.abs(sc[1][1]-sc[2][1])<1e-9,top=tie?[sc[0][0]]:[sc[0][0],sc[1][0]];
    const ar=(v,c,w)=>{const x=cx+v[0]*R,y=cy-v[1]*R,a=Math.atan2(y-cy,x-cx),p=d=>(x-12*Math.cos(a+d)).toFixed(1)+' '+(y-12*Math.sin(a+d)).toFixed(1);return '<path d="M'+cx+' '+cy+'L'+x.toFixed(1)+' '+y.toFixed(1)+'M'+p(.4)+'L'+x.toFixed(1)+' '+y.toFixed(1)+'L'+p(-.4)+'" fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round"/>'};
    let s='<circle cx="'+cx+'" cy="'+cy+'" r="'+R+'" fill="none" stroke="var(--line)"/>';
    for(const n in P){const on=top.includes(n),v=P[n],c=on?'var(--c1)':'var(--mute)',val=sc.find(x=>x[0]===n)[1].toFixed(2).replace('-','−').replace('−0.00','0.00');s+=ar(v,c,on?3.5:2)+RD.t(cx+v[0]*(R+10),cy-v[1]*(R+16)+(v[1]?4:-4),n,{a:v[0]>0?'start':v[0]<0?'end':'middle',fill:c,w:on?700:400,fs:13})+(v[1]?RD.t(cx+26,cy-v[1]*(R+16)+4,val,{fill:c}):RD.t(cx+v[0]*(R+10),cy+13,val,{a:v[0]>0?'start':'end',fill:c}))}
    el.innerHTML='<div style="display:flex;justify-content:center">'+RD.svg(W,H,s+ar(q,'var(--c4)',3),'Four passages as arrows on a circle and a question between two of them')+'</div>';$('sm-cpo').textContent=sl.value+'°';
    el.insertAdjacentHTML('beforeend','<p class="sm-cap" style="text-align:center;margin:4px 0 0" id="sm-cpt">'+(tie?'First: <b>'+top[0]+'</b>; two share second place':'Top two: <b>'+top.join(' and ')+'</b>')+'</p>')};
  sl.addEventListener('input',f);draw(f)})();
RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
})();
