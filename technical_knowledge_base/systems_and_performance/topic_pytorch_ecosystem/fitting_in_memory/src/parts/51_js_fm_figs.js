// The figures of lesson 13, 2D. Memory by kind keeps the course's colours (PTW.MEM). Data: window.FM (50_js_fm_data.js, from lesson13/traces.json) and the hand-worked sizes; checked by lesson13/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD||!window.FM)return;const $=id=>document.getElementById(id),T=PTW.text,L='var(--line)',M='var(--mute)',r1=x=>Math.round(x*10)/10,f1=v=>v.toFixed(1);
  $('fm-strip').innerHTML=PTW.strip({lesson:13});$('fm-place').textContent=PTW.place(13);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',COL={parameters:'var(--c1)','AdamW':'var(--c3)',slopes:'var(--c2)',kept:'var(--c4)','made again':'var(--c6)',other:'var(--c5)','place to work':'var(--mute)'};
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?3:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.1)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const box=(x,y,w,h,k,o)=>rect(x,y,w,h,mix(COL[k],36),COL[k],o);
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(660,RD.width(el)))})};

  // start: the model and the peak, to size
  fig('fm-f-open',W=>{const X=v=>v/109.2*(W-6);return PTW.svg(W,122,T(2,15,'the model: 12.7 MB',{fs:14,w:700})+box(3,22,X(12.7),30,'parameters')+T(2,77,'one step, at its highest moment: 109.2 MB',{fs:14,w:700})+box(3,84,X(12.7),30,'parameters')+rect(3+X(12.7),84,X(96.5),30,'var(--card)','var(--ink)',{d:true})+T(3+X(12.7+48),104,'?',{fs:18,a:'middle',w:700}),'The model takes 12.7 MB, one step 109.2 MB at its highest moment')});

  // rows of labelled bars
  const bars=(W,rows,max)=>{let y=2,b='';rows.forEach(([n,parts])=>{const LH=PTW.wrap(n,W-6,13.5);LH.forEach((l,i)=>{b+=T(2,y+14+i*17,l,{fs:13.5,w:700})});y+=LH.length*17+5;let x=3;parts.forEach(([k,v])=>{const w=v/max*(W-6);b+=box(x,y,w,26,k,{rx:0});x+=w});y+=32;let lx=2;parts.forEach(([k,v,lab])=>{const s=(lab||k)+' '+(v<10?v.toFixed(2):f1(v)),w=PTW.textWidth(s,12.5)*1.06+30;if(lx>2&&lx+w>W){lx=2;y+=19}b+=rect(lx+.5,y+1,12,12,mix(COL[k],36),COL[k],{rx:2})+T(lx+18,y+12,s,{fs:12.5});lx+=w});y+=30});return PTW.svg(W,y,b,rows.map(r=>r[0]+': '+r[1].map(p=>(p[2]||p[0])+' '+p[1]+' MB').join(', ')).join('; '))};
  fig('fm-f-layer',W=>bars(W,[['nn.Linear(256, 1024)',[['parameters',1.05],['slopes',1.05],['AdamW',2.11],['kept',.52,'kept for backward']]],['gelu, which has no parameters',[['kept',2.10,'kept for backward']]]],4.74));
  fig('fm-f-whole',W=>bars(W,[['the four kinds, added up: 85.7 MB',[['parameters',12.7],['slopes',12.7],['AdamW',25.5],['kept',34.8,'kept for backward']]]],85.8));

  // section 2: one step as a mountain, with a cursor
  const P=FM.plain8,N=P.rows.length,da=$('fm-dr-a'),base=P.base,par=P.params,ORDER=[['slopes',0],['kept',1],['other',4],['place to work',3]];
  const sum=q=>base+q[0]+q[1]+q[2]+q[3]+q[4],top=P.rows.reduce((b,q,i)=>sum(q)>sum(P.rows[b])?i:b,0);
  const hiU=(()=>{let b=P.ph[2];for(let i=P.ph[2];i<P.ph[3];i++)if(sum(P.rows[i])>sum(P.rows[b]))b=i;return b})();
  const AT=[0,60,P.ph[1]-1,top,288,P.ph[2]-1,hiU,N-1],NAME=['before the step','forward, two blocks done','forward is over','the peak','backward, two blocks done','backward is over','the update','after zero_grad()'];
  const drawA=i=>{const W=Math.min(660,RD.width(da)),H=W<460?190:230,x0=34,y0=14,X=k=>x0+k/(N-1)*(W-x0-4),Y=v=>y0+H-v/112*H;let b='';
    [0,25,50,75,100].forEach(v=>{b+='<line x1="'+x0+'" x2="'+(W-4)+'" y1="'+r1(Y(v))+'" y2="'+r1(Y(v))+'" stroke="'+L+'"/>'+T(x0-6,Y(v)+4,v,{fs:11.5,a:'end',fill:M})});b+=T(x0-28,11,'MB',{fs:11.5,fill:M});
    const area=(lo,hi,k)=>{let d='M';for(let j=0;j<N;j++)d+=r1(X(j))+' '+r1(Y(hi(j)))+(j<N-1?'L':'');for(let j=N-1;j>=0;j--)d+='L'+r1(X(j))+' '+r1(Y(lo(j)));return '<path d="'+d+'Z" fill="'+mix(COL[k],k==='place to work'?46:44)+'"/>'};
    b+=area(()=>0,()=>par,'parameters')+area(()=>par,()=>base,'AdamW');let acc=P.rows.map(()=>base);ORDER.forEach(([k,c])=>{const lo=acc,hi=acc.map((v,j)=>v+P.rows[j][c]);b+=area(j=>lo[j],j=>hi[j],k);acc=hi});
    const PH=['forward','backward','update','clear'];P.ph.forEach((s,j)=>{const e=j<3?P.ph[j+1]:N-1,mid=(X(s)+X(e))/2;if(j)b+='<line x1="'+r1(X(s))+'" x2="'+r1(X(s))+'" y1="'+y0+'" y2="'+(y0+H+6)+'" stroke="var(--dim)" stroke-dasharray="3 4"/>';b+=T(mid,y0+H+18,W<460&&j===3?'':PH[j],{fs:12,a:'middle',fill:M})});
    const k=AT[i],q=P.rows[k],cx=X(k);b+='<line x1="'+r1(cx)+'" x2="'+r1(cx)+'" y1="'+(y0-6)+'" y2="'+(y0+H)+'" stroke="var(--ink)" stroke-width="1.8"/><circle cx="'+r1(cx)+'" cy="'+r1(Y(sum(q)))+'" r="4.5" fill="var(--ink)"/>';
    let y=y0+H+48;b+=T(2,y,NAME[i]+': '+f1(i===3?P.peak:sum(q))+' MB',{fs:15,w:700});y+=12;const parts=[['parameters',par,'parameters'],['AdamW',base-par,'AdamW'],['slopes',q[0],'slopes'],['kept',q[1],'kept for backward'],['other',q[4],'on their way'],['place to work',q[3],'place to work']];
    let x=3;parts.forEach(([c,v])=>{const w=v/112*(W-6);if(v>.04)b+=box(x,y,w,24,c,{rx:0});x+=w});y+=32;const cols=W<460?2:3,cw=(W-4)/cols;parts.forEach(([c,v,n],j)=>{const px=2+(j%cols)*cw,py=y+Math.floor(j/cols)*20;b+=rect(px+.5,py+1,12,12,mix(COL[c],v>.04?40:0),COL[c],{rx:2})+T(px+18,py+12,n+' '+f1(v),{fs:12.5,fill:v>.04?'var(--ink)':M})});
    da.innerHTML=PTW.svg(W,y+Math.ceil(6/cols)*20+4,b,NAME[i]+': '+f1(sum(q))+' MB; '+parts.map(p=>p[2]+' '+f1(p[1])).join(', '))};
  const A=RD.anim({card:'fm-fig-a',ctl:'fm-ctl-a',n:8,ms:4800,list:'fm-sx-a',label:'Moment',draw:drawA});

  // section 3: batches of 1 to 64
  fig('fm-f-batch',W=>{const B=FM.batches,n=B.length,H=210,x0=40,Y=v=>14+H-v/380*H,g=8,bw=(W-x0-4)/n-g;let b='';[0,100,200,300].forEach(v=>{b+='<line x1="'+x0+'" x2="'+(W-4)+'" y1="'+r1(Y(v))+'" y2="'+r1(Y(v))+'" stroke="'+L+'"/>'+T(x0-6,Y(v)+4,v,{fs:11.5,a:'end',fill:M})});
    B.forEach(([w,s,k,p],i)=>{const x=x0+i*(bw+g)+g/2;b+=box(x,Y(s),bw,Y(0)-Y(s),'parameters',{rx:0})+box(x,Y(s+k),bw,Y(s)-Y(s+k),'kept',{rx:0})+box(x,Y(p),bw,Y(s+k)-Y(p),'place to work',{rx:0})+T(x+bw/2,Y(p)-5,Math.round(p),{fs:12,a:'middle',w:600})+T(x+bw/2,14+H+17,w,{fs:12.5,a:'middle'})});
    b+=T(x0+(W-x0)/2,14+H+36,'windows in the batch',{fs:12.5,a:'middle',fill:M});let lx=2,y=14+H+48;[['parameters','the floor'],['kept','kept for backward'],['place to work','the rest at the peak']].forEach(([c,s])=>{const w=PTW.textWidth(s,12.5)*1.06+30;if(lx+w>W){lx=2;y+=19}b+=rect(lx+.5,y+1,12,12,mix(COL[c],36),COL[c],{rx:2})+T(lx+18,y+12,s,{fs:12.5});lx+=w});
    return PTW.svg(W,y+20,b,B.map(q=>q[0]+' windows: '+q[3]+' MB').join(', '))});

  // section 5: four blocks by hand; 67.1 = 16 sixteenths, the input is 4.2, what is made again 62.9
  const db=$('fm-dr-b'),S5=[['without: the end of forward',[2,2,2,2]],['with: the end of forward',[1,1,1,1]],['back, block 4 runs forward again',[1,1,1,3]],['block 4 has its slopes',[1,1,1,0]],['block 3 runs forward again',[1,1,3,0]]],VAL=[268.4,16.8,79.7,12.6,75.5];
  const drawB=i=>{const W=Math.min(660,RD.width(db)),[n,st]=S5[i],g=10,bw=(W-4-3*g)/4,h=96,ih=16;let b=T(2,15,n,{fs:15,w:700});
    st.forEach((s,k)=>{const x=2+k*(bw+g),y=26,cur=(i===2&&k===3)||(i===4&&k===2);b+=rect(x,y,bw,h,'var(--card)','var(--dim)',{d:true});if(s===2)b+=box(x,y,bw,h,'kept');if(s===3)b+='<g class="rd-new">'+box(x,y,bw,h-ih,'made again')+'</g>';if(s===1||s===3)b+=box(x,y+h-ih,bw,ih,'kept');
      if(s===2)b+=T(x+bw/2,y+h/2+5,'67.1',{fs:14,a:'middle',w:600});if(s===3)b+=T(x+bw/2,y+(h-ih)/2+5,'62.9',{fs:14,a:'middle',w:600});if(s===1||s===3)b+=T(x+bw/2,y+h-3,'4.2',{fs:12,a:'middle',w:600});if(s===0)b+=T(x+bw/2,y+h/2+5,'done',{fs:13,a:'middle',fill:M});b+=T(x+bw/2,y+h+18,'block '+(k+1),{fs:13,a:'middle',w:cur?700:400})});
    const y=162;b+=T(2,y,'together: '+f1(VAL[i])+' MB',{fs:15,w:700});let x=3;st.forEach(s=>{[[s===2?67.1:s?4.2:0,'kept'],[s===3?62.9:0,'made again']].forEach(([v,c])=>{const w=v/268.4*(W-6);if(v)b+=box(x,y+9,w,20,c,{rx:0});x+=w})});b+=rect(3,y+9,W-6,20,'none','var(--dim)',{rx:0,d:true});db.innerHTML=PTW.svg(W,y+34,b,n+': '+f1(VAL[i])+' MB')};
  const Bn=RD.anim({card:'fm-fig-b',ctl:'fm-ctl-b',n:5,ms:5200,list:'fm-sx-b',label:'Step',draw:drawB});

  // curves of everything in use: [name, numbers, colour]
  const curves=(W,list,max,H)=>{let b='',y=0;list.forEach(([n,S,c])=>{const x0=34,Y=v=>y+24+H-v/max*H,X=j=>x0+j/(S.length-1)*(W-x0-4),step=Math.max(1,Math.floor(S.length/500));b+=T(2,y+14,n,{fs:13.5,w:700});[0,100,200,300].filter(v=>v<max).forEach(v=>{b+='<line x1="'+x0+'" x2="'+(W-4)+'" y1="'+r1(Y(v))+'" y2="'+r1(Y(v))+'" stroke="'+L+'"/>'+T(x0-6,Y(v)+4,v,{fs:11.5,a:'end',fill:M})});
      let d='M'+x0+' '+r1(Y(0));for(let j=0;j<S.length;j+=step){let hi=S[j],lo=S[j];for(let m=j;m<Math.min(S.length,j+step);m++){hi=Math.max(hi,S[m]);lo=Math.min(lo,S[m])}d+='L'+r1(X(j))+' '+r1(Y(lo))+'L'+r1(X(j))+' '+r1(Y(hi))+'L'+r1(X(j))+' '+r1(Y(lo))}d+='L'+r1(X(S.length-1))+' '+r1(Y(S[S.length-1]))+'L'+r1(X(S.length-1))+' '+r1(Y(0))+'Z';b+='<path d="'+d+'" fill="'+mix(c,40)+'" stroke="'+c+'" stroke-width="1" stroke-linejoin="round"/>';y+=H+40});return PTW.svg(W,y,b,list.map(q=>q[0]).join('; '))};
  const mx=S=>S.reduce((a,b)=>Math.max(a,b),0);
  fig('fm-f-two',W=>curves(W,[['as usual: peak '+f1(FM.plain64.peak)+' MB',FM.plain64.sum,COL.kept],['with checkpointing: peak '+f1(FM.again64.peak)+' MB',FM.again64.sum,COL['made again']]],370,120));
  fig('fm-f-pieces',W=>curves(W,[['64 windows at once: peak '+f1(FM.plain64.peak)+' MB',FM.plain64.sum,COL.kept],['8 pieces of 8: peak '+f1(mx(FM.pieces64.sum))+' MB',FM.pieces64.sum,COL.slopes]],370,120));

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bn.redraw()});
})();
