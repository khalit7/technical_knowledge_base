// ---- lesson 0: the figures of the Reading tab, drawn with the world's helpers (PTW); data in 22_js_l0_data.js ----
(function(){
const G=window.L0D,D=window.PTW,el=id=>document.getElementById(id),W=e=>RD.width(e),t=D.text;if(!G||!el('l0-mf'))return;
D.style();   // the strip and the course map are plain HTML: their look comes from here
const val=s=>{const [a,b]=s.split('/').map(Number);return b?a/b:a};

// 1. one row of scores becomes probabilities. The rows still to come are drawn empty
const SAY=["The row of 'e': three scores.",'exp makes every score positive: 1, 6, 3.','Divided by their sum, 10: 0.1, 0.6, 0.3.',"The guess: 'h', with probability 0.6."];
function model(i){const e=el('l0-mf'),w=Math.min(520,W(e)),L=w<400?82:110,cw=(w-L-4)/3,sum=G.exps[0].reduce((a,b)=>a+b,0),rows=[['score',G.table[0].map(v=>v.toFixed(4)),'--c1',0],['exp(score)',G.exps[0].map(String),'--c4',1],['probability',G.exps[0].map(v=>(v/sum).toFixed(1)),'--good',2]];let g='',y=30;
  G.chars.forEach((c,j)=>{g+=t(L+(j+.5)*cw,18,"next: '"+c+"'",{a:'middle',fs:13,w:600,fill:'var(--mute)'})});
  rows.forEach(([n,v,c,at])=>{const on=i>=at;g+=t(2,y+25,n,{fs:13,w:600,fill:on?'var(--ink)':'var(--mute)'});v.forEach((s,j)=>{const hot=i===3&&at===2&&j===1;g+='<rect x="'+(L+j*cw+3)+'" y="'+y+'" width="'+(cw-6)+'" height="38" rx="7" fill="'+(on?'color-mix(in srgb,var('+c+') '+(hot?45:18)+'%,var(--card))':'none')+'" stroke="var('+(on?c:'--dim')+')"'+(on?(hot?' stroke-width="2.5"':''):' stroke-dasharray="4 4"')+'/>';if(on)g+=t(L+(j+.5)*cw,y+24,s,{a:'middle',fs:15,w:hot?700:600})});y+=62;
    if(at<2)g+=t(L+1.5*cw,y-8,at?'divide by 1 + 6 + 3 = 10':'e to the power of the score',{a:'middle',fs:12.5,fill:i>at?'var(--ink)':'var(--mute)'})});
  e.innerHTML=D.svg(w,y-18,g,SAY[i]);el('l0-mn').textContent=SAY[i]}

// 2. the loss of each pair, and the mean
function loss(){const e=el('l0-lf'),w=Math.min(560,W(e)),n=G.losses.length,cw=(w-4)/n,H=170,top=24,Y=v=>top+H-v/2.4*H,fs=w<420?11.5:13;let g='';
  G.losses.forEach((v,i)=>{const x=2+i*cw,c=x+cw/2;g+='<rect x="'+(x+cw*.14)+'" y="'+Y(v)+'" width="'+cw*.72+'" height="'+(top+H-Y(v))+'" rx="4" fill="color-mix(in srgb,var(--c1) 34%,var(--card))" stroke="var(--c1)"/>'+t(c,top+H-9,v.toFixed(2),{a:'middle',fs,w:600})+
    t(c,top+H+18,G.x[i]+' \u2192 '+G.y[i],{a:'middle',fs:fs+1,w:600})+t(c,top+H+36,String(+val(G.p[i]).toFixed(3)),{a:'middle',fs})});
  g+='<line x1="2" x2="'+(w-2)+'" y1="'+Y(G.mean)+'" y2="'+Y(G.mean)+'" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="6 4"/>'+t(2,top+H+56,'in the bar: the loss; below: the pair, its probability',{fs:12,fill:'var(--mute)'});
  e.innerHTML=D.svg(w,top+H+62,g,'The losses of the eight pairs: '+G.losses.join(', ')+'; their mean is '+G.mean)}

// 7. hand slopes against backward(), one table and two
function cloud(){const e=el('l0-xf'),w=W(e),two=w>=440,pw=two?(w-16)/2:Math.min(w,360),R=430000,h=pw,b=(d,title,ox,oy)=>{const X=v=>ox+pw/2+v/R*(pw/2-10),Y=v=>oy+24+h/2-v/R*(h/2-10);let g=t(ox+2,oy+14,title,{fs:13,w:700});
    g+='<rect x="'+(ox+1)+'" y="'+(oy+24)+'" width="'+(pw-2)+'" height="'+h+'" rx="6" fill="none" stroke="var(--line)"/><line x1="'+X(-R)+'" x2="'+X(R)+'" y1="'+Y(0)+'" y2="'+Y(0)+'" stroke="var(--dim)"/><line x1="'+X(0)+'" x2="'+X(0)+'" y1="'+Y(-R)+'" y2="'+Y(R)+'" stroke="var(--dim)"/><line x1="'+X(-R)+'" x2="'+X(R)+'" y1="'+Y(-R)+'" y2="'+Y(R)+'" stroke="var(--ink)" stroke-dasharray="5 4"/>';
    d[0].forEach((v,i)=>{const q=d[1][i],wrong=ox+oy>0&&Math.sign(v)!==Math.sign(q);g+='<circle cx="'+X(q).toFixed(1)+'" cy="'+Y(v).toFixed(1)+'" r="2.2" fill="var('+(wrong?'--bad':'--c1')+')" fill-opacity=".55"/>'});
    return g+t(ox+pw-6,oy+20+h,'backward()',{a:'end',fs:12,fill:'var(--mute)'})+t(X(0)+5,oy+38,'NumPy lines',{fs:12,fill:'var(--mute)'})};
  e.innerHTML=D.svg(two?w:pw,two?h+28:2*h+66,b(G.scatter.one,'one table',0,0)+b(G.scatter.two,'two tables',two?pw+16:0,two?0:h+38),'Slopes from the NumPy lines against slopes from backward(): on the diagonal with one table, scattered with two')}

const still=()=>{loss();cloud()};still();RD.onRender(still);
const k=RD.anim({card:'l0-mc',ctl:'l0-mk',n:4,ms:4600,label:'Step from scores to a guess',list:'sx-l0-m',draw:model});
RD.onResize(()=>{still();k.redraw()});

// a part in the strip opens its card on the course map, from any tab
el('l0-strip').addEventListener('click',e=>{const a=e.target.closest('a');if(!a)return;e.preventDefault();
  const to=el(a.getAttribute('href').slice(1)),b=document.querySelector('#tabs button[data-t="t-read"]');if(b.getAttribute('aria-selected')!=='true')b.click();to.scrollIntoView({block:'start'})});
})();
