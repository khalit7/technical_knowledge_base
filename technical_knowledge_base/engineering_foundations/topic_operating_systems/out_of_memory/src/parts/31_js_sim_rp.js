// ---- Advanced A2 (from the course's start page): shared helpers. A step-animation controller like RD.anim (play, pause, step, scrub,
// speed), but registered on t-adv: it animates only while its card is on screen in the visible tab, and
// never on its own: since 2026-10-24 it waits on its step until the reader presses play or steps (no autoplay on scroll or on a mode switch). ----
window.SIMA=(function(){
  const RM=!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const onRender=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(f)};
  const tabVisible=()=>{const t=document.getElementById('t-adv');return t&&!t.hidden};
  // o: {card, ctl, n, draw(i), ms, label}
  function anim(o){
    const card=document.getElementById(o.card),ctl=document.getElementById(o.ctl);
    const st={i:0,n:o.n,play:false,timer:0,vis:false,started:false,spd:1};const pid=o.ctl+'-';
    ctl.classList.add('sim-anctl');
    ctl.innerHTML='<button id="'+pid+'b" aria-label="Previous step" title="Previous step">&#9664;&#9664;</button>'+
      '<button id="'+pid+'p" aria-label="Play">&#9654; Play</button>'+
      '<button id="'+pid+'f" aria-label="Next step" title="Next step">&#9654;&#9654;</button>'+
      '<input type="range" id="'+pid+'s" min="0" max="'+Math.max(0,st.n-1)+'" value="0" step="1" aria-label="'+(o.label||'Step')+'">'+
      '<label class="small">Speed <select id="'+pid+'v"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option><option value="4">4×</option></select></label>';
    const $=s=>document.getElementById(pid+s);
    function show(){const sc=$('s');sc.max=Math.max(0,st.n-1);sc.value=st.i;o.draw(st.i)}
    const live=()=>st.vis&&!document.hidden&&tabVisible()&&card.offsetParent!==null;
    function tick(){st.timer=0;if(!st.play||!live())return;
      if(st.i>=st.n-1){setPlay(false);return}st.i++;show();if(st.i>=st.n-1){setPlay(false);return}
      st.timer=setTimeout(tick,(o.ms||900)/st.spd)}
    function kick(){if(st.play&&live()&&!st.timer)st.timer=setTimeout(tick,(o.ms||900)/st.spd);else if(!live()&&st.timer){clearTimeout(st.timer);st.timer=0}}
    function setPlay(p){st.play=p;$('p').innerHTML=p?'&#10073;&#10073; Pause':'&#9654; Play';$('p').setAttribute('aria-label',p?'Pause':'Play');
      if(!p&&st.timer){clearTimeout(st.timer);st.timer=0}if(p&&st.i>=st.n-1){st.i=0;show()}kick()}
    $('p').addEventListener('click',()=>setPlay(!st.play));
    $('f').addEventListener('click',()=>{setPlay(false);st.i=Math.min(st.n-1,st.i+1);show()});
    $('b').addEventListener('click',()=>{setPlay(false);st.i=Math.max(0,st.i-1);show()});
    $('s').addEventListener('input',e=>{setPlay(false);st.i=+e.target.value;show()});
    $('v').addEventListener('change',e=>{st.spd=+e.target.value});
    if('IntersectionObserver' in window){new IntersectionObserver(es=>{st.vis=es[es.length-1].isIntersecting;
      if(st.vis&&!st.started&&tabVisible()&&card.offsetParent){st.started=true}kick()},{threshold:.2}).observe(card)}else st.vis=true;
    document.addEventListener('visibilitychange',kick);
    onRender(()=>{show();kick()});
    show();
    return{reset(n,i){setPlay(false);st.n=Math.max(1,n);st.i=i==null?0:Math.max(0,Math.min(st.n-1,i));show()},
      go(i){setPlay(false);st.i=Math.max(0,Math.min(st.n-1,i));show()},redraw(){o.draw(st.i)},
      play(){},get i(){return st.i},get n(){return st.n}};
  }
  const width=el=>{const w=el&&el.clientWidth;return w&&w>40?w:Math.max(280,Math.min(860,(document.documentElement.clientWidth||900)-60))};
  const svg=(w,h,body,label)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+esc(label||'')+'">'+body+'</svg>';
  const T=(x,y,s,o)=>{o=o||{};return'<text x="'+x+'" y="'+y+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' font-size="'+(o.fs||11)+'"'+(o.fill?' fill="'+o.fill+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+s+'</text>'};
  const R=(x,y,w,h,f,o)=>{o=o||{};return'<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+Math.max(0,h)+'" fill="'+f+'"'+(o.rx!=null?' rx="'+o.rx+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'/>'};
  const seg=(el,f)=>el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b||!el.contains(b))return;el.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));f(b.dataset.m)});
  let rs=[];addEventListener('resize',()=>{if(!tabVisible())return;clearTimeout(rs.t);rs.t=setTimeout(()=>rs.forEach(f=>{try{f()}catch(e){}}),80)});
  const onResize=f=>rs.push(f);
  const fmt=(x,d)=>(x==null||!isFinite(x))?'n/a':(+x).toFixed(d==null?1:d);
  const JOBCOL=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)'];
  // predict-then-reveal: el holds .sim-q blocks with data-ans; buttons inside with data-k
  function drills(root){root.querySelectorAll('.sim-q').forEach(q=>{q.addEventListener('click',e=>{const b=e.target.closest('button[data-k]');if(!b)return;
    q.querySelectorAll('button[data-k]').forEach(x=>{x.disabled=true;x.classList.toggle('sim-right',x.dataset.k===q.dataset.ans);x.classList.toggle('sim-wrong',x===b&&x.dataset.k!==q.dataset.ans)});
    const r=q.querySelector('.sim-reveal');if(r)r.hidden=false;
    const v=q.querySelector('.sim-verdict');if(v)v.textContent=b.dataset.k===q.dataset.ans?'Right.':'Not quite.'})})}
  return{RM,esc,anim,width,svg,T,R,seg,onRender,onResize,fmt,JOBCOL,drills};
})();
(function(){
const SC={};
SC.mulberry32=function(seed){let a=seed>>>0;return function(){a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}};
SC.randRefs=function(seed,n,maxpage){const r=SC.mulberry32(seed),o=[];for(let i=0;i<n;i++)o.push(Math.floor(r()*(maxpage+1)));return o};
SC.replace=function(refs,frames,policy){let mem=[],use={},hand=0;const seq=[];
  for(let i=0;i<refs.length;i++){const p=refs[i];
    if(mem.indexOf(p)>=0){if(policy==='LRU'){mem.splice(mem.indexOf(p),1);mem.push(p)}use[p]=1;seq.push({hit:true,mem:mem.slice(),evict:null,hand});continue}
    let victim=null;
    if(mem.length===frames){
      if(policy==='FIFO'||policy==='LRU')victim=mem.shift();
      else if(policy==='OPT'){let best=-1,bi=-1;for(let k=0;k<mem.length;k++){let nxt=refs.length;for(let f=i+1;f<refs.length;f++)if(refs[f]===mem[k]){nxt=f;break}if(nxt>=best){best=nxt;bi=k}}victim=mem.splice(bi,1)[0]}
      else if(policy==='CLOCK'){while(use[mem[hand]]){use[mem[hand]]=0;hand=(hand+1)%frames}victim=mem[hand];delete use[victim];mem[hand]=p;use[p]=1;hand=(hand+1)%frames;
        seq.push({hit:false,mem:mem.slice(),evict:victim,hand});continue}}
    if(policy==='CLOCK'){mem.push(p);use[p]=1;hand=mem.length%frames;seq.push({hit:false,mem:mem.slice(),evict:victim,hand});continue}
    mem.push(p);seq.push({hit:false,mem:mem.slice(),evict:victim,hand})}
  const hits=seq.filter(s=>s.hit).length;return{hits,misses:refs.length-hits,seq}};
const A=window.SIMA,$=id=>document.getElementById(id);if(!$('sim-rp-card'))return;
const RP={refs:'ostep',fr:3,pol:'FIFO'};
const REFS={ostep:[0,1,2,0,1,3,0,3,1,2,1],belady:[1,2,3,4,1,2,5,1,2,3,4,5],loop:[0,1,2,3,4,0,1,2,3,4,0,1,2,3,4],rand:SC.randRefs(4,20,7)};
let rres=null;
function rpCompute(){rres=SC.replace(REFS[RP.refs],RP.fr,RP.pol);rp.reset(REFS[RP.refs].length,REFS[RP.refs].length-1);rpAll()}
function rpDraw(i){if(!rres)return;const refs=REFS[RP.refs],n=refs.length,el=$('sim-rp-svg'),W=Math.max(280,Math.min(760,A.width(el))),x0=46,cw=Math.min(34,(W-x0-4)/n),rh=18;let o='';
  o+=A.T(x0-6,13,'access',{a:'end',fs:10,fill:'var(--mute)'});for(let f=0;f<RP.fr;f++)o+=A.T(x0-6,18+(f+1)*rh,'frame '+(f+1),{a:'end',fs:10,fill:'var(--mute)'});
  o+=A.T(x0-6,18+(RP.fr+1)*rh+12,'result',{a:'end',fs:10,fill:'var(--mute)'});
  for(let k=0;k<n;k++){const x=x0+k*cw,on=k<=i,s=rres.seq[k];o+=A.T(x+cw/2,13,String(refs[k]),{a:'middle',fs:11,w:k===i?700:400,fill:on?'var(--ink)':'var(--mute)'});
    if(!on)continue;
    for(let f=0;f<RP.fr;f++){const y=18+f*rh+4,v=s.mem[f];const isNew=!s.hit&&v===refs[k];
      o+=A.R(x+1,y,cw-2,rh-2,isNew?'var(--hl)':(s.hit&&v===refs[k]?'var(--open2)':'var(--soft)'),{st:k===i?'var(--ink)':'var(--line)'});if(v!=null)o+=A.T(x+cw/2,y+12,String(v),{a:'middle',fs:10.5})}
    o+=A.T(x+cw/2,18+(RP.fr+1)*rh+12,s.hit?'hit':'miss',{a:'middle',fs:Math.min(10,cw*0.38),fill:s.hit?'var(--good)':'var(--bad)'})}
  el.innerHTML=A.svg(W,18+(RP.fr+1)*rh+22,o,'Frames after each access');
  const s=rres.seq[i];let h=0;for(let k=0;k<=i;k++)h+=rres.seq[k].hit?1:0;
  $('sim-rp-cap').innerHTML='Access '+(i+1)+': page '+refs[i]+' is '+(s.hit?'<b>in memory (hit)</b>':'<b>not in memory (page fault)</b>'+(s.evict!=null?'; '+RP.pol+' evicts page '+s.evict:'; a frame is still free'))+'. Hits so far: '+h+' of '+(i+1)+'.'+(RP.pol==='OPT'&&s.evict!=null?' <span class="mute">(OPT looked ahead: page '+s.evict+' is used furthest in the future, or never.)</span>':'')}
function rpAll(){const refs=REFS[RP.refs];let h='<div class="bars">';['OPT','FIFO','LRU','CLOCK'].forEach(p=>{const r=SC.replace(refs,RP.fr,p);h+='<div class="row'+(p===RP.pol?' hl':'')+'"><span class="nm">'+p+'</span><span class="track"><span class="fill" style="width:'+(100*r.hits/refs.length)+'%;background:var(--c3)"></span></span><span class="val">'+r.hits+' / '+refs.length+'</span></div>'});
  h+='</div><div class="tw"><table class="sim-t"><tr><th>Page faults with</th>'+[1,2,3,4,5,6].map(f=>'<th class="num">'+f+' fr.</th>').join('')+'</tr>'+['FIFO','LRU','OPT','CLOCK'].map(p=>'<tr><td>'+p+'</td>'+[1,2,3,4,5,6].map(f=>{const m=SC.replace(refs,f,p).misses,prev=f>1?SC.replace(refs,f-1,p).misses:Infinity;return'<td class="num"'+(m>prev?' style="color:var(--bad);font-weight:600" title="more frames, more faults"':'')+'>'+m+'</td>'}).join('')+'</tr>').join('')+'</table></div><p class="sim-note">Hits with '+RP.fr+' frames (bars); faults for every frame count (table; red = more faults than with one frame fewer). The loop over 5 pages is LRU\'s worst case: with fewer than 5 frames it evicts exactly the page needed next.</p>';
  $('sim-rp-all').innerHTML=h}
const rp=A.anim({card:'sim-rp-card',ctl:'sim-rp-ctl',n:11,draw:rpDraw,ms:800,label:'Access'});
$('sim-rp-refs').addEventListener('change',e=>{RP.refs=e.target.value;rpCompute()});
$('sim-rp-fr').addEventListener('input',e=>{RP.fr=+e.target.value;$('sim-rp-frv').textContent=RP.fr;rpCompute()});
A.drills(document.getElementById('om-sim'));
A.seg($('sim-rp-pol'),m=>{RP.pol=m;rpCompute();rp.go(0)});
rpCompute();
A.onResize(()=>rp.redraw());
})();
