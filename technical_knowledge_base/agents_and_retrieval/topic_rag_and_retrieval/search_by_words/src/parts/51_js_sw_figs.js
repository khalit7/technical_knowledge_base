// ---- the lesson's figures. The tiny world's texts, stems and scores come from the course's world scripts (RGE, RGW); the full library's numbers from SWD (50_js_sw_data.js) ----
(function(){
const $=id=>document.getElementById(id);if(!$('sw-bdf')||!window.RGW||!window.SWD)return;
const P=RGW.data.passages,C=RGW.data.claims,N=RGW.names,bm=RGW.bm,esc=RD.esc,f3=v=>v.toFixed(3),chips=(a)=>'<div class="sw-chips">'+a.map(x=>'<span'+(x[1]?' class="'+x[1]+'"':'')+'>'+esc(x[0])+'</span>').join('')+'</div>';
const draws=[],draw=f=>{draws.push(f)},all=()=>draws.forEach(f=>f());
// opening and section 10: the claim, passages, ranking
draw(()=>{RGW.draw($('sw-c0'),'claim',{name:'self-harm'});RGW.draw($('sw-tkp'),'passage',{name:'jail',claim:'self-harm'});RGW.draw($('sw-ms1'),'passage',{name:'twins'});
  RGW.draw($('sw-ms2'),'ranked',{by:'bm25',claim:'obesity'});RGW.draw($('sw-ms3'),'passage',{name:'gut',claim:'obesity'})});
// section 2: the four steps on jail
(function(){const t=P.jail.text,raw=t.match(/[A-Za-z0-9]+/g),low=RGE.split(t),kept=low.filter(w=>!RGE.STOP.has(w)),row=(k,a)=>'<div class="sw-row"><div class="k">'+k+'</div>'+chips(a)+'</div>';
  $('sw-tkf').innerHTML='<div class="sw-row"><div class="k">the passage</div><div>'+esc(t)+'</div></div>'+row('1 and 2: lower case, cut',low.map((w,i)=>[w,w!==raw[i]||i<2?'chg':'']))+row('3: drop stop words',low.map(w=>[w,RGE.STOP.has(w)?'cutd':'']))+row('4: stem',kept.map(w=>[RGE.stem(w),RGE.stem(w)!==w?'chg':'']))})();
// section 3: building the index
(function(){const words=Object.keys(bm.post).sort(),upto=[0,0,1,2,6,8,8],fresh=[[],[],['jail'],['needs'],['men','newborn','placenta','menopause'],['twins','gut'],[]];
  const show=i=>{const have=new Set(N.slice(0,upto[i])),nw=new Set(fresh[i]);let ent=0,cnt=0;
    const cell=w=>{const many=bm.df(w)>1,e=Object.entries(bm.post[w]).filter(x=>have.has(x[0]));if(!e.length)return '<div class="'+(many?'wd ':'')+'no"></div>';cnt++;ent+=e.length;const n=e.some(x=>nw.has(x[0]));
      return '<div class="'+(many?'wd ':'')+(n?'new':'')+'"><b>'+w+'</b>'+e.map(x=>'<i'+(nw.has(x[0])?' class="x"':'')+'>'+x[0]+(x[1]>1?' ×'+x[1]:'')+'</i>').join('')+'</div>'};
    const two=words.filter(w=>bm.df(w)>1),one=words.filter(w=>bm.df(w)===1),A=two.map(cell).join(''),B=one.map(cell).join('');
    const top=i===0?'<div class="k">the eight passages, waiting</div>'+chips(N.map(n=>[n,''])):i===1||i===2?'<div class="k">jail, cut into 14 tokens</div>'+chips(RGE.words(P.jail.text).map(w=>[w,i===1?'chg':''])):i===3?'<div class="k">needs, cut into 11 tokens</div>'+chips(RGE.words(P.needs.text).map(w=>[w,w==='prison'?'chg':''])):
      '<div class="k">'+(i===6?'lengths in tokens; average 96 / 8 = 12':'passages in the index, with their lengths')+'</div>'+chips(N.slice(0,upto[i]).map(n=>[n+' '+bm.len[n],i===6||nw.has(n)?'chg':'']));
    $('sw-bdf').innerHTML='<div class="sw-row" style="min-height:76px">'+top+'</div><div class="sw-row"><div class="k">the index: '+cnt+' of 77 words, '+ent+' of 92 entries</div></div><div class="sw-ix2">'+A+'</div><div class="sw-ix2">'+B+'</div>'};
  RD.anim({card:'sw-bd',ctl:'sw-bdk',n:7,ms:5200,list:'sx-swbd',label:'Building the index',draw:show})})();
// sections 4 and 8: one claim answered from the index. groups: which claim words (by position) each step looks up
function run(o){const cw=RGE.words(C[o.claim].text),G=o.groups,part=(w,d)=>(bm.post[w]||{})[d]?(o.bm25?bm.part(w,d):1):0,fmt=v=>o.bm25?f3(v):String(v);
  const total=N.map(d=>cw.reduce((a,w)=>a+part(w,d),0)),mx=Math.max(...total),n=G.length+3;
  RD.anim({card:o.card,ctl:o.ctl,n,ms:o.ms,list:o.list,label:o.label,draw:i=>{const g=i>=2&&i<n-1?G[i-2]:[],done=new Set(G.slice(0,Math.max(0,i-2)).flat()),end=i===n-1;
    const before=N.map(d=>[...done].reduce((a,j)=>a+part(cw[j],d),0)),add=N.map(d=>g.reduce((a,j)=>a+part(cw[j],d),0));
    let rows=N.map((d,k)=>[d,before[k],add[k]]);if(end)rows=N.map((d,k)=>[d,total[k],0]).sort((a,b)=>b[1]-a[1]);
    const box=i===0?(o.bm25?'<b>Stored before any claim:</b> 77 lists; the length of each passage; the average length, 12; N = 8.':'<b>The claim:</b> '+esc(C[o.claim].text)):i===1?'<b>The claim:</b> '+esc(C[o.claim].text):end?'<b>Sorted.</b> The best three are handed to wren. Read: '+cw.reduce((a,w)=>a+bm.df(w),0)+' of the 92 entries.'
      :g.map(j=>{const w=cw[j],e=Object.entries(bm.post[w]||{});return '<div><b class="sw-nm">'+w+'</b>'+(e.length?(o.bm25?' (in '+e.length+' of 8, idf '+f3(bm.idf(w))+')':'')+': '+e.map(x=>x[0]+(x[1]>1?' ×'+x[1]:'')+' <b style="color:var(--c4)">+'+fmt(part(w,x[0]))+'</b>').join(', '):': in no passage')+'</div>'}).join('');
    $(o.fig).innerHTML='<div class="sw-row" style="min-height:62px"><div class="k">'+(i===0?'the claim is not cut yet':'the claim, cut into '+cw.length+' tokens')+'</div>'+chips(i===0?[['...','']]:cw.map((w,j)=>[w,g.includes(j)?'now':done.has(j)||end?'dn':'']))+'</div><div class="sw-box">'+box+'</div><div class="sw-sums">'+
      rows.map(([d,b,a],k)=>'<div class="'+(end&&k<3?'top':end&&!b?'off':'')+'"><span class="mute">'+(end&&b?k+1:'')+'</span><span class="sw-nm">'+d+'</span><span class="t"><i style="width:'+(100*b/mx).toFixed(1)+'%"></i>'+(a?'<u style="left:'+(100*b/mx).toFixed(1)+'%;width:'+(100*a/mx).toFixed(1)+'%"></u>':'')+'</span><span class="v">'+fmt(b+a)+'</span><span class="a">'+(a?'+'+fmt(a):end&&C[o.claim].marked.includes(d)?'<span style="color:var(--good)">✓ marked</span>':'')+'</span></div>').join('')+'</div>'}})}
run({claim:'self-harm',card:'sw-q1',ctl:'sw-q1k',fig:'sw-q1f',list:'sx-swq1',ms:4200,label:'Counting the claim words',groups:[[0],[1],[2],[3,4],[5,6,7],[8]]});
run({claim:'birth-weight',bm25:1,card:'sw-q2',ctl:'sw-q2k',fig:'sw-q2f',list:'sx-swq2',ms:4800,label:'BM25 on the birth weight claim',groups:[[0],[1],[2],[3],[4],[5,6],[7],[8],[9,10]]});
// section 5: the idf curve, log axis
draw(()=>{const el=$('sw-idff'),W=RD.width(el),H=Math.round(Math.min(360,Math.max(280,W*.62))),l=40,r=14,t=14,b=44,X=n=>l+(W-l-r)*Math.log10(n)/Math.log10(SWD.N),Y=v=>t+(H-t-b)*(1-v/9),idf=n=>Math.log(1+(SWD.N-n+.5)/(n+.5));let s='';
  for(const v of [0,2,4,6,8])s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-8,Y(v)+4,v,{a:'end',fill:'var(--mute)'});
  for(const n of [1,10,100,1000])s+='<line x1="'+X(n)+'" x2="'+X(n)+'" y1="'+(H-b)+'" y2="'+(H-b+5)+'" stroke="var(--mute)"/>'+RD.t(X(n),H-b+19,n.toLocaleString('en-US'),{a:'middle',fill:'var(--mute)'});
  s+=RD.t((l+W-r)/2,H-6,'abstracts that contain the word',{a:'middle',fill:'var(--mute)'})+RD.t(l+4,t+4,'idf',{fill:'var(--mute)'});
  let p='';for(let i=0;i<=120;i++){const n=Math.pow(SWD.N,i/120);p+=(i?'L':'M')+X(n).toFixed(1)+' '+Y(idf(n)).toFixed(1)}s+='<path d="'+p+'" fill="none" stroke="var(--c5)" stroke-width="2.5"/>';
  const left={cardiovascular:1,reduc:1};SWD.idf.forEach(([w,n])=>{const x=X(n),y=Y(idf(n)),L=left[w]||w==='we';s+='<circle cx="'+x+'" cy="'+y+'" r="5" fill="var(--c4)"/>'+RD.t(x+(L?-10:9),y+(L?15:-6),w+' '+idf(n).toFixed(w==='we'?2:3),{a:L?'end':'start',fs:12.5,w:600})});
  el.innerHTML='<div class="hl">'+RD.svg(W,H,s,'idf falls as more abstracts contain the word')+'</div>'});
// section 6: saturation
draw(()=>{const el=$('sw-tff'),W=RD.width(el),H=Math.round(Math.min(360,Math.max(280,W*.62))),l=36,r=14,t=16,b=44,X=n=>l+(W-l-r)*n/10,Y=v=>t+(H-t-b)*(1-v/4),f=n=>n*1.9/(n+.9);let s='';
  for(const v of [0,1,2,3,4])s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-8,Y(v)+4,v,{a:'end',fill:'var(--mute)'});
  for(const n of [0,1,2,3,4,5,6,7,8,9,10])s+=RD.t(X(n),H-b+19,n,{a:'middle',fill:'var(--mute)'});s+=RD.t((l+W-r)/2,H-6,'mentions of the word in the passage (tf)',{a:'middle',fill:'var(--mute)'});
  s+='<line x1="'+X(0)+'" y1="'+Y(0)+'" x2="'+X(4)+'" y2="'+Y(4)+'" stroke="var(--mute)" stroke-width="2" stroke-dasharray="6 5"/>'+RD.t(X(4)+7,Y(3.75),'every mention in full',{fill:'var(--mute)',fs:12.5});
  s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(1.9)+'" y2="'+Y(1.9)+'" stroke="var(--c5)" stroke-width="1.5" stroke-dasharray="2 4"/>'+RD.t(W-r,Y(1.9)-7,'limit 1.9',{a:'end',fs:12.5,w:600});
  let p='';for(let i=0;i<=100;i++){const n=i/10;p+=(i?'L':'M')+X(n).toFixed(1)+' '+Y(f(n)).toFixed(1)}s+='<path d="'+p+'" fill="none" stroke="var(--c5)" stroke-width="3"/>';
  s+='<line x1="'+X(3)+'" x2="'+X(3)+'" y1="'+Y(3)+'" y2="'+Y(f(3))+'" stroke="var(--c4)" stroke-width="1.5"/><circle cx="'+X(3)+'" cy="'+Y(3)+'" r="4" fill="var(--card)" stroke="var(--c4)" stroke-width="2"/><circle cx="'+X(3)+'" cy="'+Y(f(3))+'" r="6" fill="var(--c4)"/>'+RD.t(X(3)+10,Y(f(3))+19,'needs: 3 mentions, 1.462',{fs:12.5,w:600});
  el.innerHTML='<div class="hl">'+RD.svg(W,H,s,'The factor rises quickly for the first mentions and then flattens below 1.9')+'</div>'});
// section 7: the same three hits, two lengths
(function(){const cw=new Set(RGE.words(C['birth-weight'].text));$('sw-lnf').innerHTML=['placenta','menopause'].map(n=>{const w=RGE.words(P[n].text),x=bm.search(C['birth-weight'].text,8).find(r=>r[0]===n)[1];
  return '<div class="sw-row"><div><b class="sw-nm">'+n+'</b> <span class="mute">'+w.length+' tokens, 3 hits</span></div><div class="sw-strip">'+w.map(t=>'<span'+(cw.has(t)?' class="hit"':'')+' title="'+t+'"></span>').join('')+'</div>'+chips(w.map(t=>[t,'']).filter(t=>cw.has(t[0])))+'<div style="margin-top:4px;font-size:14px">without length 3.170, with length <b>'+f3(x)+'</b></div></div>'}).join('')})();
// the two knobs
(function(){let claim='birth-weight';const k=$('sw-k1'),b=$('sw-b'),T=Object.fromEntries(N.map(n=>[n,P[n].text]));
  const go=()=>{const e=new RGE.BM25(T,+k.value,+b.value);$('sw-k1v').textContent=(+k.value).toFixed(1);$('sw-bv').textContent=(+b.value).toFixed(2);RGW.draw($('sw-wgf'),'ranked',{rows:e.search(C[claim].text,8),title:'Ranked with k1 = '+(+k.value).toFixed(1)+', b = '+(+b.value).toFixed(2),color:'--c5',digits:3,claim,cut:3})};
  const set=(x,y)=>{k.value=x;b.value=y;go()};k.oninput=b.oninput=go;$('sw-ours').onclick=()=>set(.9,.4);$('sw-luc').onclick=()=>set(1.2,.75);RD.seg($('sw-wgc'),m=>{claim=m;go()});draw(go)})();
// section 9: the real first five
$('sw-libf').innerHTML='<ol class="sw-lib">'+SWD.top.map(([t,s,m],i)=>'<li class="'+(m?'mk':'')+'"><span class="mute">'+(i+1)+'</span><span>'+esc(t)+(m?' <b style="color:var(--good)">✓ marked</b>':'')+'</span><span class="v">'+s.toFixed(1)+'</span><span class="t"><i style="width:'+(100*s/SWD.top[0][1]).toFixed(1)+'%"></i></span></li>').join('')+'</ol>';
// Advanced: the k1, b grid
(function(){const show=m=>{const g=SWD.grid[m],K=[...new Set(Object.keys(g).map(x=>x.split('|')[0]))],B=[...new Set(Object.keys(g).map(x=>x.split('|')[1]))],v=Object.values(g),lo=Math.min(...v),hi=Math.max(...v),best=Object.keys(g).find(x=>g[x]===hi);
  $('sw-htf').innerHTML='<table class="sw-heat"><thead><tr><th>k1 \\ b</th>'+B.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+K.map(k=>'<tr><th>'+k+'</th>'+B.map(b=>{const x=k+'|'+b;return '<td class="'+(x==='0.9|0.4'?'me':x===best?'bt':'')+'" style="background:color-mix(in srgb,var(--c5) '+Math.round(5+45*(g[x]-lo)/(hi-lo))+'%,var(--card))">'+g[x].toFixed(3)+'</td>'}).join('')+'</tr>').join('')+'</tbody></table>'};RD.seg($('sw-hts'),show);show('train')})();
RD.onRender(all);RD.onResize(all);all();
})();
