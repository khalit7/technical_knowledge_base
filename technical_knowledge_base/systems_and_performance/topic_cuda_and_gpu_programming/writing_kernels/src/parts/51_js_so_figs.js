// The figures of lesson 12, 2D: the course's shared drawings (CUW) and 50_js_so_data.js (SOD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.SOD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=SOD,A='var(--c1)',B='var(--c2)',G='var(--c3)',P='var(--c4)',M='var(--mute)',LN='var(--line)',I='var(--ink)',BAD='var(--bad)',num=CUW.num,r1=x=>Math.round(x*10)/10;
  $('so-strip').innerHTML=CUW.strip({lesson:12});$('so-place').textContent=CUW.place(12);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,s,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" x2="'+r1(x2)+'" y1="'+r1(y1)+'" y2="'+r1(y2)+'" stroke="'+s+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const box=(x,y,w,h,v,c,on)=>rect(x,y,w,h,mix(c,on?55:18),c,{sw:on?2:1})+T(x+w/2,y+h/2+5,v,{a:'middle',fs:w<34?12.5:14.5,w:on?700:600});
  // bars, one under the other: [name, value, colour, bold]
  const bars=(rows,lim,most,say)=>W=>{let b='',y=0;rows.forEach(r=>{b+=T(0,y+13,r[0],{fs:13,w:r[3]?700:0});const w=(W-76)*r[1]/most;b+=rect(0,y+20,w,20,mix(r[2],45),r[2],{rx:3})+T(w+7,y+35,num(Math.round(r[1]))+' µs',{fs:13,w:700});const x=(W-76)*lim/most;if(lim)b+=line(x,y+17,x,y+43,I,{d:1,sw:1.6});y+=50});return CUW.svg(W,y,b,say+': '+rows.map(r=>r[0]+' '+num(Math.round(r[1]))+' µs').join('; '))};

  fig('so-hero',bars([['our first kernel',D.first,B],['torch.softmax',D.torch,G]],632,D.first,'Times'));

  // ---- halving on paper
  const V8=[2,5,11,4,1,9,8,17];
  fig('so-rounds',W=>{const c=W/8,bw=Math.min(c-6,48),h=32,gap=44,L=[V8];while(L[L.length-1].length>1){const p=L[L.length-1],k=p.length/2;L.push(p.slice(0,k).map((v,i)=>v+p[i+k]))}let b='';const X=i=>(i+.5)*c,Y=r=>18+r*(h+gap);
    L.forEach((row,r)=>{if(!r)b+=T(0,12,'at the start',{fs:12.5,fill:M});row.forEach((v,i)=>{if(r){const k=row.length;b+=line(X(i),Y(r-1)+h,X(i),Y(r)-(i<2?0:0),A,{sw:1.8})+line(X(i+k),Y(r-1)+h,X(i)+bw/2-2,Y(r)+3,A,{sw:1.2})}})});
    L.forEach((row,r)=>row.forEach((v,i)=>{b+=rect(X(i)-bw/2,Y(r),bw,h,'var(--card)','none')+box(X(i)-bw/2,Y(r),bw,h,String(v),r===3?G:A,r===3)}));
    b+='<g class="hl">'+[4,2,1].map((k,r)=>T(W,Y(r+1)+21,'round '+(r+1)+': '+k+(k>1?' additions':' addition'),{a:'end',fs:13})).join('')+'</g>';return CUW.svg(W,Y(3)+h+4,b,L.map(r=>r.join(', ')).join(' then '))});

  // ---- shuffles: 8 lanes, d = 4, 2, 1
  const ST=[V8];[4,2,1].forEach(d=>{const p=ST[ST.length-1];ST.push(p.map((v,i)=>v+p[i^d]))});const elx=$('so-dr-x');
  function sceneX(W,s){const c=W/8,bw=Math.min(c-6,46),h=30,gap=58,X=i=>(i+.5)*c,Y=r=>36+r*(h+gap);let b='';for(let i=0;i<8;i++)b+=T(X(i),13,(c>42?'lane ':'')+i,{a:'middle',fs:12.5,w:i===5?700:0,fill:i===5?I:M});
    for(let r=0;r<=3;r++){const vis=r<=s;if(r&&vis){const d=[4,2,1][r-1],y=Y(r-1)+h;for(let i=0;i<8;i++){const j=i^d;if(i<j){const me=i===5||j===5,dep=10+d*8;b+='<path d="M'+r1(X(i))+' '+y+' Q'+r1((X(i)+X(j))/2)+' '+(y+dep)+' '+r1(X(j))+' '+y+'" fill="none" stroke="'+(me?B:A)+'" stroke-width="'+(me?2.6:1.1)+'" class="'+(r===s?'rd-new':'')+'"/>'}}b+='<g class="hl">'+T(0,Y(r)-7,'d = '+d,{fs:13,w:700})+'</g>'}
      for(let i=0;i<8;i++)b+=vis?'<g class="'+(r===s&&r?'rd-new':'')+'">'+box(X(i)-bw/2,Y(r),bw,h,String(ST[r][i]),i===5?B:A,i===5)+'</g>':rect(X(i)-bw/2,Y(r),bw,h,'none',LN)}
    return CUW.svg(W,Y(3)+h+4,b,'The lanes hold '+ST[s].join(', '))}
  const ax=RD.anim({card:'so-fig-x',ctl:'so-ctl-x',n:4,draw:i=>{elx.innerHTML=sceneX(RD.width(elx),i)},ms:4600,label:'Round',list:'so-sx-x'});RD.onResize(()=>ax.redraw());

  // ---- three stages
  fig('so-stages',W=>{const h=34;let b='',y=0;const g=6,w=(W-7*g)/8,cx=W/2;const code=(yy,t)=>{b+=W>=310?T(W,yy,t,{a:'end',fs:12,fill:M,mono:1}):''};b+=T(0,13,'1. each thread adds its own losses',{fs:13,w:600});code(13,'v += loss[i]');y=22;for(let k=0;k<8;k++)for(let q=0;q<32;q++)b+=rect(k*(w+g)+(q%8)*w/8+.4,y+Math.floor(q/8)*7,w/8-.8,6,mix(A,k===1&&q===5?100:40),'none',{rx:1});
    b+=T(0,y+52,'2. warp: shuffles',{fs:13,w:600});code(y+52,'v = warp_sum(v)');for(let k=0;k<8;k++){const x=k*(w+g);b+=line(x+w/2,y+58,x+w/2,y+74,A,{sw:2})+box(x,y+74,w,h,W>400?'warp '+k:String(k),A,k===1)}
    y+=74+h;b+=T(0,y+20,'3. thread block: shared memory',{fs:13,w:600});code(y+20,'s[warp] = v');y+=26;for(let k=0;k<8;k++)b+=line(k*(w+g)+w/2,y,cx+(k-3.5)*14,y+46,P,{sw:1.4});b+=box(cx-95,y+46,190,h,'sum of thread block 0',P,1);
    y+=46+h;b+=T(0,y+20,'4. launch: one addition for each block',{fs:13,w:600});code(y+20,'atomicAdd');b+=line(cx,y+26,cx,y+70,G,{sw:2.4});y+=26;[-1,1].forEach(s=>[70,120].forEach(d=>b+=line(cx+s*Math.min(d,W/2-12),y+2,cx+s*24,y+44,G,{sw:1.2})));b+=box(cx-60,y+44,120,h,'the total',G,1);return CUW.svg(W,y+44+h+4,b,'Threads to warps by shuffles, warps to the thread block in shared memory, thread blocks to the total by atomic additions')});
  fig('so-blocks',bars(D.blocks.map((z,i)=>[num(z[0])+' thread blocks',z[1],i===0||i===5?B:G]),316,D.blocks[0][1],'Times'));

  // ---- which numbers does one warp read now
  fig('so-assign',W=>{const two=W>=430,gap=24,gw=two?(W-gap)/2:W,c=gw/8,ch=22;let b='',h=0;[['one thread for each row',0],['one warp for each row',1]].forEach(([t,k])=>{const x0=two?k*(gw+gap):0,y0=two||!k?0:8*ch+92;b+=T(x0,y0+14,t,{fs:13.5,w:700});
      for(let r=0;r<8;r++)for(let p=0;p<8;p++){const x=x0+p*c,y=y0+24+r*ch,on=k?r===0&&p<4:p===0,col=k?G:B;b+=rect(x+1.2,y+1.2,c-2.4,ch-2.4,on?mix(col,18):'none',on?col:LN,{rx:2,sw:on?1.5:1});if(on){const u=(c-4)/8;for(let q=0;q<8;q++)if(k||q===0)b+=rect(x+2+q*u+.3,y+3.4,u-.6,ch-6.8,col,'none',{rx:1})}}
      const y=y0+24+8*ch;b+=T(x0,y+19,k?'1 line, 4 pieces: all 32 numbers used':'32 lines, 32 pieces: 32 of 256 used',{fs:13,w:600})+T(x0,y+38,k?'lanes 0 to 31: one row':'8 of the 32 rows are drawn',{fs:12.5,fill:M});h=y+44});return CUW.svg(W,h,b,'One thread for each row: 32 pieces. One warp for each row: 4 pieces')});

  fig('so-split',bars(D.split.map((z,i)=>[z[0],z[1],i<3?B:G,i%3===2]),0,D.split[2][1],'Times'));

  // ---- the live box: exp in float32, both ways
  const f=Math.fround,PRE=[['by hand',[1.0986,2.0794,1.3863,1.6094]],['one of 100',[100,2,3,4]],['near −200',[-200,-201,-202,-203]],['−inf, a mask',[-Infinity,2,3,4]],['all −inf',[-Infinity,-Infinity,-Infinity,-Infinity]]];let xs=PRE[1][1].slice();
  const show=v=>Number.isNaN(v)?'nan':v===Infinity?'inf':v===-Infinity?'−inf':v===0?'0':Math.abs(v)>=1e5||Math.abs(v)<1e-3?v.toExponential(1).replace('e+','e').replace('-','−'):String(+v.toFixed(3)).replace('-','−'),read=s=>{s=s.trim().replace('−','-').toLowerCase();return s==='-inf'?-Infinity:s==='inf'||s==='+inf'?Infinity:s===''?NaN:f(Number(s))};
  const way=(x,m)=>{const e=x.map(v=>f(Math.exp(f(v-m)))),s=e.reduce((a,b)=>f(a+b),0);return {e,s,y:e.map(v=>f(v/s))}};window.SO_WAY=way;
  $('so-inp').innerHTML='<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px">'+[0,1,2,3].map(i=>'<label>score '+i+'<input type="text" inputmode="text" id="so-i'+i+'" style="width:100%;font-size:15px;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px 8px"></label>').join('')+'</div>';
  $('so-pre').innerHTML=PRE.map((p,i)=>'<button data-i="'+i+'">'+p[0]+'</button>').join('');$('so-pre').style.margin='10px 0';
  function live(){const el=$('so-both'),W=RD.width(el),m=xs.some(Number.isNaN)?NaN:Math.max(...xs),a=way(xs,0),z=way(xs,m),lw=Math.min(92,W*.22),c=(W-lw)/5;let b='';
    [['straight from the formula',a],['largest score subtracted: '+show(f(m)),z]].forEach(([t,w],k)=>{const y=k*122;b+=T(0,y+15,t,{fs:13.5,w:700});['exp','share'].forEach((n,r)=>{const yy=y+26+r*42;b+=T(0,yy+22,n,{fs:13,fill:M});w[r?'y':'e'].concat(r?[]:[w.s]).forEach((v,i)=>{const bad=Number.isNaN(v)||v===Infinity;b+=rect(lw+i*c+2,yy,c-4,34,mix(bad?BAD:r?G:A,i===4?6:bad?30:16),bad?BAD:i===4?LN:r?G:A)+T(lw+(i+.5)*c,yy+22,show(v),{a:'middle',fs:c<56?11:13,w:600})})});if(!k)b+=T(W-c/2,y+15,'sum',{a:'middle',fs:12.5,fill:M})});
    el.innerHTML=CUW.svg(W,232,b,'Shares from the formula: '+a.y.map(show).join(', ')+'. With the largest subtracted: '+z.y.map(show).join(', '));
    const A1=a.y.some(Number.isNaN),Z1=z.y.some(Number.isNaN),q=$('so-say');q.className='say'+(Z1?' bad':'');q.textContent=xs.some(Number.isNaN)?'One of the scores is not a number, so no share is.':Z1?(m===-Infinity?'Every score is −inf: there is nothing to share. PyTorch gives nan here too.':'A score of +inf: no share can be calculated.'):A1?(a.s===0?'Every exp is too small for float32, the sum is 0, and 0 / 0 is nan. Subtracting the largest repairs it.':'The sum is inf, and inf / inf is nan. Subtracting the largest repairs it.'):'Both ways agree. Now make one score larger than 88.7.';
    $('so-pre').querySelectorAll('button').forEach((e,i)=>e.classList.toggle('on',PRE[i][1].every((v,j)=>Object.is(f(v),f(xs[j])))))}
  const put=()=>xs.forEach((v,i)=>$('so-i'+i).value=v===-Infinity?'-inf':String(v));put();[0,1,2,3].forEach(i=>$('so-i'+i).addEventListener('input',e=>{xs[i]=read(e.target.value);live()}));$('so-pre').addEventListener('click',e=>{const k=e.target.dataset.i;if(k===undefined)return;xs=PRE[k][1].slice();put();live()});stat.push(live);

  // ---- LayerNorm on one row
  fig('so-lnrow',W=>{const R=[['as they are',[2,4,10,20],9,'mean 9'],['mean subtracted',[-7,-5,1,11],0,'mean 0, root of the mean square 7'],['divided by 7',[-1,-.714,.143,1.571],0,'mean 0, spread 1']],lo=-9,hi=21,X=v=>14+(W-28)*(v-lo)/(hi-lo);let b='';R.forEach(([t,v,m,s],k)=>{const y=k*96;b+=T(0,y+14,t,{fs:13.5,w:700})+T(W,y+14,s,{a:'end',fs:12.5,fill:M});const yy=y+58;b+=line(6,yy,W-6,yy,LN,{sw:1.5});if(k<2)b+=line(X(m),yy-22,X(m),yy+12,I,{d:1,sw:1.4});
      v.forEach((q,i)=>{b+='<circle cx="'+r1(X(q))+'" cy="'+yy+'" r="6" fill="'+[A,B,G,P][i]+'"/>'+(k<2?T(X(q),yy-12,String(q).replace('-','−'),{a:'middle',fs:13,w:600}):'')});if(k===2)b+=T(0,yy+22,v.map(q=>String(q).replace('-','−')).join(',  '),{fs:13,w:600})});return CUW.svg(W,276,b,'2, 4, 10, 20 becomes −7, −5, 1, 11 and then −1, −0.714, 0.143, 1.571')});
  fig('so-lnerr',W=>{const H=250,x0=66,y0=10,ph=H-y0-44,pw=W-x0-10,l=v=>Math.log10(v),lo=-8,hi=4,Y=v=>y0+ph*(1-(l(v)-lo)/(hi-lo)),X=i=>x0+pw*(i+.5)/4;let b='';[[1e-8,'0.00000001'],[1e-6,'0.000001'],[1e-4,'0.0001'],[1e-2,'0.01'],[1,'1'],[100,'100'],[1e4,'10,000']].forEach(([v,t])=>b+=line(x0,Y(v),W-4,Y(v),LN)+T(x0-5,Y(v)+4,t,{a:'end',fs:11,fill:M}));
    D.ln.forEach((z,i)=>b+=T(X(i),H-26,num(z[0]),{a:'middle',fs:12.5}));b+=T(x0+pw/2,H-6,'mean of the rows',{a:'middle',fs:12.5});[[1,G],[2,B]].forEach(([k,c])=>{b+='<polyline points="'+D.ln.map((z,i)=>r1(X(i))+','+r1(Y(z[k]))).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="2.4"/>';D.ln.forEach((z,i)=>b+='<circle cx="'+r1(X(i))+'" cy="'+r1(Y(z[k]))+'" r="4" fill="'+c+'"/>')});
    b+='<g class="hl">'+T(X(2)-8,Y(D.ln[2][2])-10,'shortcut',{a:'end',fs:13,w:700,fill:B})+T(X(3)+4,Y(D.ln[3][1])+20,'mean first',{a:'end',fs:13,w:700,fill:G})+'</g>';return CUW.svg(W,H,b,D.ln.map(z=>'mean '+z[0]+': mean first '+z[1]+', shortcut '+z[2]).join('; '))});

  fig('so-ladder',bars(D.ladder.map((z,i)=>[z[0],z[1],i===3?G:i<2?B:A,i===3]),632,Math.max(...D.ladder.map(z=>z[1])),'Times'));
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
