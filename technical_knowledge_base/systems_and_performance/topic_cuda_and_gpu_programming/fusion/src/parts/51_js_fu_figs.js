// The figures of lesson 13, 2D: the course's shared drawings (CUW) and 50_js_fu_data.js (FUD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.FUD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=FUD,A='var(--c1)',L='var(--c2)',K='var(--c3)',O='var(--c4)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('fu-strip').innerHTML=CUW.strip({lesson:13});$('fu-place').textContent=CUW.place(13);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const arr=(x1,y1,x2,y2,c,o)=>'<g'+(o&&o.c?' class="'+o.c+'"':'')+'>'+CUW.arrow(x1,y1,x2,y2,{c:c,w:(o&&o.w)||2.2})+'</g>',mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle',fs:13},o));
  const say=(W,y,s,c)=>{const t=CUW.wrap(s,W-20,12.5);return [rect(1,y,W-2,t.length*17+10,mix(c||M,10),c||LN,{rx:7})+t.map((q,i)=>mid(W/2,y+18+i*17,q,{fs:12.5,w:600})).join(''),y+t.length*17+12]};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const COL={scale:A,mask:L,softmax:K,joined:G},US=v=>num(Math.round(v))+' µs';

  // ---- boxes as long as their time: rows of [name, [[label, µs, colour], ...]]
  function lanes(W,rows,max,aria){let q='',y=2;rows.forEach(([n,p])=>{q+=T(1,y+12,n,{fs:12.5,w:700});y+=19;let x=1,leg=[];p.forEach(([l,v,c],i)=>{const w=v/max*(W-2);q+=rect(x+.5,y,w-1.5,30,mix(c,34),c,{rx:4});if(CUW.textWidth(l,12.5)*1.05<w-6)q+=mid(x+w/2,y+19.5,l,{fs:12.5});else{q+=mid(x+w/2,y+19.5,String.fromCharCode(97+i),{fs:12.5,w:700});leg.push(String.fromCharCode(97+i)+': '+l)}x+=w});y+=36;if(leg.length){CUW.wrap(leg.join(', '),W-4,12.5).forEach(t=>{q+=T(1,y+11,t,{fs:12.5});y+=16})}y+=8});return CUW.svg(W,y-4,q,aria)}
  fig('fu-hero',W=>lanes(W,[['three kernels: '+US(D.us.three),[['scale',D.us.scale,A],['mask',D.us.mask,L],['softmax',D.us.softmax,K]]],['one kernel: '+US(D.us.joined),[['all three',D.us.joined,G]]]],D.us.scale+D.us.mask+D.us.softmax,'Three kernels take '+US(D.us.three)+', one joined kernel '+US(D.us.joined)));
  fig('fu-torch',W=>lanes(W,[['line by line: '+US(D.py.line),[['x * 0.125',D.py.mul,A],['copy',D.py.fill/2,M],['fill',D.py.fill/2,L],['softmax',D.py.soft,K]]],['torch.compile: '+US(D.py.comp),[['one kernel',D.py.comp,O]]],['our joined kernel: '+US(D.py.ours),[['joined',D.py.ours,G]]]],D.py.mul+D.py.fill+D.py.soft,'PyTorch line by line launches four times and takes '+US(D.py.line)+'; compiled '+US(D.py.comp)+'; our kernel '+US(D.py.ours)));

  // ---- the tables of paper
  const X=[[2,1.2,.6,3],[.8,2.6,1.4,.2],[2.2,4.2,2.8,3.2],[1.6,.4,3.6,2.4]],hid=(r,c)=>c>r,SA=X.map(R=>R.map(v=>v*.5)),SB=SA.map((R,r)=>R.map((v,c)=>hid(r,c)?-Infinity:v)),SY=SB.map(R=>{const m=Math.max(...R),e=R.map(v=>Math.exp(v-m)),s=e.reduce((a,b)=>a+b);return e.map(v=>v/s)});
  window.FUP={X,SA,SB,SY};const f1=v=>v===-Infinity?'−∞':v.toFixed(1),f2=v=>v===0?'0':v.toFixed(2);
  const tab=(x,y,cw,ch,m,f,st)=>[0,1,2,3].map(r=>[0,1,2,3].map(c=>{const q=st(r,c)||{},v=m?f(m[r][c]):'';return rect(x+c*cw+1,y+r*ch+1,cw-2,ch-2,mix(q.c||M,q.p===undefined?6:q.p),q.c||LN,{rx:3,sw:q.sw||1,d:!m,c:q.n?'rd-new':''})+(v?mid(x+(c+.5)*cw,y+(r+.5)*ch+4.5,v,{fs:12,w:r===2?700:0}):'')}).join('')).join('');
  const S1=[{n:0,h:0,note:'only x is filled; a, b and y are empty'},{k:'scale',rd:0,n:16,h:1,note:'scale reads x: 16 numbers'},{k:'scale',wr:1,n:32,h:2,note:'scale writes a: 16 numbers'},{k:'mask',rd:1,n:42,h:2,note:'mask reads the scores of a that are not hidden: 10'},{k:'mask',wr:2,n:58,h:3,note:'mask writes b: 16 numbers'},{k:'softmax',rd:2,n:74,h:3,note:'softmax reads b: 16 numbers'},{k:'softmax',wr:3,n:90,h:4,note:'softmax writes y: 16 numbers. 58 of the 90 were for a and b'}];
  const NM=['x, the scores','a, scaled','b, masked','y, the shares'],MS=[X,SA,SB,SY];
  function sceneA(W,s){const gap=16,cw=Math.min(44,(W-gap-14)/8),ch=22,tw=4*cw,x0=(W-2*tw-gap)/2,th=4*ch+24,mem=2*th+30;
    let q=rect(1,1,W-2,mem,mix(O,5),O,{rx:10})+T(10,17,'device memory',{fs:12.5,w:700});const act=s.rd!==undefined?s.rd:s.wr;
    for(let t=0;t<4;t++){const x=x0+(t%2)*(tw+gap),y=24+(t>>1)*th,on=t===act,full=s.k?(t===0||t<=(s.wr===undefined?s.rd:s.wr)):t===0;q+=T(x,y+12,NM[t],{fs:12.5,w:on?700:0,fill:on?I:M})+tab(x,y+17,cw,ch,full?MS[t]:null,t===3?f2:f1,(r,c)=>on?(s.k==='mask'&&s.rd!==undefined&&hid(r,c)?{p:3}:{c:COL[s.k],p:36,sw:1.6,n:1}):{})}
    const y1=mem+42,yc=y1+44;q+=rect(1,y1,W-2,44,mix(s.k?COL[s.k]:M,s.k?16:5),s.k?COL[s.k]:LN,{rx:10})+T(12,y1+27,s.k?'the chip runs: '+s.k:'the chip',{w:700});
    if(s.k){const d=s.rd!==undefined,x=W/2;q+=d?arr(x,mem+4,x,y1-4,COL[s.k],{w:4,c:'rd-new'}):arr(x,y1-4,x,mem+4,COL[s.k],{w:4,c:'rd-new'});q+=T(x+14,mem+25,d?'read':'written',{fs:12.5,w:700})}
    q+=T(W-12,y1+27,'passed so far: '+s.n,{a:'end',w:700});const [n,y]=say(W,yc+10,s.note,s.n===90?B:null);return CUW.svg(W,y,q+n,s.note)}
  const lanesB=['2.2','4.2','2.8','hidden'],e=[1.1,2.1,1.4].map(v=>Math.exp(v-2.1)),su=e.reduce((a,b)=>a+b),S2=[{v:['2.2','4.2','2.8','–'],n:10,r:1,note:'read: 3 of the 4 lanes, because score 3 is hidden'},{v:['1.1','2.1','1.4','−∞'],n:10,note:'scale and mask: in the register'},{v:['1.1','2.1','1.4','−∞'],m:'2.1',x:1,n:10,note:'the lanes compare: the largest is 2.1'},{v:[...e.map(f2),'0'].map(v=>v==='1.00'?'1':v),m:'2.1',n:10,note:'take 2.1 away, then exp'},{v:[...e.map(f2),'0'].map(v=>v==='1.00'?'1':v),m:'2.1',s:f2(su),x:1,n:10,note:'the lanes add up: '+f2(su)},{v:[...e.map(v=>f2(v/su)),'0'],m:'2.1',s:f2(su),n:26,w:1,note:'divide and write. 26 numbers passed in place of 90'}];
  function sceneB(W,s){const cw=Math.min(74,(W-24)/4),x0=(W-4*cw)/2,row=(y,vals,on,c,dash)=>vals.map((v,i)=>rect(x0+i*cw+2,y,cw-4,28,mix(c,on&&v!==''?36:6),on?c:LN,{rx:4,d:dash})+mid(x0+(i+.5)*cw,y+18.5,v,{fs:13,w:700})).join('');
    let q=rect(1,1,W-2,74,mix(O,5),O,{rx:10})+T(10,17,'device memory: x, row 2',{fs:12.5,w:700})+row(30,X[2].map(f1),s.r,O);const y1=112,hh=124,yy=y1+hh+38;
    for(let i=0;i<4;i++){const x=x0+(i+.5)*cw;if(s.r&&i<3)q+=arr(x,62,x,y1-3,O,{c:'rd-new'})}
    q+=rect(1,y1,W-2,hh,mix(G,6),G,{rx:10})+T(10,y1+16,'one warp on the chip',{fs:12.5,w:700})+row(y1+28,s.v,1,G);for(let i=0;i<4;i++)q+=mid(x0+(i+.5)*cw,y1+72,'lane '+i,{fs:12.5});
    if(s.x)q+='<path d="M'+r1(x0+cw/2)+' '+(y1+79)+'H'+r1(x0+3.5*cw)+'" stroke="'+K+'" stroke-width="3" class="rd-new"/>';
    if(s.m)q+=mid(W/2,y1+106,'every lane knows: largest '+s.m+(s.s?', sum '+s.s:''),{fs:12.5,w:700});
    q+=rect(1,yy,W-2,86,mix(O,5),O,{rx:10})+row(yy+28,s.w?s.v:['','','',''],s.w,G,!s.w)+T(10,yy+77,'device memory: y, row 2',{fs:12.5,w:700});
    if(s.w)for(let i=0;i<4;i++){const x=x0+(i+.5)*cw;q+=arr(x,y1+hh+2,x,yy+26,G,{c:'rd-new'})}
    const y2=yy+94;q+=T(1,y2+12,'passed so far, all four rows: '+s.n,{fs:13,w:700});const [n,y]=say(W,y2+22,s.note,s.w?G:null);return CUW.svg(W,y,q+n,s.note)}
  const play=(k,S,f,label,ms)=>{const el=$('fu-dr-'+k),q=RD.anim({card:'fu-fig-'+k,ctl:'fu-ctl-'+k,n:S.length,draw:i=>{el.innerHTML=f(RD.width(el),S[i])},ms:ms||5200,label:label,list:'fu-sx-'+k});RD.onResize(()=>q.redraw())};

  // ---- the steps of the three kernels beside the joined one
  fig('fu-steps',W=>{const w=(W-14)/2,x2=w+14,h=25,P=[['read x',A,0],['scale',A,1],['write a',A,2],['read a',L,2],['mask',L,1],['write b',L,2],['read b',K,2],['largest',K,1],['exp',K,1],['sum',K,1],['divide',K,1],['write y',K,0]];let q=mid(w/2,14,'three kernels',{w:700})+mid(x2+w/2,14,'joined',{w:700}),y=24;const Y=[];
    P.forEach(([n,c,t],i)=>{if(i===3||i===6)y+=9;Y.push(y);const io=t!==1;q+=rect(1,y,w-2,h-3,mix(c,io?8:34),t===2?B:c,{rx:4,d:t===2})+mid(w/2,y+15.5,n,{fs:12.5,w:t===2?0:600});y+=h});
    P.forEach(([n,c,t],i)=>{if(t===2)return;q+=rect(x2,Y[i],w-2,h-3,mix(c,t?34:8),c,{rx:4})+mid(x2+w/2,Y[i]+15.5,n,{fs:12.5,w:600})});[[2,3],[5,6]].forEach(([a,b])=>{const m=(Y[a]+Y[b]+h)/2;q+=arr(x2+w/2,Y[a]-2,x2+w/2,Y[b]+h+1,G)+T(x2+w/2+9,m+2,'in a register',{fs:12.5})});
    return CUW.svg(W,y+2,q,'Three kernels: read x, scale, write a, read a, mask, write b, read b, largest, exp, sum, divide, write y. Joined: the same without writing and reading a and b')});

  // ---- bytes above, time below
  fig('fu-gb',W=>{const H=302,F=537,rows=[['three kernels: 2,986 MB',[[H,G],[F-H,B],[F,M],[H,M],[F,M],[F,M],[F,G]]],['joined: 839 MB',[[H,G],[F,G]]]],max=2986;let q='',y=2;rows.forEach(([n,p])=>{q+=T(1,y+12,n,{fs:12.5,w:700});y+=18;let x=1;p.forEach(([v,c])=>{const w=v/max*(W-3);q+=rect(x,y,w-1,24,mix(c,c===M?24:46),c,{rx:2});x+=w});y+=34});
    [[G,'what the task needs: visible scores in, shares out'],[M,'a and b, written and read'],[B,'hidden scores, read by scale']].forEach(([c,n])=>{q+=rect(2,y,14,12,mix(c,c===M?24:46),c,{rx:2});CUW.wrap(n,W-28,12.5).forEach(t=>{q+=T(23,y+11,t,{fs:12.5});y+=17});y+=2});y+=10;
    [['three kernels',D.us.three,M],['joined',D.us.joined,G]].forEach(([n,v,c])=>{q+=T(1,y+12,n+': '+US(v),{fs:12.5,w:700});y+=18;q+=rect(1,y,v/D.us.three*(W-3),24,mix(c,34),c,{rx:2});y+=34});return CUW.svg(W,y-6,q,'Three kernels move 2,986 megabytes, of which 839 are needed by the task; the joined kernel moves 839')});

  // ---- sizes: each pair scaled to its three kernels
  fig('fu-sizes',W=>{let q='',y=2;[2048,131072,262144,2097152].forEach(r=>{const z=D.sizes[r],f=v=>v>=100?num(Math.round(v)):v.toFixed(1);q+=T(1,y+12,num(r)+' rows',{fs:12.5,w:700});y+=18;[['three',z[0],z[2],M],['one',z[1],z[3],G]].forEach(([n,v,o,c])=>{const w=v/z[0]*(W-3);q+=rect(1,y,w,20,'none',c,{rx:3})+rect(1,y,o/z[0]*(W-3),20,mix(c,42),c,{rx:3});const t=n+': '+f(v)+' µs';q+=T(CUW.textWidth(t,12.5)*1.1+10>w?w+7:7,y+14.5,t,{fs:12.5,w:600});y+=24});y+=10});return CUW.svg(W,y-8,q,'Joined and separate times at four sizes, with the time of empty launches')});

  // ---- who has the number I need
  fig('fu-who3',W=>{const g=8,bw=(W-2*g)/3,s=bw/8.6;let q='',y=2;[['its own number: join',G,(b,r,c)=>b===1&&r===1&&c===2],['its row: join',G,(b,r)=>b===1&&r===1],['all numbers: cut here',B,()=>true]].forEach(([n,col,on])=>{q+=T(1,y+12,n,{fs:13,w:700});y+=20;for(let b=0;b<3;b++){const x=b*(bw+g),px=(bw-8*s)/2;q+=rect(x+.7,y,bw-1.4,3*s+2*px,mix(K,6),K,{rx:6});for(let r=0;r<3;r++)for(let c=0;c<8;c++){const me=b===1&&r===1&&c===2;q+=rect(x+px+c*s+.8,y+px+r*s+.8,s-1.6,s-1.6,on(b,r,c)?mix(col,46):mix(M,8),me?I:on(b,r,c)?col:LN,{rx:2,sw:me?2.4:1})}}y+=3*s+(bw-8*s)+4;for(let b=0;b<3;b++)q+=mid(b*(bw+g)+bw/2,y+11,W<330?'block '+b:'thread block '+b,{fs:12});y+=26});return CUW.svg(W,y-8,q,'A thread that needs its own number or its row finds it in its thread block; a thread that needs all numbers needs those of all thread blocks')});

  // ---- case 1
  fig('fu-twice',W=>{const max=D.tw.both;let q='',y=2;const box=(x,y,w,t,c)=>rect(x,y,w,26,mix(c,28),c,{rx:5})+mid(x+w/2,y+17,t,{fs:12.5,w:600});
    [['three kernels: 6 trips',D.tw.three,[['work',B],['half',A],['plus',K]],[1,2,3]],['joined into both: 4 trips, work twice',D.tw.both,[['work, half',B],['work, plus',B]],[1,2]],['all in one: 3 trips, work once',D.tw.all,[['work, half, plus',G]],[1]]].forEach(([n,v,bx])=>{q+=T(1,y+12,n,{fs:12.5,w:700});y+=18;const w=(W-2-8*(bx.length-1))/bx.length;bx.forEach(([t,c],i)=>{const x=1+i*(w+8),o=bx.length===1?2:1;q+=arr(x+w*.25,y,x+w*.25,y+17,O);q+=box(x,y+18,w,t,c);for(let k=0;k<o;k++)q+=arr(x+w*(.72+k*.14),y+45,x+w*(.72+k*.14),y+62,O)});y+=66;q+=rect(1,y,v/max*(W-3),16,mix(n.startsWith('joined')?B:n.startsWith('all')?G:M,36),LN,{rx:3})+T(7,y+12.5,US(v),{fs:12.5,w:700});y+=32});return CUW.svg(W,y-10,q,'Three kernels '+US(D.tw.three)+', joined into both users '+US(D.tw.both)+', all in one '+US(D.tw.all))});
  // ---- case 2: lines over the length of a row
  fig('fu-long',W=>{const X0=[64,1024,4096,8192,16384],H=190,l=40,r=10,t=26,b=36,x=i=>l+i/(X0.length-1)*(W-l-r-14)+4,yv=v=>t+(1-v/2500)*(H-t-b);let q='';[0,500,1000,1500,2000,2500].forEach(v=>{q+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+r1(yv(v))+'" y2="'+r1(yv(v))+'" stroke="'+LN+'"/>'+T(l-5,yv(v)+4,num(v),{a:'end',fs:12,fill:M})});X0.forEach((v,i)=>q+=mid(x(i),H-b+17,num(v),{fs:12}));q+=T(1,12,'µs',{fs:12,fill:M})+mid((l+W-r)/2,H-3,'scores in a row',{fs:12.5});
    [[0,M,'three kernels',-8],[1,B,'joined, row held',0],[2,G,'joined, row read again',0]].forEach(([k,c])=>{q+='<polyline fill="none" stroke="'+c+'" stroke-width="2.4" points="'+X0.map((v,i)=>r1(x(i))+','+r1(yv(D.long[v][k]))).join(' ')+'"/>'+X0.map((v,i)=>'<circle cx="'+r1(x(i))+'" cy="'+r1(yv(D.long[v][k]))+'" r="3.6" fill="'+c+'"/>').join('')});let y=H+8;[[M,'three kernels'],[B,'joined, row held in registers'],[G,'joined, row read again']].forEach(([c,n])=>{q+=rect(2,y+3,18,4,c)+T(27,y+10,n,{fs:12.5});y+=18});
    return CUW.svg(W,y,q,'Holding the row in registers is best up to 8,192 scores in a row; at 16,384 reading again is faster')});
  play('a',S1,sceneA,'Step of the three kernels');play('b',S2,sceneB,'Step of the joined kernel');

  // ---- the live box: trips and least times are the text's rules, the measured times are lesson13/out/chain.txt
  const NN=[131072,16777216,268435456],calc=(k,n,keep)=>{const mb=n*4/1e6,q=tr=>({trips:tr,mb:tr*mb,near:tr*mb/7,far:tr*mb/1.7});return {apart:q(2*k),one:q(keep?k+1:2),where:n===NN[0]?'near':n===NN[2]?'far':'mixed',m:D.chain.find(c=>c[0]===n&&c[1]===k)}};window.FUB={calc};
  const opt=(id,A0,f,v)=>{$(id).innerHTML=A0.map((x,i)=>'<option value="'+i+'"'+(i===v?' selected':'')+'>'+f(x)+'</option>').join('');$(id).addEventListener('change',live)};
  function live(){const k=2+ +$('fu-k').value,n=NN[+$('fu-n').value],keep=$('fu-keep').checked,q=calc(k,n,keep),mj=keep?q.m[4]:q.m[3],ma=q.m[2],f=v=>v>=100?num(Math.round(v)):v.toFixed(1),box=(a,b)=>'<div><div class="k">'+a+'</div><div class="v">'+b+'</div></div>',g=v=>v>=10?num(Math.round(v)):v.toFixed(1),lt=a=>q.where==='mixed'?f(a.near)+' to '+f(a.far):f(a[q.where]);
    $('fu-big').innerHTML=box('trips, apart → joined',q.apart.trips+' → '+q.one.trips)+box('MB, apart → joined',g(q.apart.mb)+' → '+g(q.one.mb))+box('least time for the bytes, µs',lt(q.apart)+' → '+lt(q.one))+box('measured, µs',f(ma)+' → '+f(mj));
    const x=(ma/mj).toFixed(1);$('fu-say').innerHTML='<b>'+x+(x==='1.0'?' times: no gain.</b> ':' times faster.</b> ')+(q.where==='near'?'All arrays fit into the L2 cache, and the bytes need next to nothing. What you save is '+(k-1)+(k===2?' launch.':' launches.'):q.where==='mixed'?'One array is 67 MB. A middle result is read again right after it was written, so a part of it still lies in the L2 cache. The least time is between "all from the L2 cache" and "all from device memory".':'The bytes decide: '+q.apart.trips+' trips against '+q.one.trips+'. A launch more or less cannot be seen here.')+(keep?' Every middle result is still written, but none is read again.':'')}
  opt('fu-k',[2,3,4,5,6],x=>x,1);opt('fu-n',NN,num,2);$('fu-keep').addEventListener('change',live);stat.push(live);

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
