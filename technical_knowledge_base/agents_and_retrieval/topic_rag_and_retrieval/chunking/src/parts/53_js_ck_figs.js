// ---- lesson 11's figures. Everything drawn comes from CKD (50_js_ck_data.js: the runs) ----
(function(){
const $=id=>document.getElementById(id);if(!$('ck-pf')||!window.CKD)return;
const D=CKD,PP=D.papers[0],d=CKW.paper(PP),T=PP.text,AT=D.at,esc=RD.esc,draws=[],draw=f=>draws.push(f);
const holds=c=>c[0]<=AT[0]&&AT[1]<=c[1],txt=(a,b)=>T.slice(d.a[a],d.b[b-1]);
// start: the whole paper, one square for 20 tokens
(function(){let h='<div class="ck-sq">';const n=Math.ceil(D.tokens/20),s=Math.floor(AT[0]/20);for(let i=0;i<n;i++)h+='<i style="background:'+(i===s?'var(--good)':i<25?'var(--c1)':'var(--line)')+(i===s?';outline:2px solid var(--good);outline-offset:1px':'')+'"></i>';$('ck-pf').innerHTML=h+'</div>'})();
// bars of tokens: rows of [start, end, colour, label] on one scale from t0 to t1
function bars(el,rows,t0,t1,o){const W=RD.width(el),l=6,r=6,X=t=>l+(W-l-r)*(t-t0)/(t1-t0),H=o.h;let s='';
  rows.forEach(R=>{if(R.name)s+=RD.t(l,R.y-7,R.name,{fs:12.5,w:600,fill:'var(--ink)'});R.items.forEach(b=>{const x=X(b[0])+1,w=Math.max(1,X(b[1])-X(b[0])-2),op=b[4]===undefined?1:b[4];
    s+='<g opacity="'+op+'"'+(b[5]?' class="rd-new"':'')+'><rect x="'+x.toFixed(1)+'" y="'+R.y+'" width="'+w.toFixed(1)+'" height="'+R.h+'" rx="4" fill="'+b[2]+'" stroke="'+(b[6]||'var(--line)')+'"/>'+(b[3]&&w>String(b[3]).length*7+4?RD.t(x+w/2,R.y+R.h/2+4,b[3],{a:'middle',fill:'var(--ink)'}):'')+'</g>'})});
  (o.marks||[]).forEach(m=>{const x=X(m[0]);s+='<line x1="'+x+'" x2="'+x+'" y1="'+m[1]+'" y2="'+m[2]+'" stroke="'+m[3]+'" stroke-width="2.5"/>'+(m[4]?RD.t(x,m[1]-5,m[4],{a:'middle',fill:m[3],w:600}):'')});
  el.innerHTML=RD.svg(W,H,s,o.label)}
const mix=(c,p)=>'color-mix(in srgb,var('+c+') '+p+'%,var(--card))';
// section 2: the same text, cut every 200 tokens
(function(){const a0=2324,a1=2572,mark=(a,b)=>{const c=[a,AT[0],AT[1],b].filter(x=>x>=a&&x<=b);let h='';for(let i=0;i<c.length-1;i++)h+=c[i]===AT[0]&&c[i+1]===AT[1]?'<span class="ck-ev">'+esc(txt(c[i],c[i+1]))+'</span> ':esc(txt(c[i],c[i+1]))+' ';return h};
  const bd=(n,x)=>'<b class="ck-bd">'+n+' '+x+'</b>';
  $('ck-cf').innerHTML='<p>'+bd('chunk 12:','tokens 2,200 to 2,399')+' ... '+mark(a0,2400)+'</p><p>'+bd('chunk 13:','tokens 2,400 to 2,599')+' '+esc(txt(2400,2461))+'</p>'})();
// section 3: scoring one question under two cuts
(function(){const A=1000,run=k=>{let u=0;return D.rank[k].map((c,i)=>{const n=c[1]-c[0];u+=n;return [u-n,u,c,i+1]})},R=[run('windows-200'),run('own-200')],end=1600;
  const show=i=>{const el=$('ck-scf'),rows=[],col=(x,on)=>holds(x[2])?mix('--good',on?70:18):mix('--c1',on?32:8);
    const one=(k,y,name,vis)=>rows.push({y,h:46,name,items:R[k].filter(x=>x[0]<end).map(x=>{const reached=x[0]<A,op=vis===0?.12:vis===1?1:reached?1:.3;return [x[0],Math.min(x[1],end),vis===0?'var(--card)':col(x,vis>1&&reached),vis===0?'':x[3],op,0,holds(x[2])&&vis?'var(--good)':undefined]})});
    one(0,38,'every 200 tokens',[0,1,2,2,2][i]);one(1,150,'own breaks (section 5)',[0,0,0,0,2][i]);
    bars(el,rows,0,end,{h:232,label:'The ranked chunks laid end to end, their width in tokens, with the allowance of 1,000 tokens',marks:i>=2?[[A,30,204,'var(--c2)','']]:[]});
    el.insertAdjacentHTML('beforeend','<p class="ck-cap" style="min-height:62px;margin-top:0">'+['24 chunks and their vectors are stored. No order yet.','Best first. The chunk with the marked sentence is number 8 (green).','The orange line: 1,000 tokens. Numbers 1 to 5 fit whole, number 6 loses its last 67 tokens.','Number 8 would start at token 1,267. <b>Not found.</b>','With the other cut it is number 2 and ends at token 293. <b>Found.</b>'][i]+'</p>')};
  let cur=0;RD.anim({card:'ck-sc',ctl:'ck-sck',n:5,ms:5400,list:'sx-cksc',label:'Scoring one question',draw:i=>{cur=i;show(i)}});RD.onResize(()=>show(cur))})();
// section 3: five chunks against 1,000 tokens
(function(){const S=[50,100,200,400],g=n=>D.table['bge: windows-'+n],row=(n,v,t,c)=>'<div><span>every '+n+'</span><span class="t"><i style="width:'+(100*v/381).toFixed(1)+'%;background:'+c+'"></i></span><span class="v">'+v+'</span><span class="u">'+t+' read</span></div>';
  $('ck-f5').innerHTML='<div class="small"><b>The first 5 chunks</b></div><div class="ck-hb">'+S.map(n=>row(n,g(n)['first 5'],g(n)['tokens in 5'].toLocaleString('en-GB'),'var(--c5)')).join('')+'</div><div class="small" style="margin-top:14px"><b>The first 1,000 tokens</b></div><div class="ck-hb">'+S.map(n=>row(n,g(n)['at 1000'],'1,000','var(--c1)')).join('')+'</div>'})();
// lines: found against tokens read
function lines(id,L,label){draw(()=>{const el=$(id),W=RD.width(el),H=300,l=40,r=78,t=14,b=44,xs=[250,500,1000,2000],X=v=>l+(W-l-r)*Math.log2(v/250)/3,Y=v=>H-b-(H-t-b)*v/350;let s='';
  for(const v of [0,100,200,300])s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-7,Y(v)+4,v,{a:'end',fill:'var(--mute)'});
  xs.forEach(v=>s+=RD.t(X(v),H-b+18,v.toLocaleString('en-GB'),{a:'middle',fill:'var(--mute)'}));s+=RD.t((l+W-r)/2,H-6,'tokens read',{a:'middle',fill:'var(--mute)'});
  const last=L.map(x=>[Y(D.table[x[0]]['at 2000']),x]).sort((a,b)=>a[0]-b[0]);for(let i=1;i<last.length;i++)if(last[i][0]-last[i-1][0]<16)last[i][0]=last[i-1][0]+16;
  L.forEach(([k,n,c,w])=>{const v=D.table[k];s+='<polyline fill="none" stroke="'+c+'" stroke-width="'+(w||2)+'" points="'+xs.map(x=>X(x).toFixed(1)+','+Y(v['at '+x]).toFixed(1)).join(' ')+'"/>'+xs.map(x=>'<circle cx="'+X(x)+'" cy="'+Y(v['at '+x])+'" r="3.5" fill="'+c+'"/>').join('')});
  last.forEach(([y,x])=>s+=RD.t(W-r+9,y+4,x[1],{fill:x[2],w:600}));el.innerHTML=RD.svg(W,H,s,label)})}
lines('ck-szf',[['bge: windows-50','every 50','var(--c2)'],['bge: windows-100','every 100','var(--c5)'],['bge: windows-200','every 200','var(--c1)'],['bge: windows-400','every 400','var(--c4)']],'Questions found against tokens read, for four chunk sizes');
lines('ck-owf',[['bge: windows-200','200 tokens','var(--c1)'],['bge: sentences-200','sentences','var(--c5)'],['bge: own-200','own breaks','var(--good)',3]],'Questions found against tokens read, for three ways to cut');
// section 5: packing six paragraphs
(function(){const P=D.paragraphs.filter(p=>p[0]>=2320&&p[0]<2860),t0=2316,t1=2866,c=k=>mix(['--c1','--c5'][k%2],38);
  const pieces=[[2324,2461],[2461,2640],[2640,2693],[2706,2862]],n=[0,0,2,3,4][0];
  const show=i=>{const el=$('ck-pkf'),upto=[0,1,2,3,4][i],rows=[{y:40,h:38,name:'the six paragraphs, in tokens',items:P.map((p,k)=>[p[0],p[1],holds(p)?mix('--good',45):'var(--soft)',p[1]-p[0],1])},
      {y:120,h:38,name:'chunks',items:pieces.map((p,k)=>[p[0],p[1],k<upto?c(k):'none',k<upto?p[1]-p[0]:'',k<upto?1:.5,k===upto-1])},
      {y:200,h:38,name:'for comparison: every 200 tokens',items:[[2316,2400],[2400,2600],[2600,2800],[2800,2866]].map((p,k)=>[p[0],p[1],c(k),'',.6])}];
    bars(el,rows,t0,t1,{h:252,label:'Paragraphs packed into chunks of at most 200 tokens',marks:[[2699.5,30,164,'var(--c4)','heading'],[2400,196,242,'var(--bad)'],[2600,196,242,'var(--bad)'],[2800,196,242,'var(--bad)']]})};
  let cur=0;RD.anim({card:'ck-pk',ctl:'ck-pkk',n:5,ms:5200,list:'sx-ckpk',label:'Packing paragraphs into chunks',draw:i=>{cur=i;show(i)}});RD.onResize(()=>show(cur))})();
// section 6: overlap
draw(()=>{bars($('ck-ovf'),[{y:30,h:32,name:'every 50 tokens',items:[[2300,2350,mix('--c1',38),'',1],[2350,2400,mix('--c5',38),'',1],[2400,2450,mix('--c1',38),'',1],[2450,2500,mix('--c5',38),'',1]]},
  {y:104,h:20,name:'every 50 tokens, 30 shared with the chunk before',items:[2300,2360,2420].map(x=>[x,x+50,mix('--c1',38),'',1])},{y:128,h:20,items:[2320,2380,2440].map(x=>[x,x+50,mix(x===2320?'--good':'--c5',x===2320?45:38),'',1,0,x===2320?'var(--good)':undefined])},{y:152,h:20,items:[2340,2400].map(x=>[x,x+50,mix('--c1',38),'',1])},
  {y:204,h:16,name:'the two marked sentences',items:[[2324,2359,mix('--good',45),'',1],[2359,2376,mix('--good',80),'',1]]}],2296,2504,{h:228,label:'Windows without and with overlap over the two marked sentences'})});
// section 7: the orphan sentence and its cures
(function(){const S=D.sentence,L=D.late,row=(n,v,of,c)=>'<div><span>'+n+'</span><span class="t"><i style="width:'+Math.max(1.5,100*(1-(v[1]-1)/40)).toFixed(1)+'%;background:'+c+'"></i></span><span class="v">'+v[1]+'</span></div>';
  if(!S['sentence+line']||!L)return;
  $('ck-orf').innerHTML='<div class="small"><b>bge-small</b></div><div class="ck-hb" style="--g:148px">'+row('the sentence alone',S.sentence,0,'var(--mute)')+row('heading in front',S['sentence+heading'],0,'var(--c1)')+row('written line in front',S['sentence+line'],0,'var(--c1)')+'</div><div class="small" style="margin-top:12px"><b>modernbert-embed</b></div><div class="ck-hb" style="--g:148px">'+row('the sentence alone',[0,L.alone.place],0,'var(--mute)')+row('late chunking',[0,L.late.place],0,'var(--c1)')+'</div>'})();
// the answers: mean F1
(function(){const F=D.f1,N=[['nothing','nothing','--mute'],['start','the start','--mute'],['windows-200','every 200 tokens','--c1'],['own-200','own breaks','--good'],['whole paper','the whole paper','--c5'],['marked paragraphs','the marked paragraphs','--c4']];
  $('ck-f1f').innerHTML='<div class="ck-hb" style="--g:150px">'+N.map(([k,n,c])=>'<div><span>'+n+'</span><span class="t"><i style="width:'+(F[k]/.6).toFixed(1)+'%;background:var('+c+')"></i></span><span class="v">'+F[k].toFixed(1)+'</span></div>').join('')+'</div>'})();
// section 7: late chunking, two orders of the same steps
(function(){const n=24,cut=[0,7,15,24],me=1,cols=['--c1','--good','--c5'];
  const show=i=>{const el=$('ck-ltf');const W=RD.width(el),g=4,sq=Math.min(22,(W-30-(n-1)*g)/n),x0=(W-(n*sq+(n-1)*g))/2,X=k=>x0+k*(sq+g);let s='';
    const row=(y,name,late,lev)=>{s+=RD.t(x0,y-10,name,{fs:13,w:600,fill:'var(--ink)'});
      for(let k=0;k<n;k++){const p=cut.findIndex((c,j)=>k>=c&&k<cut[j+1]),on=lev>=1;s+='<rect x="'+X(k)+'" y="'+y+'" width="'+sq+'" height="'+sq+'" rx="3" fill="'+(on?mix(cols[p],p===me?75:35):'var(--soft)')+'" stroke="var(--line)"/>'}
      if(lev>=1)(late?[[0,n]]:cut.slice(0,3).map((c,j)=>[c,cut[j+1]])).forEach(([a,b])=>{s+='<path d="M'+(X(a)+2)+' '+(y+sq+5)+'v7H'+(X(b-1)+sq-2)+'v-7" fill="none" stroke="var(--mute)" stroke-width="1.5"/>'+RD.t((X(a)+X(b-1)+sq)/2,y+sq+27,late?'one pass of the network: every token sees the whole paper':'one pass',{a:'middle',fill:'var(--mute)',fs:12})});
      if(lev>=2)cut.slice(0,3).forEach((c,j)=>{const m=(X(c)+X(cut[j+1]-1)+sq)/2;s+='<g class="rd-new"><path d="M'+m+' '+(y+sq+34)+'v14" stroke="var('+cols[j]+')" stroke-width="2"/><rect x="'+(m-28)+'" y="'+(y+sq+50)+'" width="56" height="16" rx="4" fill="'+mix(cols[j],j===me?75:35)+'" stroke="var(--line)"/></g>'})};
    row(34,'cut, then embed each chunk alone',false,[1,2,2,2][i]);row(196,'late chunking: read first, then cut',true,[0,0,1,2][i]);el.innerHTML=RD.svg(W,300,s,'Two orders: cut then embed, or embed then cut')};
  let cur=0;RD.anim({card:'ck-lt',ctl:'ck-ltk',n:4,ms:5200,list:'sx-cklt',label:'Late chunking',draw:i=>{cur=i;show(i)}});RD.onResize(()=>show(cur))})();
RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
})();
