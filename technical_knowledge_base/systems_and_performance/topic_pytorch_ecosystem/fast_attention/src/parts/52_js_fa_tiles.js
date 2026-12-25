// The tile card of Advanced A4, taken over from lesson 12's page: a rule pair by pair and tile by tile, and the tiles that each kernel computes. Counts recorded by lesson15/tiles_card.py; the drawing counts for itself and compares.
(function(){
  const card=document.getElementById('fa-tc-card');if(!card||!window.RD)return;
  const $=k=>document.getElementById('fa-tc-'+k),D=@@FIG tiles@@,S=D.tile,num=n=>Number(n).toLocaleString('en-US'),NS=40;
  let rule='near',T=1024,mode='flex',A=null;const cache={},css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim()||'#888';
  const rec=()=>D.counts.find(c=>c.T===T&&c.rule===rule);
  function fn(){
    if(rule==='causal')return (q,k)=>q>=k;
    if(rule==='near')return (q,k)=>q>=k&&q-k<D.near;
    if(rule==='beginning')return (q,k)=>k<D.beginning||q>=k;
    const id=new Int32Array(T);let p=0;rec().lengths.forEach((n,i)=>{id.fill(i,p,p+n);p+=n});return (q,k)=>id[q]===id[k]&&q>=k}
  function tiles(){const key=rule+T;if(cache[key])return cache[key];const f=fn(),n=T/S,t=new Uint8Array(n*n);let pairs=0;const c=[0,0,0];
    for(let i=0;i<n;i++)for(let j=0;j<n;j++){let s=0;for(let q=i*S;q<(i+1)*S;q++)for(let k=j*S;k<(j+1)*S;k++)if(f(q,k))s++;pairs+=s;c[t[i*n+j]=s===0?0:s===S*S?2:1]++}
    return cache[key]={n,t,pairs,empty:c[0],mixed:c[1],full:c[2]}}
  function drawPairs(){const x=$('pos').getContext('2d'),R=256,f=fn(),on=css('--c3');x.fillStyle=css('--soft');x.fillRect(0,0,R,R);x.fillStyle=on;
    for(let a=0;a<R;a++)for(let b=0;b<R;b++)if(f(Math.floor((a+.5)*T/R),Math.floor((b+.5)*T/R)))x.fillRect(b,a,1,1)}
  const order=t=>{const o=[];t.t.forEach((v,i)=>{if(mode==='tensor'||v)o.push(i)});return o};
  function draw(i){
    const t=tiles(),o=order(t),k=Math.round(o.length*i/(NS-1)),x=$('tile').getContext('2d'),R=512,c=R/t.n,col=[css('--dim'),css('--c5'),css('--c3')],g=c>20?2:1;
    const box=j=>[(j%t.n)*c+g/2,Math.floor(j/t.n)*c+g/2,c-g,c-g];x.clearRect(0,0,R,R);
    t.t.forEach((v,j)=>{x.fillStyle=col[v];x.fillRect(...box(j))});x.fillStyle=css('--c2');
    for(let s=0;s<k;s++){const [a,b,w]=box(o[s]),m=w*.36;x.fillRect(a+(w-m)/2,b+(w-m)/2,m,m)}
    if(k&&k<o.length){const [a,b,w]=box(o[k-1]);x.strokeStyle=css('--ink');x.lineWidth=3;x.strokeRect(a+1,b+1,w-2,w-2)}
    let e=0;for(let s=0;s<k;s++)if(!t.t[o[s]])e++;const all=t.n*t.n;
    $('cap').innerHTML='<div class="t">'+(mode==='tensor'?'Efficient, with a mask tensor':'FlexAttention, with a block mask')+': '+num(k)+' of '+num(o.length)+' tiles</div><p>'+(mode==='tensor'?'The kernel does not know which tiles are empty. It computes every tile, reads the mask beside it, and throws away what the mask forbids.':'For each row of tiles the block mask names the full and the mixed ones. In the mixed ones the kernel asks the rule for each pair. An empty tile is on no list, so it is never visited.')+'</p>';
    $('n').innerHTML=RD.stat('computed',num(k)+' of '+num(all))+RD.stat('full tiles',num(t.full))+RD.stat('mixed tiles',num(t.mixed))+RD.stat('empty, computed all the same',num(e))}
  const CODE={causal:'    return q_place >= k_place',near:'    return (q_place >= k_place) & (q_place - k_place < '+D.near+')',texts:'    same_text = text[q_place] == text[k_place]\n    return same_text & (q_place >= k_place)',beginning:'    return (k_place < '+D.beginning+') | (q_place >= k_place)'};
  function words(){const t=tiles(),r=rec(),same=r.mixed===t.mixed&&r.full===t.full&&r.empty===t.empty&&r.pairs===t.pairs;
    $('code').textContent='def rule(b, h, q_place, k_place):\n'+CODE[rule]+'\n\nmake_blocks = torch.compile(create_block_mask)\nblocks = make_blocks(rule, None, None, '+T+', '+T+')';
    $('check').innerHTML=(same?'<b>Same counts</b> as':'<b>Other counts</b> than')+' PyTorch 2.16.0 with this rule: '+r.full+' full, '+r.mixed+' mixed and '+r.empty+' empty tiles, '+(100*r.empty/(t.n*t.n)).toFixed(1)+'% empty; '+num(r.pairs)+' pairs allowed, '+(100*r.pairs/(T*T)).toFixed(1)+'%.'+(r.lengths?' The texts have '+r.lengths.map(num).join(', ')+' places.':'')}
  function all(){drawPairs();words();A.reset(NS);A.go(NS-1,true)}
  // a widget: the reader drives it, it never plays by itself and opens on the finished sweep
  A=RD.anim({card:'fa-tc-card',ctl:'fa-tc-ctl',n:NS,ms:160,draw,label:'Tiles computed',auto:false,start:NS-1});
  RD.seg($('rule'),m=>{rule=m;all()});RD.seg($('T'),m=>{T=+m;all()});RD.seg($('mode'),m=>{mode=m;all()});
  const show=()=>{drawPairs();words();A.redraw()};show();((window.TAB_RENDER=window.TAB_RENDER||{})['t-adv']=window.TAB_RENDER['t-adv']||[]).push(show);
  matchMedia('(prefers-color-scheme:dark)').addEventListener('change',show);
})();
