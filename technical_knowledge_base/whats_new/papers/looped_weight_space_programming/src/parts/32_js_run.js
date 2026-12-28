// ---- Run tab: the released maze transformer (window.LWM) on our generated mazes, loop by loop, with two perturbations of ours
// (noise on the copied numbers; the paper's blend of random weights, with a stated distribution). A widget: it never plays by itself.
(function(){
if(!window.LWM||!document.getElementById('lwRun'))return;
const $=id=>document.getElementById(id);
const cv=$('lwRunCv'),ctx=cv.getContext('2d');
let side=30,seed=1,grid=null,ref=null,S=null,playing=false,raf=0,sel=-1,rng=null,Wset=null,lastKey='';
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim()||'#888';
// mix two colours given as #rrggbb (canvas cannot read color-mix with CSS variables)
const hex=c=>{c=c.replace('#','');if(c.length===3)c=c.split('').map(x=>x+x).join('');return [0,2,4].map(i=>parseInt(c.slice(i,i+2),16))};
const mixc=(a,b,p)=>{try{const A=hex(a),B=hex(b);return 'rgb('+A.map((v,i)=>Math.round(v*p/100+B[i]*(1-p/100))).join(',')+')'}catch(e){return a}};
function weightsFor(){const lam=+$('lwRunBlend').value;const key=lam+':'+seed;if(!lam)return LWM.base;if(lastKey!==key){Wset=LWM.weights(lam,1000+seed);lastKey=key}return Wset}
function newMaze(){grid=LWM.maze(side,side*7919+seed);ref=LWM.bfs(grid);restart()}
function restart(){stop();const lam=+$('lwRunBlend').value;let refused=false;
  if(lam&&side>20){$('lwRunBlend').value='0';refused=true}
  S=LWM.create(grid,weightsFor());rng=LWM.gauss(4242+seed);sel=-1;$('lwRunCell').innerHTML='';draw();stats();
  if(refused)$('lwRunMsg').textContent='The blend makes all 19,936 weights nonzero, which is too slow beyond 20 × 20 here: pick a smaller maze to blend.'}
function noise(){return +$('lwRunNoise').value}
function done(){return S.fixed||S.loop>=S.R}
function loopOnce(){if(done())return false;LWM.step(S,noise(),rng);return true}
function stop(){playing=false;cancelAnimationFrame(raf);raf=0;$('lwRunPlay').innerHTML='&#9654; Run';$('lwRunPlay').setAttribute('aria-label','Run')}
function play(){if(done()){restart()}playing=true;$('lwRunPlay').innerHTML='&#10073;&#10073; Pause';$('lwRunPlay').setAttribute('aria-label','Pause');
  const tick=()=>{if(!playing)return;if(cv.offsetParent===null||document.hidden){raf=requestAnimationFrame(tick);return}
    const n=+$('lwRunSpd').value,t0=performance.now();for(let k=0;k<n;k++){if(!loopOnce())break;if(performance.now()-t0>60)break}
    draw();stats();if(done()){stop();return}raf=requestAnimationFrame(tick)};raf=requestAnimationFrame(tick)}
function offset(){let m=0;for(let i=0;i<S.n;i++)for(let j=7;j<15;j++){const v=S.h[i*35+j],d=Math.abs(v-Math.round(v));if(d>m)m=d}return m}
function draw(){const w=Math.max(200,Math.round(cv.clientWidth||600)),dpr=Math.min(2,window.devicePixelRatio||1),H=S.H,Wd=S.Wd;
  const cs=w/Wd;cv.width=Math.round(w*dpr);cv.height=Math.round(cs*H*dpr);cv.style.height=(cs*H)+'px';ctx.setTransform(dpr,0,0,dpr,0,0);
  const ink=css('--ink'),soft=css('--soft'),c1=css('--c1'),c2=css('--c2'),c3=css('--c3'),bg=css('--bg');
  const mix=(a,p)=>mixc(a,bg,p);const RES=[mix(c1,22),mix(c1,42),mix(c1,62)];
  ctx.fillStyle=bg;ctx.fillRect(0,0,w,cs*H);
  for(let r=0;r<H;r++)for(let c=0;c<Wd;c++){const i=r*Wd+c,ch=grid[r][c],b=i*35;let f=soft;
    if(ch==='#')f=css('--mute');else{let k=-1,best=0.5;for(let j=0;j<3;j++)if(S.h[b+7+j]>best){best=S.h[b+7+j];k=j}if(k>=0)f=RES[k];if(S.h[b+14]>0.5&&ch!=='S'&&ch!=='G')f=c2}
    ctx.fillStyle=f;const g=cs>6?0.6:0;ctx.fillRect(c*cs+g,r*cs+g,cs-2*g,cs-2*g);
    if(cs>=11&&ch!=='#'&&!(S.h[b+14]>0.5)){let pd=-1;for(let j=0;j<4;j++)if(S.h[b+10+j]>0.5)pd=j;if(pd>=0){const d=[[0,1],[-1,0],[1,0],[0,-1]][pd],cx=c*cs+cs/2,cy=r*cs+cs/2,L=cs*0.32;
      ctx.strokeStyle=ink;ctx.globalAlpha=.45;ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(cx-d[0]*L*0.5,cy-d[1]*L*0.5);ctx.lineTo(cx+d[0]*L,cy+d[1]*L);ctx.stroke();ctx.globalAlpha=1}}
    if(ch==='S'||ch==='G'){ctx.fillStyle=ch==='S'?'#2a78d6':c3;ctx.beginPath();ctx.arc(c*cs+cs/2,r*cs+cs/2,Math.max(2.5,cs*0.36),0,7);ctx.fill()}
    if(i===sel){ctx.strokeStyle=c2;ctx.lineWidth=2;ctx.strokeRect(c*cs+1,r*cs+1,cs-2,cs-2)}}}
function stats(){let vis=0,path=0;for(let i=0;i<S.n;i++){const b=i*35+7;if(S.h[b]>0.5||S.h[b+1]>0.5||S.h[b+2]>0.5)vis++;if(S.h[b+7]>0.5)path++}
  const out=LWM.readout(S),ok=out.join('\n')===ref.answer.join('\n'),off=offset();
  const fin=done();
  $('lwRunStat').innerHTML='<div>loop<b>'+S.loop.toLocaleString('en-GB')+'</b>of R = 2n = '+S.R.toLocaleString('en-GB')+'</div><div>cells visited<b>'+vis.toLocaleString('en-GB')+'</b>of '+S.n.toLocaleString('en-GB')+'</div><div>path flags on<b>'+path+'</b>shortest path D = '+ref.D+'</div><div>largest flag offset<b>'+(off===0?'0':off.toExponential(1))+'</b>from 0 or 1</div>';
  let m='';if(S.fixed)m='Loop '+S.loop+' changed no number: the state is fixed, and more loops give the same output. ';else if(S.loop>=S.R)m='All R = 2n loops ran. ';
  if(fin)m+=ok?'<span class="lw-ok">The output equals our breadth-first search: a shortest path, cell for cell.</span>':'<span class="lw-bad">The output differs from our breadth-first search in '+out.reduce((a,row,r)=>a+[...row].filter((ch,c)=>ch!==ref.answer[r][c]).length,0)+' cells.</span>';
  else m+=S.loop<ref.D?'The wave is '+S.loop+' steps out from G; it reaches S at loop '+ref.D+'.':S.loop<=2*ref.D?'The wave has reached S; the path grows one cell per loop until loop '+(2*ref.D)+'.':'Path complete; the wave may still visit cells farther from G.';
  $('lwRunMsg').innerHTML=m;window.LW_RUN={loop:S.loop,fixed:S.fixed,ok,off,vis,path,D:ref.D,side};
  if(sel>=0)cell(sel)}
function cell(i){const b=i*35,r=(i/S.Wd)|0,c=i%S.Wd,f=v=>{const x=Math.round(v*1e4)/1e4;return Object.is(x,-0)?'0':String(x)};
  const L=['1','r','c','r²+c²','wall','start','goal','m0','m1','m2','↓','←','→','↑','path'];
  let s='<p class="small" style="margin:6px 0 2px"><b>Cell row '+r+', column '+c+'</b> ('+({'#':'wall',' ':'open','S':'start','G':'goal'}[grid[r][c]])+'), after loop '+S.loop+(ref.dist[i]>=0?'; true distance to G '+ref.dist[i]+', mod 3 = '+(ref.dist[i]%3):'')+'</p><div class="lw-hs"><div class="g"><div class="gt">description and search state</div><div class="cells">';
  L.forEach((l,j)=>{const v=S.h[b+j];s+='<div class="c'+(Math.abs(v)>1e-9?(j>=7?' on':' nz'):'')+'"><b>'+l+'</b>'+f(v)+'</div>'});
  s+='</div></div><div class="g"><div class="gt">buffer: copied by the heads in the last loop (then cleared)</div><div class="cells">';
  ['↓','←','→','↑'].forEach((d,k)=>['m0','m1','m2','path','ptr'].forEach((n,j)=>{const v=S.buf[i*20+k*5+j];s+='<div class="c'+(Math.abs(v)>1e-9?' nz':'')+'"><b>'+d+n+'</b>'+f(v)+'</div>'}));
  $('lwRunCell').innerHTML=s+'</div></div></div>'}
cv.addEventListener('click',e=>{const R=cv.getBoundingClientRect(),c=Math.floor((e.clientX-R.left)/R.width*S.Wd),r=Math.floor((e.clientY-R.top)/R.height*S.H);if(r<0||c<0||r>=S.H||c>=S.Wd)return;sel=r*S.Wd+c;draw();cell(sel)});
$('lwRunSide').addEventListener('change',e=>{side=+e.target.value;newMaze()});
$('lwRunNew').addEventListener('click',()=>{seed++;newMaze()});
$('lwRunPlay').addEventListener('click',()=>{playing?stop():play()});
$('lwRunStep').addEventListener('click',()=>{stop();loopOnce();draw();stats()});
$('lwRunReset').addEventListener('click',restart);
$('lwRunNoise').addEventListener('change',restart);
$('lwRunBlend').addEventListener('change',restart);
window.LW_RUNAPI={select:i=>{sel=i;draw();cell(i)},runAll:()=>{let k=0;while(!done()&&k<100000){loopOnce();k++}draw();stats()}};
(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-run']=window.TAB_RENDER['t-run']||[]).push(()=>{if(S)draw()});
addEventListener('resize',()=>{if(S&&cv.offsetParent!==null)draw()});
if(window.matchMedia)matchMedia('(prefers-color-scheme: dark)').addEventListener('change',()=>{if(S)draw()});
newMaze();
})();
