// ---- Lesson 5's Advanced tab: the queue explorer (A2), the Erlang C table (A3) and the pool run's table (A7).
// The explorer's maths is the same as src/code/l5_theory.py (Erlang C; times (1 + cs^2) / 2 when cs != 1).
(function(){
if(!window.LQ||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.LQ;
const reg=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(f);
  let t=0;addEventListener('resize',()=>{const a=$('t-adv');if(!a||a.hidden)return;clearTimeout(t);t=setTimeout(f,60)})};
function erlangC(c,a){let s=0,term=1;for(let k=0;k<c;k++){if(k>0)term*=a/k;s+=term}const top=term*a/c*c/(c-a);return top/(s+top)}
function meanW(c,rho,S,cs){const a=c*rho,C=erlangC(c,a),Wq=C*S/(c*(1-rho));return Wq*(1+cs*cs)/2+S}
function explorer(){const el=$('lqx-fig');if(!el)return;const c=+$('lqx-c').value,cs=+$('lqx-cv').value,S=+$('lqx-s').value;$('lqx-sv').textContent=S.toFixed(2);
  const pts=[];for(let r=0.02;r<=0.981;r+=0.01)pts.push([r,meanW(c,r,S,cs)]);
  const series=[{name:'mean time in the system, W',c:'var(--acc)',points:pts,dots:false}];
  if(c===1){const k=D.knee,sc=S/D.S;series.push({name:'the app, measured mean (run (b), scaled to S)',c:'var(--bad)',points:k.poisson_mean.map(p=>[p[0],(p[1]-D.offset)*sc])})}
  const ymax=Math.max(4*S,Math.min(meanW(c,0.95,S,cs)*1.1,200*S));
  SWWD.draw(el,'latencyLoad',{series:series,xRange:[0,1],yRange:[0,ymax],yLabel:'mean time W, ms'});
  const at=u=>meanW(c,u,S,cs);
  $('lqx-cap').textContent=c+' server'+(c>1?'s':'')+', c_s = '+cs+', S = '+S.toFixed(2)+' ms: W = '+at(0.5).toFixed(1)+' ms at 50%, '+at(0.8).toFixed(1)+' at 80%, '+at(0.9).toFixed(1)+' at 90%, '+at(0.95).toFixed(1)+' at 95% ('+(cs===1?'exact M/M/'+c:(c===1?'exact, Pollaczek-Khinchine':'approximate, Allen-Cunneen'))+'). '+(c===1?'Dots: the app measured, its fixed 0.45 ms removed.':'');
  // the 60 to 80% zone, shaded behind the curves (the plot area is the clip rectangle latencyLoad draws)
  const svg=el.querySelector('svg'),plot=svg&&svg.querySelector('clipPath rect');
  if(plot){const x=+plot.getAttribute('x'),w=+plot.getAttribute('width'),r=document.createElementNS('http://www.w3.org/2000/svg','rect');
    r.setAttribute('x',x+w*0.6);r.setAttribute('y',plot.getAttribute('y'));r.setAttribute('width',w*0.2);r.setAttribute('height',plot.getAttribute('height'));
    r.setAttribute('fill','var(--dim)');r.setAttribute('opacity','0.35');const g=svg.querySelector('g');if(g)g.insertBefore(r,g.firstChild)}}
if($('lqx-fig')){['lqx-c','lqx-cv'].forEach(id=>$(id).addEventListener('change',explorer));$('lqx-s').addEventListener('input',explorer);reg(explorer)}
function erl(){const el=$('lqa-erl');if(!el||!D.erl)return;const us=['0.5','0.7','0.8','0.9','0.95'];
  let h='<div class="tw"><table class="dl-t"><tr><th>Servers c</th>'+us.map(u=>'<th>'+Math.round(u*100)+'%: P(wait), mean, p99</th>').join('')+'</tr>';
  Object.keys(D.erl).forEach(c=>{h+='<tr><td>'+c+'</td>'+us.map(u=>{const x=D.erl[c][u];return '<td class="n">'+Math.round(x.p_wait*100)+'%, '+x.mean.toFixed(2)+', '+x.p99.toFixed(2)+'</td>'}).join('')+'</tr>'});
  el.innerHTML=h+'</table></div>'}
erl();
function poolTab(){const el=$('lqa-pool');if(!el||!D.pooltab)return;el.innerHTML='<div class="tw">'+D.pooltab+'</div>'}
poolTab();
})();
