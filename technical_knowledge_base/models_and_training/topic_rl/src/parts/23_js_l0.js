// ---- Reading tab, lesson 0: every figure is drawn from the course's world engine (window.RLW, window.RLWD; src/world/) at the measured width ----
(function(){
  if(!window.RLW||!window.RLWD||!document.getElementById('l0-dsup'))return;
  const W=RLW,D=RLWD,$=id=>document.getElementById(id),f=D.fmt;
  const g=W.stage1(),uni=W.uniform(g),VI=W.valueIteration(g,1),Vs=VI.V,piS=VI.pi,Qs=W.greedy(g,Vs,1).Q,Vr=W.evalExact(g,uni,1);
  const wd=el=>Math.max(200,Math.min(520,RD.width(el)));
  const nm=s=>W.cname(g,s),ix=n=>W.cidx(g,n);
  const draws=[];const reg=fn=>{draws.push(fn);fn()};
  RD.onRender(()=>draws.forEach(fn=>{try{fn()}catch(e){}}));RD.onResize(()=>draws.forEach(fn=>{try{fn()}catch(e){}}));
  const only=(cell,p)=>{const a=new Array(g.n).fill(null);a[ix(cell)]=p;return a};

  // 1. the same first move, two ways
  reg(()=>{const a=$('l0-dsup'),b=$('l0-drl');
    a.innerHTML=D.grid(g,{width:wd(a),maxCell:80,pi:only('a1',[0,1,0,1]),hl:['a1'],label:'The room, with a label at a1: right or down'});
    b.innerHTML=D.grid(g,{width:wd(b),maxCell:80,walk:['a1','a1','b1'],text:{a1:'−1',b1:'−1'},label:'The room: up from a1 bumps the wall for −1, right to b1 for −1'})});

  // 2. the loop, then one walk (a1 up, R, R, D, D, R, D)
  const WALK=['a1','a1','b1','c1','c2','c3','d3','d4'],ACTS=['up','right','right','down','down','right','down'];
  // step k of the list: the walk shown up to move m, and what the loop's arrows say
  const LS=[{m:-1},{m:-1,named:1},{m:1,t:0},{m:2,t:1},{m:3,t:2},{m:5,t:4},{m:6,t:5},{m:7,t:6},{m:7,end:1}];
  function loopSvg(w,k){const st=LS[k],h=118,bw=Math.min(130,w*.3),y0=36,bh=46,xa=8,xe=w-8-bw,mid=w/2;let s='';
    const box=(x,lab,sub)=>'<rect x="'+x+'" y="'+y0+'" width="'+bw+'" height="'+bh+'" rx="10" fill="var(--soft)" stroke="var(--line)"/>'+RD.t(x+bw/2,y0+20,lab,{a:'middle',w:600,fs:13})+RD.t(x+bw/2,y0+37,sub,{a:'middle',fs:12,fill:'var(--mute)'});
    s+=box(xa,'Agent','decides')+box(xe,'Environment','the room');
    const ar=(x1,y,x2,col)=>'<line x1="'+x1+'" y1="'+y+'" x2="'+x2+'" y2="'+y+'" stroke="'+col+'" stroke-width="2.5"/>'+'<path d="M'+x2+' '+y+'l'+(x2>x1?-8:8)+' -5v10z" fill="'+col+'"/>';
    s+=ar(xa+bw+4,y0+12,xe-4,'var(--c2)')+ar(xe-4,y0+bh-10,xa+bw+4,'var(--c3)');
    let top,bot;
    if(k===0){top='a move';bot='where it is now, and a reward'}
    else if(k===1){top='action Aₜ';bot='reward Rₜ₊₁, next state Sₜ₊₁'}
    else if(st.end){top='episode over';bot='7 rewards of −1: return −7'}
    else{const t=st.t,a=ACTS[t],s1=WALK[t],s2=WALK[t+1];top='t = '+t+': in '+s1+', A = '+a;bot='R = −1, now in '+s2}
    s+=RD.t(mid,y0+4,top,{a:'middle',fs:12.5,w:600,fill:'var(--c2)'})+RD.t(mid,y0+bh+16,bot,{a:'middle',fs:12.5,w:600,fill:'var(--c3)'});
    if(k===1)s+=RD.t(xa+bw/2,y0+bh+34,'sees state Sₜ',{a:'middle',fs:12,fill:'var(--mute)'});
    return '<svg class="l0-loopsvg" viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="The agent and environment loop">'+s+'</svg>'}
  let loopK=0;
  function drawLoop(k){loopK=k;const el=$('l0-loopf');if(!el)return;const w=Math.max(260,Math.min(560,RD.width(el))),st=LS[k];
    const grid=st.m<0?D.grid(g,{width:Math.min(w,380),maxCell:84,agent:'a1',label:'The room, the agent in a1'}):D.grid(g,{width:Math.min(w,380),maxCell:84,walk:WALK,walkUpto:st.m,hl:st.t===0?{a1:'var(--c2)'}:undefined,label:'The walk so far'});
    el.innerHTML=loopSvg(w,k)+grid}
  const loopA=RD.anim({card:'l0-loopc',ctl:'l0-loopk',n:LS.length,draw:drawLoop,list:'sx-l0-loop',ms:4200,label:'Step of the walk'});
  draws.push(()=>drawLoop(loopK));

  // 3. the return of the 6-move route, weighted by gamma^k
  let gam=1;
  function retDraw(){const el=$('l0-retf');if(!el)return;const w=Math.max(260,Math.min(560,RD.width(el))),n=6,h=200,L=40,R=10,T=26,B=40,bw=(w-L-R)/n;let s='',G=0,wk=1;const ws=[];
    for(let k=0;k<n;k++){ws.push(wk);G=G+wk*(-1);wk=wk*gam}
    s+='<line x1="'+L+'" y1="'+T+'" x2="'+(w-R)+'" y2="'+T+'" stroke="var(--line)"/>';
    s+=RD.t(L-6,T+4,'0',{a:'end',fs:11,fill:'var(--mute)'})+RD.t(L-6,h-B+4,'−1',{a:'end',fs:11,fill:'var(--mute)'});
    for(let k=0;k<n;k++){const x=L+k*bw+bw*.15,bh=(h-T-B)*ws[k];
      s+='<rect x="'+x.toFixed(1)+'" y="'+T+'" width="'+(bw*.7).toFixed(1)+'" height="'+bh.toFixed(1)+'" fill="var(--c1)" fill-opacity="'+(0.25+0.6*ws[k]).toFixed(2)+'" rx="3"/>';
      s+=RD.t(x+bw*.35,T+bh+14,'−'+W2(ws[k]),{a:'middle',fs:11,w:600});
      s+=RD.t(x+bw*.35,h-8,'R'+(k+1),{a:'middle',fs:11,fill:'var(--mute)'})}
    s+=RD.t(L,14,'each reward −1, weighted γ^k',{fs:12,fill:'var(--mute)'});
    el.innerHTML='<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="The six rewards of the shortest route and their weights">'+s+'</svg>';
    $('l0-retc').innerHTML='<b>The shortest route, 6 moves</b> (γ = '+gam+'): rewards −1 at steps 1 to 6, weighted '+ws.map(W2).join(', ')+'. Return <b>'+W2(G)+'</b>'+(gam===1?': nothing is discounted.':': the later moves cost less.')}
  function W2(v){return String(+v.toFixed(6)).replace('-','−')}
  RD.seg($('l0-retg'),m=>{gam=+m;retDraw()});reg(retDraw);

  // 4. two policies as arrows
  let pol='rand';
  function polDraw(){const el=$('l0-polf');if(!el)return;el.innerHTML=D.grid(g,{width:wd(el),maxCell:96,pi:pol==='rand'?uni:piS,label:pol==='rand'?'The random policy':'The shortest-route policy'});
    $('l0-polc').innerHTML=pol==='rand'?'<b>The random policy</b>: in every cell the four arrows are equal, π(up | <i>s</i>) = π(down | <i>s</i>) = π(left | <i>s</i>) = π(right | <i>s</i>) = 1/4 (a move into the wall stays put).':'<b>The shortest-route policy</b>: down or right wherever both lead towards d4 (two arrows: either one, a tie), down in column d, right in row 4. Every walk it makes from a1 takes 6 moves.'}
  RD.seg($('l0-polg'),m=>{pol=m;polDraw()});reg(polDraw);

  // 5. the walk widget: the random policy from a1, seed 2, the running average of the returns
  const EXACT=Vr[ix('a1')];let rng,rets,avgs,last,tot;
  function reset(){rng=W.rng(2);rets=[];avgs=[];last=null;tot=0}
  function walkN(k){for(let i=0;i<k;i++){const ep=W.episode(g,uni,rng),G=W.returns(ep,1)[0];rets.push(G);tot=tot+G;avgs.push(tot/rets.length);last=ep}walkDraw()}
  function walkDraw(){const el=$('l0-walkf');if(!el)return;const n=rets.length;
    el.innerHTML=last?D.grid(g,{width:Math.min(wd(el),300),maxCell:70,walk:last.s.map(nm),names:false,label:'The latest walk'}):D.grid(g,{width:Math.min(wd(el),300),maxCell:70,agent:'a1',label:'The room, no walk yet'});
    $('l0-walks').innerHTML=RD.stat('walks',String(n))+RD.stat('latest return',n?f(rets[n-1],0):'none')+RD.stat('average so far',n?f(avgs[n-1],2):'none')+RD.stat('exact value',f(EXACT,2));
    const sh=rets.slice(-10).map(x=>f(x,0));$('l0-walkr').innerHTML=n?'<b>Latest returns:</b> '+(n>10?'..., ':'')+sh.join(', '):'<b>No walks yet.</b> Press Walk once.';
    plot()}
  function plot(){const el=$('l0-walkp');if(!el)return;const w=Math.max(240,Math.min(520,RD.width(el))),h=180,L=44,R=12,T=12,B=34,n=avgs.length,nmax=Math.max(10,n);
    const lx=v=>L+(w-L-R)*Math.log10(v)/Math.log10(nmax);let lo=-120,hi=0;for(const a of avgs){if(a<lo)lo=Math.floor(a/20)*20;if(a>hi)hi=a}lo=Math.max(lo,-240);
    const ly=v=>T+(h-T-B)*(hi-Math.max(lo,Math.min(hi,v)))/(hi-lo);let s='';
    for(let v=0;v>=lo;v-=40){s+='<line x1="'+L+'" x2="'+(w-R)+'" y1="'+ly(v).toFixed(1)+'" y2="'+ly(v).toFixed(1)+'" stroke="var(--line)"/>'+RD.t(L-5,ly(v)+4,f(v,0),{a:'end',fs:11,fill:'var(--mute)'})}
    for(let p=1;p<=nmax;p*=10)s+=RD.t(lx(p),h-12,p>=1000?(p/1000)+'k':String(p),{a:'middle',fs:11,fill:'var(--mute)'});
    s+=RD.t((L+w-R)/2,h-2,'walks (log scale)',{a:'middle',fs:11,fill:'var(--mute)'});
    s+='<line x1="'+L+'" x2="'+(w-R)+'" y1="'+ly(EXACT).toFixed(1)+'" y2="'+ly(EXACT).toFixed(1)+'" stroke="var(--good)" stroke-dasharray="5 4" stroke-width="1.5"/>'+RD.t(w-R,ly(EXACT)-5,'exact −59.43',{a:'end',fs:11,fill:'var(--good)',w:600});
    if(n){let d='';const step=Math.max(1,Math.floor(n/400));for(let i=0;i<n;i+=step)d+=(d?'L':'M')+lx(i+1).toFixed(1)+' '+ly(avgs[i]).toFixed(1);d+='L'+lx(n).toFixed(1)+' '+ly(avgs[n-1]).toFixed(1);
      s+='<path d="'+d+'" fill="none" stroke="var(--acc)" stroke-width="2"/>'+'<circle cx="'+lx(n).toFixed(1)+'" cy="'+ly(avgs[n-1]).toFixed(1)+'" r="4" fill="var(--acc)"/>'}
    el.innerHTML='<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="The running average of the returns">'+s+'</svg>'}
  reset();
  $('l0-w1').onclick=()=>walkN(1);$('l0-w10').onclick=()=>walkN(10);$('l0-w1k').onclick=()=>walkN(1000);$('l0-w0').onclick=()=>{reset();walkDraw()};
  reg(walkDraw);

  // 6. values under the two policies
  let vp='best';
  function valDraw(){const el=$('l0-valf');if(!el)return;const V=vp==='rand'?Vr:Vs;
    el.innerHTML=D.grid(g,{width:wd(el),maxCell:96,V,vDigits:2,label:vp==='rand'?'Values under the random policy':'Values under the shortest-route policy'});
    const L=['a1','b1','c1','d1','a2','b2','c2','d2','a3','b3','c3','d3','a4','b4','c4'].map(c=>c+' '+f(V[ix(c)],2)).join(', ');
    $('l0-valc').innerHTML='<b>'+(vp==='rand'?'The random policy':'The shortest-route policy')+'</b>: the number in each cell is its value <i>V</i><sub>π</sub>(<i>s</i>), the average return of walks from that cell (γ = 1, −1 per move); darker is better. '+L+'.'}
  RD.seg($('l0-valg'),m=>{vp=m;valDraw()});reg(valDraw);

  // 7. Q* at the edges
  reg(()=>{const el=$('l0-qf');el.innerHTML=D.grid(g,{width:wd(el),maxCell:110,Q:Qs,qDigits:0,hl:['a1'],label:'The optimal action values'})});
  {const t=$('l0-qt');if(t)t.innerHTML='<table class="l0-t"><tr><th>Cell</th><th>up</th><th>down</th><th>left</th><th>right</th></tr>'+g.live.map(c=>'<tr><td>'+nm(c)+'</td>'+Qs[c].map(q=>'<td>'+f(q,0)+'</td>').join('')+'</tr>').join('')+'</table>'}

  // 8. the route as tokens
  const TOK=['R','R','R','D','D','D','END'],UP=[0,1,3,6,7];let llmK=0;
  function drawLlm(k){llmK=k;const el=$('l0-llmf');if(!el)return;const w=Math.max(260,Math.min(520,RD.width(el)));
    el.innerHTML=D.route({width:w,tokens:TOK,upto:UP[k],maxCell:56,mapWidth:Math.min(w,260)})+'<p class="l0-cap" style="text-align:center"><b>State:</b> the prompt (the map)'+(UP[k]?' + '+TOK.slice(0,UP[k]).join(' '):', nothing written yet')+(k===4?' &nbsp; <b>Reward: 1</b>':'')+'</p>'}
  RD.anim({card:'l0-llmc',ctl:'l0-llmk',n:UP.length,draw:drawLlm,list:'sx-l0-llm',ms:4200,label:'Token step'});
  draws.push(()=>drawLlm(llmK));
})();
