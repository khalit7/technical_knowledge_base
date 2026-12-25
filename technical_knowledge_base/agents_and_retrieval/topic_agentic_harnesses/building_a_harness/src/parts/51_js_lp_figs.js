// ---- the lesson's own figures: the loop lap by lap, the limit on calls (data: window.LP, written by build_lesson.py) ----
(function(){
  const D=window.LP,esc=RD.esc,$=id=>document.getElementById(id);if(!D)return;
  // section 1: the list of messages grows, lap by lap
  const M=D.lap.messages,S=D.lap.steps,C={u:'var(--c4)',s:'var(--c6)',m:'var(--c1)',r:'var(--c5)'};
  const paint=i=>{const s=S[i];
    $('lp-lap-fig').innerHTML='<div class="lp-do" style="border-left:4px solid '+(s.end?'var(--c1)':'var(--mute)')+'"><b>'+esc(s.head)+'</b><br>'+esc(s.say)+'</div><div class="lp-lapbar"><span style="width:'+(100*s.tokens/S[S.length-1].tokens)+'%"></span><b>'+(s.tokens?s.tokens.toLocaleString('en')+' tokens read for this reply':'nothing read yet')+'</b></div><div class="lp-msgs">'+
      M.map((m,k)=>k>=s.shown?'':'<div class="'+(k>=s.from?'hot rd-new':'old')+'" style="--k:'+C[m.k]+'"><span class="k">'+(k+1)+' '+esc(m.who)+'</span>'+(k>=s.from?'<pre>'+esc(m.text)+'</pre>':'<span class="m">'+esc(m.short)+'</span>')+'</div>').join('')+'</div>'};
  let held=0;const hold=()=>{const f=$('lp-lap-fig');f.style.minHeight='';let h=0;for(let i=0;i<S.length;i++){paint(i);h=Math.max(h,f.offsetHeight)}if(h)f.style.minHeight=h+'px'};
  const draw=i=>{const w=$('lp-lap-fig').clientWidth;if(w!==held){held=w;hold()}paint(i)};
  RD.anim({card:'lp-lap-card',ctl:'lp-lap-ctl',n:S.length,draw,ms:4600,label:'Lap of the loop',list:'sx-lplap'});
  // section 4: the same tries cut at any limit. cuts[c-1]=[solved and ended by the model, solved but cut, wrong and ended by the model, cut and not solved, other solved, other not solved, tokens read in all, calls]
  const T=D.cuts,N=230,NAMES=['solved, the model ended it','solved, the program ended it','not solved, the model ended it','not solved, stopped by the limit','not solved, no room left or a reply cut'];
  const parts=c=>{const r=T[c-1];return [r[0],r[1]+r[4],r[2],r[3],r[5]]},COL=['var(--good)','color-mix(in srgb,var(--good) 45%,var(--card))','var(--bad)','var(--dim)','var(--mute)'];
  const cut=()=>{const c=+$('lp-cut-s').value,el=$('lp-cut-fig'),w=RD.width(el),L=30,R=8,H=190,top=8,x=v=>L+(w-L-R)*(v-1)/59,y=v=>top+H*(1-v/N);let g='';
    const below=c=>{const p=parts(c),o=[0];p.forEach(v=>o.push(o[o.length-1]+v));return o},B=T.map((_,i)=>below(i+1));
    COL.forEach((col,k)=>{g+='<path d="M'+B.map((b,i)=>x(i+1).toFixed(1)+' '+y(b[k+1]).toFixed(1)).join('L')+'L'+B.map((b,i)=>x(i+1).toFixed(1)+' '+y(b[k]).toFixed(1)).reverse().join('L')+'Z" fill="'+col+'"/>'});
    [0,115,230].forEach(v=>{g+=RD.t(L-5,y(v)+4,v,{a:'end',fs:11,fill:'var(--mute)'})});[1,10,20,30,40,50,60].forEach(v=>{g+=RD.t(x(v),top+H+16,v,{a:v===60?'end':'middle',fs:11,fill:'var(--mute)'})});
    g+=RD.t(L+(w-L-R)/2,top+H+33,'most calls allowed',{a:'middle',fs:12,fill:'var(--ink)'})+'<path d="M'+x(c)+' '+top+'V'+(top+H)+'" stroke="var(--ink)" stroke-width="2"/><circle cx="'+x(c)+'" cy="'+y(parts(c)[0]+parts(c)[1])+'" r="5" fill="var(--card)" stroke="var(--ink)" stroke-width="2"/>';
    el.innerHTML=RD.svg(w,top+H+40,g,'How 230 tries end at each limit on calls');
    const p=parts(c),s=p[0]+p[1];$('lp-cut-v').textContent=c;
    $('lp-cut-out').innerHTML='<div><div class="k">solved, of 230</div><div class="v">'+s+'</div></div><div><div class="k">tokens read, all tries</div><div class="v">'+(T[c-1][6]/1e6).toFixed(1)+' million</div></div>';
    $('lp-cut-key').innerHTML=NAMES.map((n,k)=>'<li><i style="background:'+COL[k]+'"></i><b>'+p[k]+'</b> '+n+'</li>').join('')};
  // section 6: tokens read against calls
  const tok=()=>{const el=$('lp-tok-fig'),w=RD.width(el),B=D.tok,L=92,R=66,top=22,step=38,m=Math.max(...B.map(b=>b[2]));let g=RD.t(0,12,'calls in the try',{fs:12,fill:'var(--mute)'})+RD.t(L,12,'tokens read',{fs:12,fill:'var(--mute)'});
    B.forEach(([name,n,v],i)=>{const y=top+i*step,bw=Math.max(2,(w-L-R)*v/m);g+=RD.t(0,y+18,name,{fs:13,w:600,fill:'var(--ink)'})+'<rect x="'+L+'" y="'+(y+3)+'" width="'+bw+'" height="22" rx="4" fill="var(--c1)"/>'+RD.t(L+bw+6,y+19,Math.round(v/1000)+',000',{fs:12.5,fill:'var(--ink)'})});
    el.innerHTML=RD.svg(w,top+B.length*step+2,g,'Tokens read by tries of different length')};
  RD.onRender(tok);RD.onResize(tok);tok();
  $('lp-cut-s').addEventListener('input',cut);RD.onRender(cut);RD.onResize(cut);cut();
})();
