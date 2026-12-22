// ---- Lesson 1 (Reading tab): the figures. Data: window.L1D (22_js_l1_data.js, written by src/lesson1/make_l1_data.py); the text box uses TKG and TKR (the Advanced tab's encoder). ----
(function(){
const D=window.L1D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="4" paint-order="stroke" stroke-linejoin="round"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.arr?' marker-end="url(#l1ar)"':'')+'/>'};
const DEF='<defs><marker id="l1ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="var(--mute)"/></marker></defs>';
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),DEF+b,esc(l)).replace('<svg ','<svg class="l1-figsvg" ')};

const dot=s=>s.replace(/ /g,'·').replace(/\n/g,'↵'),BL='var(--c1)',OR='var(--c2)',GR='var(--c3)',PU='var(--c4)',MU='var(--mute)';
const MONO=s=>s.replace(/<text /g,'<text font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" ');
// boxes for pieces, as html
const chips=(a,bad)=>'<div class="l1-row">'+a.map(p=>{const o=typeof p==='string'?{p}:p;return '<span class="l1-ch'+(bad&&bad.has(o.p)?' bad':'')+(o.sp?' sp':'')+'">'+esc(dot(o.p))+(o.i!=null?'<small'+(o.sp?' style="color:inherit"':'')+'>'+o.i+'</small>':'')+'</span>'}).join('')+'</div>';
const seg=(c,names,get,set)=>{if(!c.children.length)names.forEach((n,i)=>{const x=document.createElement('button');x.type='button';x.textContent=n;x.onclick=()=>set(i);c.appendChild(x)});[...c.children].forEach((x,i)=>{x.classList.toggle('on',i===get());x.setAttribute('aria-pressed',i===get())})};

// 1. three ways to cut
(function(){const f=el('l1-three');if(!f)return;const A=D.sent,B=['The',' fa','sh','ion','ist','a',' wanted',' the',' r','hin','o','cer','os'],wd=s=>s.match(/ ?[A-Za-z]+|[^A-Za-z ]/g);let h='';
  [A,B].forEach((t,k)=>{const s=t.join(''),l=[...s],w=wd(s);if(k)h+='<hr style="border:0;border-top:1px solid var(--line);margin:12px 0 4px">';
    h+='<p class="l1-lab"><b>Letters:</b> '+l.length+' pieces</p>'+chips(l)+'<p class="l1-lab"><b>Whole words:</b> '+w.length+' pieces</p>'+chips(w,new Set([' fashionista']))+'<p class="l1-lab"><b>Robin\'s tokens:</b> '+t.length+' pieces</p>'+chips(t)});
  f.innerHTML=h})();

// 2a. the toy, merge by merge
function toy(i){const f=el('l1-bpe');if(!f)return;const w=W(f),nw=w<460,S=D.toy[i],x2=nw?0:w*.56,y2=nw?196:0,cs=nw?25:24;let b=T(2,14,'The training text: '+S.n+' pieces',{fs:12.5,w:600});
  const win=S.p[0],ws=S.w;
  ws.forEach(([k,n],r)=>{const p=k,y=26+r*30;let x=30;b+=T(24,y+17,'×'+n,{fs:12,a:'end',fill:MU});
    p.forEach((s,j)=>{const W0=cs*s.length-3,hit=i<4&&((s===win[0]&&p[j+1]===win[1])||(s===win[1]&&p[j-1]===win[0]));b+=R(x,y,W0,24,hit?OR:s.length>1?'var(--acc2)':'var(--soft)',{st:hit?OR:'var(--line)',op:hit?.85:1,rx:4})+MONO(T(x+W0/2,y+17,s,{fs:13.5,a:'middle',w:600,fill:hit?'#fff':'var(--ink)'}));x+=W0+4})});
  b+=T(x2+2,y2+14,i<4?'How often each pair occurs':'If we went on',{fs:12.5,w:600});
  const m=nw?w-120:w-x2-104;S.p.slice(0,6).forEach((q,r)=>{const y=y2+26+r*24,on=r===0&&i<4,l=m*q[2]/19;b+=MONO(T(x2+62,y+14,q[0]+' + '+q[1],{fs:12.5,a:'end',w:on?700:400}))+R(x2+70,y+2,l,16,on?OR:BL,{op:on?.9:.4,rx:2})+T(x2+75+l,y+14,String(q[2]),{fs:12,w:on?700:400})});
  const yb=nw?y2+186:190;b+=T(2,yb,'Pieces made so far: '+(i?['og','dog','ho','hot'].slice(0,i).join(', '):'none'),{fs:12,fill:MU});
  put(f,w,yb+8,b,'The five words after '+i+' merges: '+S.n+' pieces; '+(i<4?'the commonest pair is '+win[0]+' and '+win[1]+' with '+win[2]:'finished'))}
const tA=el('l1-bpe-card')?RD.anim({card:'l1-bpe-card',ctl:'l1-bpe-ctl',n:5,ms:5200,label:'Merge',list:'sx-l1-bpe',draw:toy}):null;

// 2b. robin's merges on the sentence
const GK=['0','1','2','7','20','50','255','1791','3839'];let gk=0;
function grow(){const f=el('l1-grow'),c=el('l1-growc');if(!f||!c)return;seg(c,GK.map(k=>(+k).toLocaleString('en-US')),()=>gk,i=>{gk=i;grow()});const p=D.grow[GK[gk]];
  f.innerHTML=chips(p)+'<p class="l1-lab"><b>'+p.length+' pieces</b> after '+(+GK[gk]).toLocaleString('en-US')+' merge'+(gk===1?'':'s')+'</p>'}

// 3a. encoding " bones"
function enc(i){const f=el('l1-enc');if(!f)return;const w=W(f),S=D.bones[i],cw=Math.min(54,(w-10)/6);let b='',x=Math.max(4,(w-cw*6)/2);const lo=Math.min(...S.r.filter(v=>v).concat(1e9));
  const xs=[];S.p.forEach((s,j)=>{const W0=cw*s.length-6,hot=lo<1e9&&(S.r[j]===lo||S.r[j-1]===lo);b+=R(x,26,W0,42,hot?'var(--acc2)':'var(--soft)',{st:hot?OR:'var(--line)',sw:hot?2:1,rx:6})+MONO(T(x+W0/2,53,dot(s),{fs:18,a:'middle',w:600}));x+=W0+6;xs.push(x-3)});
  S.r.forEach((r,j)=>{const X=xs[j],on=r===lo;b+=L(X,71,X,84,on?OR:MU,{sw:on?2:1})+T(X,99,r?r.toLocaleString('en-US'):'none',{fs:12.5,a:'middle',w:on?700:400,fill:on?OR:MU})});
  b+=T(w/2,14,S.p.length+' pieces',{fs:12,a:'middle',fill:MU})+T(w/2,126,lo<1e9?'earliest merge that fits: number '+lo.toLocaleString('en-US'):'no merge fits: finished',{fs:12.5,a:'middle',w:600});
  put(f,w,134,b,'Encoding bones, step '+(i+1)+': '+S.p.map(dot).join(' and ')+(lo<1e9?', earliest merge '+lo:', finished'))}
const tE=el('l1-enc-card')?RD.anim({card:'l1-enc-card',ctl:'l1-enc-ctl',n:5,ms:4800,label:'Step',list:'sx-l1-enc',draw:enc}):null;
// 3b. the reader's own text
(function(){const a=el('l1-try'),f=el('l1-tryo');if(!a||!f||!window.TKG||!window.TKR)return;
  const go=()=>{const ids=TKG.encode(a.value,3839),n=[...a.value].length;f.innerHTML=chips(ids.map(d=>{const p=TKR.piece(d);return{p:p.s!=null?p.s:'byte '+p.hex,i:d}}))+'<p class="l1-lab"><b>'+ids.length+' token'+(ids.length===1?'':'s')+'</b> for '+n+' characters</p>'};a.addEventListener('input',go);go()})();

// 4. the two traps
(function(){const f=el('l1-traps');if(!f)return;const E='<|endoftext|>',s=(p,i)=>({p,i,sp:1});
  f.innerHTML='<p class="l1-lab"><b>Trap 1.</b> A user types <code>The end.'+esc(E)+'</code></p><p class="l1-lab">As it comes: 4 tokens, one of them real</p>'+chips([{p:'The',i:372},{p:' end',i:830},{p:'.',i:14},s(E,0)])+'<p class="l1-lab">Special tokens switched off: 11 ordinary tokens</p>'+chips(window.TKG&&window.TKR?TKG.encode('The end.'+E,3839).map(d=>TKR.piece(d).s):[E])+
  '<hr style="border:0;border-top:1px solid var(--line);margin:12px 0 4px"><p class="l1-lab"><b>Trap 2.</b> The start token, added by two programs</p><p class="l1-lab">Wrong</p>'+chips([s('<bos>',2),s('<bos>',2),s('<start_of_turn>',105),{p:'...'}])+'<p class="l1-lab">Right</p>'+chips([s('<bos>',2),s('<start_of_turn>',105),{p:'...'}])})();

// 5. work against vocabulary size
function voc(){const f=el('l1-voc');if(!f)return;const w=W(f),V=D.voc,u=V[4][3]+V[4][4],x0=70,rh=25,m=(w-x0-44)/3.7;let b=R(x0,2,12,12,GR)+T(x0+16,12,'blocks',{fs:11.5})+R(x0+74,2,12,12,PU)+T(x0+90,12,'scoring every row',{fs:11.5})+T(x0-8,12,'tokens',{fs:11.5,a:'end',fill:MU});
  V.forEach((r,i)=>{const y=22+i*rh,a=m*r[3]/u,c=m*r[4]/u,on=i===4;b+=T(x0-8,y+15,r[0].toLocaleString('en-US'),{fs:12,a:'end',w:on?700:400})+R(x0,y+2,a,18,GR,{op:on?1:.6,rx:2})+R(x0+a,y+2,c,18,PU,{op:on?1:.6,rx:2})+T(x0+a+c+6,y+15,r[5].toFixed(2),{fs:12,w:on?700:400})});
  put(f,w,22+9*rh+4,b,'Work in training for the same stories: 3.67 at 257 tokens, 1.21 at 1,024, 1 at 4,096, 1.17 at 16,384, 1.66 at 43,702')}

// 6a. digits lined up
(function(){const f=el('l1-dig');if(!f)return;const row=(g,n)=>{const t=g.join('').length;let c='<td class="n"></td>'.repeat(n-t),k=t;g.forEach((s,i)=>[...s].forEach(d=>{k--;c+='<td class="'+(i%2?'o':'')+(k===0?' u':'')+'">'+d+'</td>'}));return '<tr>'+c+'</tr>'};
  const bl=(h,a,b,t)=>'<p class="l1-lab"><b>'+h+'</b> '+t+'</p><table class="l1-dg">'+row(a,6)+row(b,6)+'</table>';
  f.innerHTML=bl('Plain:',['123','45'],['678','9'],'last pieces 45 and 9')+bl('With commas:',['12',',','345'],['6',',','789'],'last pieces 345 and 789')})();
// 6b. the two tests
function tests(){const f=el('l1-tests');if(!f)return;const w=W(f);let b='';D.tests.forEach((t,i)=>{const y=2+i*44+(i>1?10:0),l=(w-112)*t[1]/t[2];b+=T(2,y+12,t[0],{fs:12.5})+R(2,y+18,w-112,16,'var(--soft)',{st:'var(--line)',rx:2})+R(2,y+18,l,16,i>1?BL:OR,{op:i%2?1:.55,rx:2})+T(w-104,y+31,t[1]+' of '+t[2]+' right',{fs:12,w:600})});put(f,w,186,b,'Additions right: 3 of 100 plain, 19 with commas; letters right: 13 of 24, 14 spelled out')}

// 7a. neighbours
const NW=Object.keys(D.near.robin);let ni=0;
function near(){const f=el('l1-near'),c=el('l1-nearc');if(!f||!c)return;seg(c,NW,()=>ni,i=>{ni=i;near()});const w=W(f),hw=w/2;let b='';
  ['robin','guest'].forEach((m,k)=>{const X=k*hw+(k?6:0),lw=Math.min(92,hw*.5),mx=hw-lw-48;b+=T(X+2,13,k?'the guest':'robin',{fs:12.5,w:600});
    D.near[m][NW[ni]].forEach((q,r)=>{const y=22+r*25;b+=T(X+lw,y+15,dot(q[0]),{fs:12.5,a:'end'})+R(X+lw+6,y+3,mx*q[1],16,k?GR:BL,{op:.7,rx:2})+T(X+lw+10+mx*q[1],y+15,q[1].toFixed(2),{fs:11.5})})});
  put(f,w,175,b,'Nearest neighbours of '+NW[ni]+': robin '+D.near.robin[NW[ni]].slice(0,3).map(q=>q[0]).join(',')+'; guest '+D.near.guest[NW[ni]].slice(0,3).map(q=>q[0]).join(','))}

// 7b. king
function king(){const f=el('l1-king');if(!f)return;const w=W(f),IN=[' king',' woman',' man'],lw=78,mx=w-lw-50;let b='';
  D.king.robin.forEach((q,r)=>{const y=2+r*27,c=IN.includes(q[0])?OR:q[0]===' queen'?BL:MU;b+=T(lw,y+16,dot(q[0]),{fs:12.5,a:'end',w:q[0]===' queen'?700:400})+R(lw+6,y+3,mx*q[1]/.7,18,c,{op:c===MU?.4:.85,rx:2})+T(lw+11+mx*q[1]/.7,y+16,q[1].toFixed(2),{fs:12})});
  put(f,w,140,b,'Closest rows in robin to king minus man plus woman: king 0.68, queen 0.58, woman 0.54')}

// 7c. split words, block by block
function split(){const f=el('l1-split');if(!f)return;const w=W(f),h=230,x0=36,x1=w-8,y0=h-36,y1=34,n=24,X=i=>x0+(x1-x0)*i/n,Y=v=>y0-(y0-y1)*v;let b='';
  [0,.25,.5,.75,1].forEach(v=>{b+=L(x0,Y(v),x1,Y(v))+T(x0-5,Y(v)+4,(v*100)+'%',{fs:11,a:'end',fill:MU})});[0,3,6,12,18,24].forEach(i=>{b+=T(X(i),y0+15,String(i),{fs:11,a:'middle',fill:MU})});b+=T((x0+x1)/2,h-4,'blocks passed',{fs:11.5,a:'middle',fill:MU});
  const li=(a,c,d)=>'<polyline fill="none" stroke="'+c+'" stroke-width="2.2"'+(d?' stroke-dasharray="5 4"':'')+' points="'+a.map((v,i)=>r1(X(i))+','+r1(Y(v))).join(' ')+'"/>';
  const S=D.split;b+=li(S.guest.r,GR,1)+li(S.robin.r,BL,1)+li(S.guest.s,GR)+li(S.robin.s,BL)+'<circle cx="'+r1(X(3))+'" cy="'+r1(Y(S.guest.s[3]))+'" r="4" fill="'+GR+'"/>';
  b+=L(x0,12,x0+22,12,GR,{sw:3})+T(x0+27,16,'guest',{fs:12})+L(x0+78,12,x0+100,12,BL,{sw:3})+T(x0+105,16,'robin (8 blocks)',{fs:12});
  put(f,w,h,b,'Split words recognised: guest 12% before the first block, 46% after one, 93% after three; robin 18% rising to 41%')}

// 7d. links blocked
function cut(){const f=el('l1-cut');if(!f)return;const w=W(f);let b='';D.cut.forEach((t,i)=>{const y=2+i*44,l=(w-80)*t[1]/35;b+=T(2,y+12,t[0],{fs:12.5})+R(2,y+18,w-80,16,'var(--soft)',{st:'var(--line)',rx:2})+R(2,y+18,l,16,i===2?OR:GR,{op:.85,rx:2})+T(w-70,y+31,t[1]+' of 35',{fs:12,w:600})});put(f,w,134,b,'Capitals right: 22 of 35 with nothing blocked, 22 when later words cannot read piece 1, 3 when piece 2 cannot read piece 1')}

const ALL=()=>{cut();grow();voc();tests();near();king();split();if(tA)tA.redraw();if(tE)tE.redraw()};
const mo=el('l1-more');if(mo&&mo.addEventListener)mo.addEventListener('toggle',split);
ALL();RD.onRender(ALL);RD.onResize(ALL);
})();
