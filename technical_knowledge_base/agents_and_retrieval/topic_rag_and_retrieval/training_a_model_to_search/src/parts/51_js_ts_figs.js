// ---- the lesson's figures; all numbers from TSD (50_js_ts_data.js) ----
(function(){
const $=id=>document.getElementById(id);if(!$('ts-stf')||!window.TSD)return;
const D=TSD,draws=[],draw=f=>draws.push(f),all=()=>draws.forEach(f=>f());
const num=v=>v===0?'0':(v<0?'−':'')+Math.abs(v).toFixed(1);
// section 2: one training step, 18 questions x 8 tries; colours: reward in --c5, advantage in --good / --c2
(function(){const mem=[['weights','1.5 billion fixed, 37 million in training'],['18 questions','with right answers'],['144 tries','every token, and who wrote it'],['144 rewards','one number each'],['144 advantages','one number each'],['gradient','one per trained weight']];
  const S=[[1,2,0,0,0,0],[1,1,2,0,0,0],[1,1,1,2,0,0],[1,1,1,1,2,0],[2,1,1,1,1,2],[1,3,3,3,3,3]]; // 0 not there, 1 there, 2 made now, 3 thrown away now
  const say=['18 questions are drawn. No tries yet.','144 tries, each with its own searches. Nobody has judged them yet.','The program marks them. 1.1: right, and in the tags. 0.1: only the tags are right. 0: not even those.','Green: better than the row\'s average. Red: worse. Pale: the whole row was equal.','Green tries become likelier, red ones less likely, in one update of the adapter.','Only the weights go into the next step (with the optimiser\'s averages).'];
  const mix=(c,p)=>'color-mix(in srgb,var('+c+') '+Math.round(p)+'%,var(--card))';
  const grid=i=>{let s='<div class="ts-gr">';D.rewards.forEach((r,q)=>{const eq=Math.max(...r)-Math.min(...r)<1e-9;s+='<b>'+(q+1)+'</b>'+r.map((v,k)=>{const a=D.adv[q][k];
    if(i===0||i===5)return '<i style="background:var(--card);border:1px dashed var(--line)"></i>';if(i===1)return '<i style="background:'+mix('--c1',38)+'"></i>';
    if(i===2)return '<i style="background:'+mix('--c5',8+60*v/1.1)+'">'+num(v)+'</i>';
    return '<i style="background:'+(eq?'var(--soft)':a>0?mix('--good',14+26*Math.min(2.5,a)):mix('--c2',14+26*Math.min(2.5,-a)))+'">'+(i===3?(eq?'0':num(a)):(eq?'':a>0?'▲':'▼'))+'</i>'}).join('')});return s+'</div>'};
  RD.anim({card:'ts-st',ctl:'ts-stk',n:6,ms:6500,list:'sx-tsst',label:'One training step',draw:i=>{$('ts-stf').innerHTML='<div class="ts-say">'+say[i]+'</div>'+grid(i)+'<div class="ts-keep">'+mem.map((x,k)=>'<div class="s'+S[i][k]+'"><b>'+x[0]+'</b><span>'+x[1]+'</span></div>').join('')+'</div>'}})})();
// sections 4 and 5: searches for each try, step by step
const curve=(el,L,n)=>{const W=RD.width(el),H=Math.round(Math.min(330,Math.max(260,W*.62))),l=30,r=n>20?74:78,t=24,b=44,X=i=>l+(W-l-r)*(i-1)/(n-1),Y=v=>t+(H-t-b)*(1-v/4.1);let s=RD.t(2,12,'searches for each try',{fill:'var(--mute)'});
  for(const v of [0,1,2,3,4])s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-8,Y(v)+4,v,{a:'end',fill:'var(--mute)'});
  for(const i of (n===20?[1,5,10,15,20]:n===150?[1,50,100,150]:[1,50,100,150,200,250]))s+=RD.t(X(i),H-b+19,i,{a:'middle',fill:'var(--mute)'});s+=RD.t((l+W-r)/2,H-5,'training step',{a:'middle',fill:'var(--mute)'});
  L.forEach(o=>{const v=o.v.slice(0,n);s+='<path d="'+v.map((y,i)=>(i?'L':'M')+X(i+1).toFixed(1)+' '+Y(y).toFixed(1)).join('')+'" fill="none" stroke="'+o.c+'" stroke-width="'+(o.thin?1.5:2.6)+'"'+(o.thin?' opacity=".6"':'')+'/>';
    if(o.thin)s+='<circle cx="'+X(v.length)+'" cy="'+Y(v[v.length-1])+'" r="3" fill="'+o.c+'"/>';else s+=RD.t(W-r+7,Y(v[v.length-1])+(o.dy||4),o.n,{fill:o.c,w:650,fs:13})});
  el.innerHTML='<div class="hl">'+RD.svg(W,H,s,'Searches for each try against the training step')+'</div>'};
const two=(seg,fig,a,b,ca,cb)=>{let n=20;const go=()=>curve($(fig),[{v:D.first[b],c:cb,thin:1},{v:D.last[a],c:ca,n:'run 1'},{v:D.last[b],c:cb,n:'run 2'}],n);RD.seg($(seg),x=>{n=+x;go()});draw(go)};
two('ts-pzc','ts-pzf','p1','a2','var(--c1)','var(--c2)');two('ts-czc','ts-czf','b1','b2','var(--c1)','var(--c2)');
// section 5: the same eight tries under both rewards
(function(){const B=D.brisco,ax=a=>{const w=Math.min(50,24*Math.abs(a));return '<div class="ax"><i style="'+(a>0?'left:50%':'right:50%')+';width:'+w+'%;background:var(--'+(a>0?'good':'c2')+')"></i></div>'};
  $('ts-puf').innerHTML='<div class="ts-push"><span></span><span class="hd">what it did</span><span class="hd">plain reward</span><span class="hd">with coverage</span>'+B.searches.map((n,i)=>'<b>'+(i+1)+'</b><span>'+n+(n===1?' search':' searches')+', found '+2*B.coverage[i]+'; '+(D.answers[i]===null?(i===5?'gave up':'no answer'):'wrong, in tags')+'</span>'+ax(B.plain_advantage[i])+ax(B.both_advantage[i])).join('')+'</div>'})();
RD.onRender(all);RD.onResize(all);all();
})();
