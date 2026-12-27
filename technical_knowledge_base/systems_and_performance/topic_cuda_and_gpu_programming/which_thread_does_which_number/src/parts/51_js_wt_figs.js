// The figures of lesson 2, 2D: the course's shared drawings (CUW) and 50_js_wt_data.js (WTD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.WTD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=WTD,A='var(--c1)',L='var(--c2)',K='var(--c3)',P='var(--c4)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('wt-strip').innerHTML=CUW.strip({lesson:2});$('wt-place').textContent=CUW.place(2);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const say=(x,y,s,w,o)=>{const t=CUW.wrap(s,w,(o&&o.fs)||12.5);return [t.map((q,i)=>T(x,y+13+i*17,q,Object.assign({fs:12.5},o))).join(''),y+t.length*17+4]};
  const box=(y,s,W,c)=>{const t=CUW.wrap(s,W-22,12.5);return [rect(1,y,W-2,t.length*17+10,mix(c||M,12),c||LN,{rx:7})+t.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join(''),y+t.length*17+14]};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const btn=(el,X,cur,f)=>{el.innerHTML=X.map(([v,t])=>'<button data-m="'+v+'"'+(String(v)===String(cur)?' class="on"':'')+'>'+t+'</button>').join('');el.onclick=e=>{const q=e.target.closest('button');if(q)f(q.dataset.m)}};

  // ---- the puzzle: the wrong places as they were written down
  fig('wt-hero',W=>{const x0=34,cw=(W-x0-3)/43,ch=Math.min(cw*.72,7);let b='';[0,5,10,20,30,42].forEach(c=>{b+=T(x0+(c+.5)*cw,12,c,{a:'middle',fs:11.5,fill:M})});
    for(let r=0;r<64;r++){const y=18+r*ch,w=D.map[r];if(r%16===0||r===63)b+=T(x0-5,y+ch/2+4,r,{a:'end',fs:11.5,fill:M});b+=rect(x0,y,43*cw,ch-.8,mix(A,16),'none',{rx:0});w.forEach(c=>{b+=rect(x0+c*cw+.4,y,cw-.8,ch-.8,B,'none',{rx:0})})}
    for(let c=1;c<43;c++)b+='<line x1="'+r1(x0+c*cw)+'" x2="'+r1(x0+c*cw)+'" y1="18" y2="'+r1(18+64*ch)+'" stroke="var(--card)" stroke-width=".8"/>';
    const y=22+64*ch;b+=rect(x0,y+3,12,12,B,'none',{rx:2})+T(x0+18,y+13.5,D.wrong+' wrong',{fs:12.5,w:600})+rect(x0+110,y+3,12,12,mix(A,30),A,{rx:2})+T(x0+128,y+13.5,num(2752-D.wrong)+' right',{fs:12.5});
    return CUW.svg(W,y+20,b,'64 rows and 43 columns of results. '+D.wrong+' are wrong, all in columns 0 to 4')});

  // ---- ten numbers, twelve threads
  const X=[1.5,-2,3,.5,-4,5,2.5,-1,6,-3.5];let ti=6;
  const ten=()=>{const el=$('wt-ten');el.innerHTML=CUW.blocks({width:RD.width(el),data:X,out:X.map(v=>v+100),block:4,thread:ti})};
  const tsel=v=>{ti=+v;btn($('wt-tseg'),[...Array(12)].map((_,i)=>[i,Math.floor(i/4)+', '+i%4]),ti,tsel);ten()};tsel(6);stat.push(ten);

  // ---- number 1,000 in thread blocks of 256
  fig('wt-thousand',W=>{const h=30,x0=2,w=W-6,X1=t=>x0+t/256*w;let b='',y=2;for(let k=0;k<4;k++){const on=k===3;b+=T(x0,y+13,'thread block '+k+': '+(k*256)+' to '+(k*256+255),{fs:12.5,w:on?700:0})+rect(x0,y+19,w,h,mix(A,on?8:26),A,{sw:1.1});
      if(on)b+=rect(x0,y+19,X1(232)-x0,h,mix(L,26),L,{sw:1.2})+T((x0+X1(232))/2,y+39,'232 further',{a:'middle',fs:12.5,w:700});else b+=T(x0+w/2-10,y+39,'256 numbers',{a:'middle',fs:12.5});
      b+='<line x1="'+r1(X1(232.5))+'" x2="'+r1(X1(232.5))+'" y1="'+(y+(on?14:19))+'" y2="'+(y+(on?54:49))+'" stroke="'+(on?L:M)+'" stroke-width="'+(on?3.4:1.6)+'"'+(on?'':' stroke-dasharray="3 3"')+'/>'+T(X1(232.5)-(on?0:5),y+(on?68:39),num(k*256+232),{a:on?'middle':'end',fs:12,w:on?700:0,fill:on?I:M});y+=58}
    y+=16;const [q,y2]=box(y,'3 × 256 = 768, and 768 + 232 = 1,000',W,L);return CUW.svg(W,y2,b+q,'Three full thread blocks of 256 are 768 numbers. Number 1,000 is 232 further, in thread block 3')});

  // ---- the last thread block of 7 windows
  fig('wt-lastfig',W=>{const w=(W-4)/76;let b=T(2,13,'76 thread blocks',{fs:12.5,w:600});for(let k=0;k<76;k++)b+=rect(2+k*w+.4,20,w-.8,22,k<75?mix(A,45):'none',k<75?A:L,{rx:1,sw:k<75?.6:1.6})+(k===75?rect(2+k*w+.4,36.5,w-.8,5.5,L,'none',{rx:0}):'');
    const y0=72,cw=(W-4)/32,ch=Math.min(cw,16);b+=CUW.arrow(2+75.5*w,44,W-20,y0-8,{c:L,w:1.8})+T(2,y0-8,'thread block 75',{fs:12.5,w:600});
    for(let t=0;t<256;t++){const on=t<64;b+=rect(2+(t%32)*cw+.6,y0+Math.floor(t/32)*ch+.6,cw-1.2,ch-1.2,on?mix(K,55):'none',on?K:M,{rx:1.5,sw:.8,d:!on})}
    const y=y0+8*ch+6;b+=rect(2,y+3,12,12,mix(K,55),K,{rx:2})+T(20,y+13.5,'64 threads work',{fs:12.5})+rect(W/2,y+3,12,12,'none',M,{rx:2,d:true})+T(W/2+18,y+13.5,'192 do nothing',{fs:12.5});return CUW.svg(W,y+20,b,'75 full thread blocks and one in which 64 threads work and 192 do nothing')});

  // ---- animation A: a table becomes a line
  const AS=[{n:0,note:'3 rows, 6 columns'},{n:1,note:'row 0: places 0 to 5'},{n:2,note:'row 1: places 6 to 11'},{n:3,note:'row 2: places 12 to 17'},{n:3,lit:11,note:'row 1, column 5: 1 × 6 + 5 = place 11'}],RC=[A,K,P];
  function sceneA(W,s){const lw=46,cw=Math.min(54,(W-lw-4)/6),h=30;let b='';for(let c=0;c<6;c++)b+=T(lw+(c+.5)*cw,12,c,{a:'middle',fs:12,fill:s.lit&&c===5?I:M,w:s.lit&&c===5?700:0});
    for(let r=0;r<3;r++){b+=T(2,18+r*h+19,'row '+r,{fs:12.5,w:s.lit&&r===1?700:0});for(let c=0;c<6;c++){const i=r*6+c,on=s.lit===i;b+=rect(lw+c*cw+1,18+r*h,cw-2,h-3,on?mix(L,45):mix(RC[r],22),on?L:RC[r],{sw:on?2.6:1.1})+T(lw+(c+.5)*cw,18+r*h+18.5,i,{a:'middle',fs:13,w:on?700:0})}}
    let y=18+3*h+20;b+=T(2,y,'in memory, one line:',{fs:12.5,w:600});y+=8;const per=W>=560?18:W>=300?9:6,w=(W-4)/per;
    for(let i=0;i<18;i++){const r=Math.floor(i/6),vis=r<s.n,on=s.lit===i,yy=y+Math.floor(i/per)*50,x=2+(i%per)*w;b+=rect(x+1,yy,w-2,28,vis?(on?mix(L,45):mix(RC[r],22)):'none',vis?(on?L:RC[r]):LN,{sw:on?2.6:1.1,d:!vis,c:vis&&r===s.n-1&&!s.lit?'rd-new':''})+(vis?T(x+w/2,yy+18.5,i,{a:'middle',fs:13,w:on?700:0}):'');if(i%6===0||i%per===0)b+=T(x+2,yy+42,i%6===0?'row '+r:'',{fs:11.5,fill:vis?I:M})}
    y+=Math.ceil(18/per)*50+2;const [q,y2]=box(y,s.note,W,s.lit?L:null);return CUW.svg(W,y2,b+q,s.note)}

  // ---- which bias does an index read
  let bi=11;const bias=()=>{const el=$('wt-biasfig'),W=RD.width(el),lw=46,cw=Math.min(62,(W-lw-4)/6),h=32,c0=bi%6,r0=Math.floor(bi/6);let b=T(2,31,'bias',{fs:12.5,w:600});
    for(let c=0;c<6;c++){const on=c===c0;b+=T(lw+(c+.5)*cw,11,c,{a:'middle',fs:11.5,fill:on?I:M,w:on?700:0})+rect(lw+c*cw+1,16,cw-2,26,on?mix(P,45):mix(P,14),P,{sw:on?2.4:1})+T(lw+(c+.5)*cw,33.5,num((c+1)*1000),{a:'middle',fs:cw<46?11.5:12.5,w:on?700:0})}
    for(let r=0;r<3;r++){b+=T(2,64+r*h+19,'row '+r,{fs:12.5,w:r===r0?700:0});for(let c=0;c<6;c++){const i=r*6+c,on=i===bi,col=c===c0;b+=rect(lw+c*cw+1,64+r*h,cw-2,h-4,on?mix(L,45):mix(A,col?26:9),on?L:A,{sw:on?2.6:col?1.4:.8})+T(lw+(c+.5)*cw,64+r*h+18.5,i,{a:'middle',fs:13,w:on?700:0})}}
    b+=CUW.arrow(lw+(c0+.5)*cw,43,lw+(c0+.5)*cw,62,{c:P,w:2.2});const [q,y2]=box(64+3*h+4,'index '+bi+': column '+bi+' % 6 = '+c0+'. It writes '+bi+' + '+num((c0+1)*1000)+' = '+num(bi+(c0+1)*1000),W,L);el.innerHTML=CUW.svg(W,y2,b+q,'Index '+bi+' is row '+r0+', column '+c0+' and reads bias '+(c0+1)*1000)};
  const bsel=v=>{bi=+v;btn($('wt-iseg'),[0,5,6,8,11,17].map(i=>[i,i]),bi,bsel);bias()};bsel(11);stat.push(bias);

  // ---- animation B: the stranger beside the table. 2 x 2 thread blocks of 2 rows x 4 columns over 3 x 6
  const BS=[{note:'32 threads, 18 cells, 14 threads without a cell'},{me:1,note:'column: 1 × 4 + 2 = 6, row: 0'},{me:1,at:1,note:'place 0 × 6 + 6 = 6: that is row 1, column 0'},{me:1,at:1,test:'i < rows * cols',ok:1,note:'6 < 18: passed'},{me:1,at:1,wr:1,test:'i < rows * cols',ok:1,note:'y[6] = 6 + bias[6], and there is no bias[6]'},{me:1,test:'row < rows && col < cols',ok:0,note:'0 < 3 yes, 6 < 6 no: it does nothing'}];
  function sceneB(W,s){const lw=44,g=9,cw=Math.min(48,(W-lw-g-4)/8),h=30,xc=c=>lw+c*cw+(c>3?g:0),yr=r=>38+r*h+(r>1?14:0);let b=T(lw,11,'thread blocks: 0 across',{fs:12,fill:M})+T(xc(4),11,'1 across',{fs:12,fill:M});
    for(let c=0;c<8;c++)b+=T(xc(c)+cw/2,30,c,{a:'middle',fs:12,fill:s.me&&c===6?I:M,w:s.me&&c===6?700:0});
    for(let r=0;r<4;r++){b+=T(2,yr(r)+18.5,'row '+r,{fs:12.5,fill:r<3?I:M});for(let c=0;c<8;c++){const in_=r<3&&c<6,me=s.me&&r===0&&c===6,tg=s.at&&r===1&&c===0;b+=rect(xc(c)+1,yr(r),cw-2,h-3,me?mix(L,45):tg?mix(P,s.wr?50:16):in_?mix(A,(Math.floor(r/2)+Math.floor(c/4))%2?26:12):'none',me?L:tg?P:in_?A:M,{sw:me||tg?2.6:1,d:!in_&&!me})+(in_?T(xc(c)+cw/2,yr(r)+18.5,r*6+c,{a:'middle',fs:13,w:tg?700:0}):me?T(xc(c)+cw/2,yr(r)+18.5,'?',{a:'middle',fs:14,w:700}):'')}}
    b+='<rect x="'+r1(lw-1.5)+'" y="'+(yr(0)-2.5)+'" width="'+r1(xc(5)+cw-lw+3)+'" height="'+r1(yr(2)+h-yr(0)+2)+'" rx="5" fill="none" stroke="'+I+'" stroke-width="1.8"/>';
    if(s.at){const xa=xc(6)+cw/2,xb=xc(0)+cw/2,yg=yr(1)+h+5;b+='<path d="M'+r1(xa)+' '+(yr(0)+h-2)+'V'+yg+'H'+r1(xb)+'" fill="none" stroke="'+L+'" stroke-width="2.4"'+(s.wr?'':' stroke-dasharray="5 4"')+'/>'+CUW.arrow(xb,yg+1,xb,yr(1)+h-4,{c:L,w:2.2})}
    let y=yr(3)+h+4;const t='if ('+(s.test||'...')+')';b+=rect(1,y,W-2,26,s.test?mix(s.ok?B:G,14):mix(M,6),s.test?(s.ok?B:G):LN,{rx:5,sw:s.test?1.6:1})+T(10,y+17.5,t,{fs:W<380?11.5:12.5,mono:1,w:s.test?700:0,fill:s.test?I:M});y+=32;
    const [q,y2]=box(y,s.note,W,s.me?L:null);return CUW.svg(W,y2,b+q,s.note)}
  const play=(k,S,f,label)=>{const el=$('wt-dr-'+k),a=RD.anim({card:'wt-fig-'+k,ctl:'wt-ctl-'+k,n:S.length,draw:i=>{el.innerHTML=f(RD.width(el),S[i])},ms:5200,label:label,list:'wt-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',AS,sceneA,'Step of the rows');play('b',BS,sceneB,'Step of the stranger');

  // ---- the live box: the rule of lesson2/grid.cu
  window.WTR=(R,C,br,bc,r,c)=>{const gr=Math.floor((R+br-1)/br),gc=Math.floor((C+bc-1)/bc),threads=gr*gc*br*bc;let bad=0;for(let i=0;i<R;i++)for(let j=C;j<gc*bc;j++)if(i*C+j<R*C)bad++;const who=[];for(let i=r-1;i>=0;i--){const j=c+(r-i)*C;if(j<gc*bc)who.push([i,j])}
    return {gr,gc,threads,idle:threads-R*C,bad,by:Math.floor(r/br),bx:Math.floor(c/bc),ty:r%br,tx:c%bc,place:r*C+c,who}};
  const SZ=[[1,4],[2,4],[4,4],[1,32],[8,8],[1,256],[16,16],[8,32]],PRE=[[1,10,1,4,0,6],[3,6,2,4,1,5],[1,1000,1,256,0,999],[64,43,16,16,1,0],[64,64,16,16,1,0]],s={R:64,C:43,br:16,bc:16,r:1,c:0};
  function live(){const v=WTR(s.R,s.C,s.br,s.bc,s.r,s.c),pl=(n,w)=>num(n)+' '+w+(n===1?'':'s');
    btn($('wt-pre'),PRE.map((p,i)=>[i,p[0]+' × '+num(p[1])+', thread blocks '+p[3]+' across, '+p[2]+' down']),PRE.findIndex(p=>p[0]===s.R&&p[1]===s.C&&p[2]===s.br&&p[3]===s.bc),i=>{[s.R,s.C,s.br,s.bc,s.r,s.c]=PRE[i];set();live()});
    btn($('wt-S'),SZ.map(q=>[q.join(),q[1]+' across, '+q[0]+' down']),s.br+','+s.bc,q=>{[s.br,s.bc]=q.split(',').map(Number);live()});
    const w=v.who.slice(0,3).map(([i,j])=>'row '+i+', column '+num(j)).join('; ');
    $('wt-res').innerHTML='<div class="fk-big"><div><div class="k">thread block</div><div class="v">'+v.bx+' across, '+v.by+' down</div></div><div><div class="k">thread in it</div><div class="v">'+v.tx+' across, '+v.ty+' down</div></div><div><div class="k">place: '+s.r+' × '+num(s.C)+' + '+num(s.c)+'</div><div class="v">'+num(v.place)+'</div></div></div>'+
      '<p class="say">Row '+v.by+' × '+s.br+' + '+v.ty+' = '+s.r+'. Column '+v.bx+' × '+s.bc+' + '+v.tx+' = '+num(s.c)+'. The launch: <code>dim3('+v.gc+', '+v.gr+')</code>, <code>dim3('+s.bc+', '+s.br+')</code>: '+pl(v.threads,'thread')+', '+num(v.idle)+' without work.</p>'+
      '<p class="say'+(v.bad?' bad':'')+'">With the wrong test, <code>i &lt; rows * cols</code>: '+(v.bad?pl(v.bad,'stranger')+(v.bad===1?' passes':' pass')+' it. '+(v.who.length?'Into this cell also writes: '+w+(v.who.length>3?' and '+(v.who.length-3)+' more':'')+'.':'None of them hits this cell.'):'no harm here. No thread that passes stands beside the table.')+'</p>';
    map(v)}
  function map(v){const el=$('wt-map'),W=RD.width(el),nC=v.gc*s.bc,nR=v.gr*s.br;
    // a piece of the launch around the cell: whole thread blocks, at most what fits
    const near=(v,n,all,k)=>{let a=Math.floor((v-n/2)/k)*k;if(v>=a+n)a=v-Math.floor(n/2);return Math.max(0,Math.min(all-n,a))},cw=Math.max(4,Math.min(30,(W-4)/Math.min(nC,64))),vC=Math.min(nC,Math.floor((W-4)/cw)),ch=Math.min(cw,16),vR=Math.min(nR,Math.max(4,Math.floor(230/ch))),c0=near(s.c,vC,nC,s.bc),q0=near(s.r,vR,nR,s.br),hit=(r,c)=>v.who.some(q=>q[0]===r&&q[1]===c);let b='';
    for(let r=q0;r<q0+vR;r++)for(let c=c0;c<c0+vC;c++){const in_=r<s.R&&c<s.C,me=r===s.r&&c===s.c,h=hit(r,c),x=2+(c-c0)*cw,y=2+(r-q0)*ch,odd=(Math.floor(r/s.br)+Math.floor(c/s.bc))%2;b+=rect(x+.4,y+.4,cw-.8,ch-.8,me?L:h?P:in_?mix(A,odd?44:18):'none',me?L:h?P:in_?'none':M,{rx:1,sw:me||h?1.4:.5})}
    const y=6+vR*ch;let yy=y;[[mix(A,30),'none','cell of the table (the two shades: thread blocks)'],[L,L,'the cell you chose'],['none',M,'thread without a cell']].concat(v.who.length?[[P,P,'stranger that writes here with the wrong test']]:[]).forEach(([f,st,t])=>{const L2=CUW.wrap(t,W-22,12.5);b+=rect(2,yy+3,12,12,f,st,{rx:2})+L2.map((q,i)=>T(20,yy+13.5+i*16,q,{fs:12.5})).join('');yy+=L2.length*16+3});
    $('wt-mapcap').textContent='Shown: '+(vR===1?'row 0':'rows '+q0+' to '+(q0+vR-1))+' and columns '+c0+' to '+(c0+vC-1)+' of the threads'+(vR<nR||vC<nC?', out of '+nR+(nR===1?' row':' rows')+' and '+num(nC)+' columns':'')+'.';el.innerHTML=CUW.svg(W,yy+3,b,'The threads around row '+s.r+', column '+s.c)}
  const IN={R:512,C:1024,r:0,c:0},lim=k=>k==='r'?s.R-1:k==='c'?s.C-1:IN[k],lo=k=>k==='R'||k==='C'?1:0;
  function set(){for(const k in IN){const e=$('wt-'+k);if(document.activeElement!==e||+e.value!==s[k])e.value=s[k];e.max=lim(k)}}
  for(const k in IN)$('wt-'+k).addEventListener('input',e=>{const v=Math.round(+e.target.value);if(e.target.value===''||!(v>=lo(k)&&v<=lim(k)))return;s[k]=v;s.r=Math.min(s.r,s.R-1);s.c=Math.min(s.c,s.C-1);set();live()});
  set();stat.push(live);

  // ---- three dimensions, three zooms
  fig('wt-dimfig',W=>{const w=W-4;let b='',y=2;const line=(title,n,on,lab,col,sub)=>{const cw=w/n;b+=T(2,y+13,title,{fs:12.5,w:700});y+=20;for(let i=0;i<n;i++){const o=i===on;b+=rect(2+i*cw+.5,y,cw-1,26,mix(o?L:col,o?55:18),o?L:col,{rx:cw<9?1:3,sw:o?2:.8})}const cx=2+(on+.5)*cw,tw=CUW.textWidth(lab,12.5)*1.08/2;const x=Math.max(2+tw,Math.min(W-2-tw,cx));b+=T(x,y+42,lab,{a:'middle',fs:12.5,w:700});y+=48;const [q,yy]=say(2,y,sub,W-6,{fill:M});b+=q;y=yy;return [2+on*cw,2+(on+1)*cw]};
    const zoom=p=>{b+='<path d="M'+r1(p[0])+' '+y+'L2 '+(y+16)+'M'+r1(p[1])+' '+y+'L'+(W-2)+' '+(y+16)+'" stroke="'+L+'" stroke-width="1.4" stroke-dasharray="4 3" fill="none"/>';y+=20};
    let p=line('8 windows',8,2,'window 2',A,'2 × 64 = 128 rows stand before it');zoom(p);p=line('window 2: 64 characters, one row each',64,10,'character 10',K,'row 128 + 10 = 138; 138 × 43 = 5,934 numbers stand before it');zoom(p);line('character 10: 43 scores',43,5,'column 5',P,'5,934 + 5 = place 5,939');
    return CUW.svg(W,y+2,b,'Window 2 of 8, character 10 of 64, column 5 of 43 is place 5,939')});

  // ---- an int turns over
  fig('wt-wrap',W=>{const x0=W<420?74:92,top=22,H=230,MX=2147483647,X1=v=>x0+v/3e9*(W-x0-14),Y=v=>top+(MX-v)/(2*MX)*H;let b='';const hl=(v,t)=>{b+='<line x1="'+x0+'" x2="'+(W-8)+'" y1="'+r1(Y(v))+'" y2="'+r1(Y(v))+'" stroke="'+(v===0?M:LN)+'"/>'+T(x0-6,Y(v)+4,t,{a:'end',fs:11.5,fill:M})};
    b+=T(2,12,'what the int holds',{fs:12.5,w:600});hl(MX,W<420?'+2.1 billion':'2,147,483,647');hl(0,'0');hl(-MX,W<420?'−2.1 billion':'−2,147,483,648');
    b+='<line x1="'+r1(X1(0))+'" y1="'+r1(Y(0))+'" x2="'+r1(X1(MX))+'" y2="'+r1(Y(MX))+'" stroke="'+K+'" stroke-width="3.4"/><line x1="'+r1(X1(MX))+'" y1="'+r1(Y(MX))+'" x2="'+r1(X1(MX))+'" y2="'+r1(Y(-MX))+'" stroke="'+B+'" stroke-width="2" stroke-dasharray="5 4"/><line x1="'+r1(X1(MX))+'" y1="'+r1(Y(-MX))+'" x2="'+r1(X1(3e9))+'" y2="'+r1(Y(3e9-4294967296))+'" stroke="'+B+'" stroke-width="3.4"/>';
    [0,1,2,3].forEach(k=>{b+='<line x1="'+r1(X1(k*1e9))+'" x2="'+r1(X1(k*1e9))+'" y1="'+(top+H)+'" y2="'+(top+H+5)+'" stroke="'+M+'"/>'+T(X1(k*1e9),top+H+18,k===0?'0':k+' billion',{a:k===3?'end':k===0?'':'middle',fs:11.5,fill:M})});b+=T((x0+W)/2,top+H+36,'the number the thread should have',{a:'middle',fs:12.5,w:600});
    b+=T(X1(1.02e9),Y(1.5e9),'right',{a:'end',fs:13,w:700,fill:K})+T(X1(MX)-8,Y(-1.25e9),'negative, and',{a:'end',fs:13,w:700,fill:B})+T(X1(MX)-8,Y(-1.25e9)+16,'below n',{a:'end',fs:13,w:700,fill:B});
    return CUW.svg(W,top+H+42,b,'The int rises to 2,147,483,647, falls to minus 2,147,483,648 and rises again; at 3 billion it holds minus 1,294,967,296')});

  // ---- three splits
  fig('wt-bars',W=>CUW.bars({width:W,bars:[{name:'32 in a row',us:D.t['32'],limit:1263,kind:'wrong'},{name:'256 in a row',us:D.t['256'],limit:1263},{name:'16 rows × 16 columns',us:D.t['16'],limit:1263},{name:'256 rows × 1 column',us:D.t['col'],limit:1263,kind:'wrong'}]}));

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
