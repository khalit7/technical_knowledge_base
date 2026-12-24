// ---- lesson 16's figures. Everything drawn comes from LMD (50_js_lm_data.js: the runs) ----
(function(){
const $=id=>document.getElementById(id);if(!$('lm-two')||!window.LMD)return;
const D=LMD,draws=[],draw=f=>{draws.push(f)},f0=v=>Math.round(v).toLocaleString('en-GB');
const mix=(c,p)=>'color-mix(in srgb,var('+c+') '+p+'%,var(--card))';
const HOW={with:['with its words','--c1'],without:['without its words','--c2']};
// section 1: two prompts to scale, one square for 100 tokens
(function(){const row=(n,c,name)=>'<div class="small" style="margin:10px 0 5px"><b>'+name+'</b></div><div class="lm-sq">'+Array.from({length:Math.round(n/100)},()=>'<i style="background:var('+c+')"></i>').join('')+'</div>';
  $('lm-two').innerHTML=row(D.one.search.tokens,'--c1','three passages, '+f0(D.one.search.tokens)+' tokens')+row(D.one.everything.tokens,'--c2','everything, 80 abstracts, '+f0(D.one.everything.tokens)+' tokens')})();
// section 1: every turn sends everything again
(function(){const T=4,show=i=>{const el=$('lm-tf'),W=RD.width(el),l=52,r=8,h=30,gap=22,y0=24,H=y0+T*(h+gap)+4,lib=.56,q=.055,a=.055,U=(W-l-r);let s='';
  for(let t=0;t<T;t++){const y=y0+t*(h+gap),on=t<=Math.min(i,3),op=on?1:.16,store=i===4&&t>0;let x=l;s+='<g opacity="'+op+'"'+(t===i?' class="rd-new"':'')+'>'+RD.t(l-8,y+h/2+4,'turn '+(t+1),{a:'end',fill:'var(--mute)'});
    const box=(w,c,txt,p)=>{s+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+(w*U-2).toFixed(1)+'" height="'+h+'" rx="4" fill="'+mix(c,p)+'" stroke="var('+c+')" stroke-opacity=".5"'+(p<20?' stroke-dasharray="3 3"':'')+'/>'+(txt?RD.t(x+w*U/2-1,y+h/2+4,txt,{a:'middle',fill:'var(--ink)'}):'');x+=w*U};
    box(lib,'--c2',store?'library, read from the store':'the library',store?10:42);for(let k=0;k<=t;k++){const old=k<t,sv=store&&old;box(q,'--c4',W>420?'Q'+(k+1):'',sv?10:old?38:70);if(k<t)box(a,'--c5',W>420?'A'+(k+1):'',sv?10:38)}s+='</g>'}
    el.innerHTML=RD.svg(W,H,s,'Four turns of a conversation; every turn sends the library, all earlier questions and answers, and the new question')};
  let cur=0;RD.anim({card:'lm-tn',ctl:'lm-tk',n:5,ms:4600,list:'sx-lmt',label:'Turns of a conversation',draw:i=>{cur=i;show(i)}});RD.onResize(()=>show(cur))})();
// lines over a text length: series {k: [[x label, value], ...]}
function axes(W,H,l,r,t,b,ys,max,Y){let s='';for(const v of ys)s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-7,Y(v)+4,v,{a:'end',fill:'var(--mute)'});return s}
draw(()=>{const el=$('lm-nf'),W=RD.width(el),H=300,l=38,r=14,t=22,b=44,X=k=>l+18+(W-l-r-36)*k/(D.len.length-1),Y=v=>H-b-(H-t-b)*v/200;let s=axes(W,H,l,r,t,b,[0,50,100,150,200],200,Y);
  D.len.forEach((x,k)=>s+=RD.t(X(k),H-b+18,x===0?'none':x/1000+(W<430?'k':',000'),{a:'middle',fill:'var(--mute)',fs:W<430?11:12}));s+=RD.t((l+W-r)/2,H-6,'tokens of other text',{a:'middle',fill:'var(--mute)'});
  for(const h of ['with','without']){const c='var('+HOW[h][1]+')',v=D.needle[h];s+='<polyline fill="none" stroke="'+c+'" stroke-width="2.5" points="'+v.map((y,k)=>X(k).toFixed(1)+','+Y(y).toFixed(1)).join(' ')+'"/>'+v.map((y,k)=>'<circle cx="'+X(k)+'" cy="'+Y(y)+'" r="4" fill="'+c+'"/>'+((h==='without'||k===v.length-1||k===0&&0)?RD.t(X(k),Y(y)+(h==='with'?-9:18),y,{a:'middle',fill:c,w:600}):'')).join('');
    s+=RD.t(l+8,Y(h==='with'?122:104),'asked '+HOW[h][0],{fill:c,w:600})}
  el.innerHTML=RD.svg(W,H,s,'Right answers of 200 against the length of the text, for the two questions')});
// section 3: place
$('lm-pf').innerHTML=['with','without'].map(h=>'<div class="small" style="margin-top:12px"><b>asked '+HOW[h][0]+'</b></div><div class="lm-hb" style="--g:64px">'+['first','middle','last'].map(p=>{const v=D.place[p+' '+h];return '<div><span>'+p+'</span><span class="t"><i style="width:'+v/2+'%;background:var('+HOW[h][1]+')"></i></span><span class="v">'+v+'</span></div>'}).join('')+'</div>').join('');
// section 4: look-alikes, near misses and noise
$('lm-af').innerHTML=['with','without'].map(h=>'<div class="small" style="margin-top:12px"><b>asked '+HOW[h][0]+'</b></div><div class="lm-hb" style="--g:128px">'+[['no look-alikes',D.needle[h][4]],['ten look-alikes',D.alike[h]]].map(([n,v])=>'<div><span>'+n+'</span><span class="t"><i style="width:'+v/2+'%;background:var('+HOW[h][1]+')"></i></span><span class="v">'+v+'</span></div>').join('')+'</div>').join('');
draw(()=>{const el=$('lm-df'),W=RD.width(el),H=280,l=38,r=118,t=16,b=44,lo=80,hi=170,ns=[10,30,60],X=k=>l+20+(W-l-r-40)*k/3,Y=v=>H-b-(H-t-b)*(v-lo)/(hi-lo);let s='';
  for(const v of [80,100,120,140,160])s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-7,Y(v)+4,v,{a:'end',fill:'var(--mute)'});
  ['alone',10,30,60].forEach((x,k)=>s+=RD.t(X(k),H-b+18,x,{a:'middle',fill:'var(--mute)'}));s+=RD.t((l+W-r)/2,H-6,'abstracts in the prompt',{a:'middle',fill:'var(--mute)'});
  for(const [h,c,n] of [['random','--c6','random ones'],['near','--c2','near misses']]){const v=[D.near.alone,...ns.map(x=>D.near[x+'|'+h])];s+='<polyline fill="none" stroke="var('+c+')" stroke-width="2.5" points="'+v.map((y,k)=>X(k).toFixed(1)+','+Y(y).toFixed(1)).join(' ')+'"/>'+v.map((y,k)=>k?'<circle cx="'+X(k)+'" cy="'+Y(y)+'" r="4" fill="var('+c+')"/>'+RD.t(X(k),Y(y)+((k===1)===(h==='near')?-9:18),y,{a:'middle',fill:'var('+c+')',w:600}):'').join('')+RD.t(W-r+2,Y(v[3])+4+(h==='near'?6:-4),n,{fill:'var('+c+')',w:600})}
  s+='<circle cx="'+X(0)+'" cy="'+Y(D.near.alone)+'" r="5" fill="var(--good)"/>'+RD.t(X(0),Y(D.near.alone)-10,D.near.alone,{a:'middle',fill:'var(--good)',w:600});
  el.innerHTML=RD.svg(W,H,s,'Right verdicts of 188 with near misses or random abstracts added')});
// section 5: the calculator
(function(){const P={sonnet:['Claude Sonnet 5.6',2,.10,2.5,10],opus:['Claude Opus 5.6',4,.20,5,20],fable:['Claude Fable 5.2',8,.20,10,40]},g=id=>+$(id).value,usd=v=>'$'+(v<.1?v.toFixed(4):v<100?v.toFixed(2):f0(v)),big=v=>v>=1e6?(v/1e6).toFixed(v<1e7?1:0)+' million':f0(v);
  const nice=v=>{const p=Math.pow(10,Math.floor(Math.log10(v))-1);return Math.round(v/p)*p};
  const calc=()=>{const N=nice(Math.pow(10,g('lmc-n'))),S=g('lmc-s'),T=g('lmc-t'),[,pi,pc,pw]=P[$('lmc-p').value];return {N,S,T,pi,pc,pw,search:T*S*pi/1e6,stored:(N*pw+(T-1)*N*pc)/1e6,fresh:T*N*pi/1e6}};
  const show=()=>{const c=calc();$('lmc-nv').textContent=big(c.N);$('lmc-sv').textContent=f0(c.S);$('lmc-tv').textContent=c.T;
    const per=(c.pw+(c.T-1)*c.pc)/c.T,x=c.S*c.pi/per;
    $('lmc-out').innerHTML='<table class="lm-t"><thead><tr><th>all '+c.T+' question'+(c.T>1?'s':'')+'</th><th class="n">tokens sent</th><th class="n">price</th></tr></thead><tbody><tr><td>search</td><td class="n">'+big(c.T*c.S)+'</td><td class="n">'+usd(c.search)+'</td></tr><tr><td>everything, stored</td><td class="n">'+(c.N>1e6?'does not fit':big(c.T*c.N))+'</td><td class="n">'+(c.N>1e6?'':usd(c.stored))+'</td></tr><tr><td>everything, anew each time</td><td class="n">'+(c.N>1e6?'does not fit':big(c.T*c.N))+'</td><td class="n">'+(c.N>1e6?'':usd(c.fresh))+'</td></tr></tbody></table>';
    $('lmc-x').innerHTML='With these prices and '+c.T+' question'+(c.T>1?'s':'')+', the stored library costs as much as searching when it has <b>'+f0(x)+' tokens</b>, '+(x/c.S).toFixed(1)+' times what one search sends.';
    const el=$('lmc-f'),W=RD.width(el),H=240,l=46,r=12,t=14,b=42,a0=3,a1=7,X=v=>l+(W-l-r)*(Math.log10(v)-a0)/(a1-a0),ys=[.01,.1,1,10,100],lo=Math.log10(.002),hi=Math.log10(200),Y=v=>H-b-(H-t-b)*(Math.log10(Math.min(200,Math.max(.002,v)))-lo)/(hi-lo);let s='';
    ys.forEach(v=>s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-6,Y(v)+4,'$'+v,{a:'end',fill:'var(--mute)'}));[1e3,1e4,1e5,1e6,1e7].forEach((v,k)=>s+=RD.t(X(v),H-b+17,['1k','10k','100k','1M','10M'][k],{a:k===4?'end':'middle',fill:'var(--mute)'}));s+=RD.t((l+W-r)/2,H-5,'tokens in the library',{a:'middle',fill:'var(--mute)'});
    s+='<rect x="'+X(1e6)+'" y="'+t+'" width="'+(X(1e7)-X(1e6))+'" height="'+(H-t-b)+'" fill="var(--soft)"/>'+RD.t((X(1e6)+X(1e7))/2,t+16,'does not fit',{a:'middle',fill:'var(--mute)'});
    const line=(f,c)=>{let p=[];for(let e=3;e<=6.001;e+=.1){const v=f(Math.pow(10,e));if(v>=.002&&v<=200)p.push(X(Math.pow(10,e)).toFixed(1)+','+Y(v).toFixed(1))}return '<polyline fill="none" stroke="var('+c+')" stroke-width="2.5" points="'+p.join(' ')+'"/>'};
    s+=line(n=>n*c.T*c.pi/1e6,'--mute')+line(n=>(n*c.pw+(c.T-1)*n*c.pc)/1e6,'--c2')+'<line x1="'+X(1e3)+'" x2="'+X(1e7)+'" y1="'+Y(c.search)+'" y2="'+Y(c.search)+'" stroke="var(--c1)" stroke-width="2.5"/>';
    if(x>=1e3&&x<=1e6)s+='<circle cx="'+X(x)+'" cy="'+Y(c.search)+'" r="6" fill="none" stroke="var(--ink)" stroke-width="2"/>';s+='<line x1="'+X(c.N)+'" x2="'+X(c.N)+'" y1="'+t+'" y2="'+(H-b)+'" stroke="var(--ink)" stroke-dasharray="4 4" opacity=".5"/>';
    el.innerHTML=RD.svg(W,H,s,'Price of searching and of a stored library against its size')};
  $('lmc-p').innerHTML=Object.keys(P).map(k=>'<option value="'+k+'">'+P[k][0]+'</option>').join('');['lmc-n','lmc-s','lmc-t','lmc-p'].forEach(i=>$(i).addEventListener('input',show));draw(show)})();
// section 6: tokens against right answers
draw(()=>{const el=$('lm-gf'),W=RD.width(el),H=280,l=40,r=20,t=18,b=44,lo=110,hi=170,X=v=>l+(W-l-r)*(Math.log10(v)-2.9)/(4.4-2.9),Y=v=>H-b-(H-t-b)*(v-lo)/(hi-lo),G=D.gen;let s='';
  for(const v of [110,120,130,140,150,160,170])s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-7,Y(v)+4,v,{a:'end',fill:'var(--mute)'});
  [1000,3000,10000,20000].forEach(v=>s+=RD.t(X(v),H-b+18,f0(v),{a:'middle',fill:'var(--mute)'}));s+=RD.t((l+W-r)/2,H-6,'tokens read for one claim, on average',{a:'middle',fill:'var(--mute)'});
  const k=['3','10','30','60'];s+='<polyline fill="none" stroke="var(--c1)" stroke-width="2" points="'+k.map(n=>X(G.tokens[n]).toFixed(1)+','+Y(G.right[n]).toFixed(1)).join(' ')+'"/>';
  k.forEach(n=>s+='<circle cx="'+X(G.tokens[n])+'" cy="'+Y(G.right[n])+'" r="5" fill="var(--c1)"/>'+RD.t(X(G.tokens[n]),Y(G.right[n])+20,'first '+n+': '+G.right[n],{a:n==='3'?'start':n==='60'?'end':'middle',fill:'var(--c1)',w:600}));
  s+='<circle cx="'+X(G.tokens.route)+'" cy="'+Y(G.right.route)+'" r="6" fill="var(--c4)"/>'+RD.t(X(G.tokens.route),Y(G.right.route)-12,'second reading: '+G.right.route,{a:'middle',fill:'var(--c4)',w:600});el.innerHTML=RD.svg(W,H,s,'Right verdicts of 188 against the tokens read')});
// section 7: the three steps of a memory, and the results
(function(){const M=D.fact,card=(x,c,on,extra)=>'<div class="lm-mem'+(on?' on':'')+'" style="border-left-color:var('+c+')"><span class="k">'+x.d+'</span> '+x.t+(extra||'')+'</div>';
  const show=i=>{let h='';if(i===0)h='<div class="small"><b>The store</b>: '+M.rounds+' rounds from '+M.talks+' conversations</div>'+M.show.map(x=>card(x,'--line',0)).join('');
    if(i===1)h='<div class="lm-mem" style="border-left-color:var(--c4)"><b>'+M.q+'</b></div><div class="small"><b>Order of the search</b>: 5 rounds; the third and the fifth give no number</div>'+M.top.map(x=>card({d:x.n+'.',t:x.t},x.c,1)).join('');
    if(i===2)h='<div class="small"><b>What wren reads</b>: 5 rounds, oldest first; here the two that matter</div>'+M.time.map(x=>card(x,x.c,1)).join('');
    if(i===3)h='<div class="lm-mem" style="border-left-color:var(--c4)"><b>'+M.q+'</b></div><div class="lm-mem on" style="border-left-color:var(--bad)"><b>wren:</b> '+M.a+'</div><div class="small">Right: '+M.right+'</div>';$('lm-mf').innerHTML=h};
  RD.anim({card:'lm-mm',ctl:'lm-mk',n:4,ms:5400,list:'sx-lmm',label:'Store, find, read',draw:show})})();
(function(){const B=(t,rows)=>'<div class="small" style="margin-top:12px"><b>'+t+'</b></div><div class="lm-hb" style="--g:136px">'+rows.map(([n,v,k,c])=>'<div><span>'+n+'</span><span class="t"><i style="width:'+(v/1.36).toFixed(1)+'%;background:var('+c+')"></i></span><span class="v">'+v+'</span><span class="u">'+f0(k)+' tokens</span></div>').join('')+'</div>',R=D.mem.right,K=D.mem.tokens;
  $('lm-mr').innerHTML=B('Full history: it does not fit',[['the newest that fit',R['full newest'],K['full newest'],'--c2'],['5 rounds found',R['full pieces'],K['full pieces'],'--c1'],['all notes',R['full summaries'],K['full summaries'],'--c5']])+B('Short history: it fits',[['everything',R['short everything'],K['short everything'],'--c2'],['5 rounds found',R['short pieces'],K['short pieces'],'--c1'],['all notes',R['short summaries'],K['short summaries'],'--c5']])})();
const all=()=>draws.forEach(f=>f());RD.onRender(all);RD.onResize(all);all();
})();
