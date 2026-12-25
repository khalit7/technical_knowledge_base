// The figures of lesson 20, 2D, with the course's shared drawings (PTW). Every number stands in lesson20/l20.json or is worked out on the page (checked by lesson20/check_numbers.py).
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',I='var(--ink)',C=['var(--c1)','var(--c2)'],G='var(--good)',X='var(--bad)',r1=x=>Math.round(x*10)/10,neg=v=>String(v).replace('-','−');
  $('dt-strip').innerHTML=PTW.strip({lesson:20});$('dt-place').textContent=PTW.place(20);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const para=(s,x,y,W,o)=>PTW.wrap(s,W,13).map((t,k)=>T(x,y+k*17,t,Object.assign({fs:13},o))).join('');
  // stripes: the full size, but only parts of the sum
  const defs=id=>'<defs>'+C.map((c,r)=>'<pattern id="'+id+r+'" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="'+mix(c,8)+'"/><rect width="3" height="8" fill="'+mix(c,60)+'"/></pattern>').join('')+'</defs>';
  const cells=(v,x,y,cw,h,c,o)=>v.map((row,i)=>row.map((n,j)=>n===null?rect(x+j*cw,y+i*(h+3),cw-3,h,'none',L,{d:1}):rect(x+j*cw,y+i*(h+3),cw-3,h,mix(c,o&&o.p||26),c)+T(x+(j+.5)*cw-1.5,y+i*(h+3)+h/2+5,neg(n),{fs:13,a:'middle',w:600})).join('')).join('');
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})};

  // section 1: eight products
  const drA=$('dt-dr-a'),PR=[[2,2,-3,12],[6,1,-2,-9]],WE=[[1,2,3,4],[3,1,2,-3]],XI=[2,1,-1,3];
  const stepA=i=>{const W=Math.min(620,RD.width(drA)),x0=60,cw=(W-x0-2)/4,h=40;let b='';
    b+=T(2,34,'inputs',{fs:13,fill:M});XI.forEach((v,j)=>{const c=i<2?null:C[j<2?0:1];b+=rect(x0+j*cw,16,cw-4,26,c?mix(c,30):'var(--soft)',c||L)+T(x0+(j+.5)*cw-2,34,neg(v),{fs:14,a:'middle',w:700})});
    [0,1].forEach(r=>{const y=62+r*(h+8);b+=T(2,y+25,'result '+(r+1),{fs:13,fill:M});PR[r].forEach((v,j)=>{const c=i===0?null:i===1?C[r]:C[j<2?0:1],w=WE[r][j];b+=rect(x0+j*cw,y,cw-4,h,c?mix(c,30):'var(--soft)',c||L)+T(x0+(j+.5)*cw-2,y+17,(w<0?'('+neg(w)+')':w)+'·'+(XI[j]<0?'('+neg(XI[j])+')':XI[j]),{fs:12.5,a:'middle',fill:M})+T(x0+(j+.5)*cw-2,y+34,neg(v),{fs:14,a:'middle',w:700})})});
    const y=176,half=W/2;
    if(i<2)[13,-4].forEach((v,r)=>{const c=i?C[r]:G;b+='<g class="rd-new">'+rect(2+r*half,y,half-8,46,mix(c,14),c)+T(14+r*half,y+20,i?'rank '+r+' has, finished':'result '+(r+1),{fs:12.5,fill:M})+T(14+r*half,y+39,(i?'result '+(r+1)+' = ':'')+neg(v),{fs:15,w:700})+'</g>'});
    else [[4,7],[9,-11]].forEach((v,r)=>{b+='<g class="'+(i===2?'rd-new':'')+'">'+rect(2+r*half,y,half-8,46,mix(C[r],14),C[r],{d:1})+T(14+r*half,y+20,'rank '+r+' has, unfinished',{fs:12.5,fill:M})+T(14+r*half,y+39,neg(v[0])+' and '+neg(v[1]),{fs:15,w:700})+'</g>'});
    if(i===3)b+='<g class="rd-new">'+rect(2,234,W-10,46,mix(G,14),G)+T(14,254,'after the message, on both ranks',{fs:12.5,fill:M})+T(14,273,'4 + 9 = 13 and 7 − 11 = −4',{fs:15,w:700})+'</g>';
    drA.innerHTML=PTW.svg(W,284,b,['The whole layer: 13 and −4','Each rank calculates one row and has one finished result','Each rank calculates two columns and has a part of both results','The parts are added: 13 and −4'][i])};
  const A=RD.anim({card:'dt-fig-a',ctl:'dt-ctl-a',n:4,ms:4800,label:'Step of the two cuts',list:'dt-sx-a',draw:stepA});

  // section 2: three placements
  fig('dt-f-words',W=>{const g=W/3,h=24;let b='';['rank 0','rank 1','the whole'].forEach((n,k)=>b+=T(k*g+2,13,n,{fs:13,w:700,fill:k<2?C[k]:I}));
    const put=(k,v,y,c)=>{const n=v[0].length,cw=Math.min(34,(g-14)/n);return cells(v,k*g+2,y,cw,h,c)};
    b+=T(2,40,'Shard(0): join',{fs:13.5,w:700})+put(0,[[1,2,3,4]],48,C[0])+put(1,[[3,1,2,-3]],48,C[1])+put(2,WE,48,G);
    b+=T(2,136,'Replicate(): take any',{fs:13.5,w:700})+put(0,[XI],144,C[0])+put(1,[XI],144,C[1])+put(2,[XI],144,G);
    b+=T(2,206,'Partial(): add',{fs:13.5,w:700})+put(0,[[4],[7]],214,C[0])+put(1,[[9],[-11]],214,C[1])+put(2,[[13],[-4]],214,G);
    [[9,-11],[13,-4]].forEach((v,k)=>[0,1].forEach(i=>b+=T((k+1)*g-14,214+i*27+17,k?'=':'+',{fs:16,a:'middle',w:700,fill:M})));
    return PTW.svg(W,274,b,'Shard: the slices are joined. Replicate: both ranks have all. Partial: 4 and 9 make 13, 7 and −11 make −4')});

  // section 3: the note and the numbers
  fig('dt-f-note',W=>{const g=W/2;let b='';[[[1,2],[3,1]],[[3,4],[2,-3]]].forEach((v,r)=>{const x=r*g+2,w=g-10;b+=T(x,14,'on rank '+r,{fs:13.5,w:700,fill:C[r]})+rect(x,22,w,92,'var(--soft)',L);['the whole: (2, 4)','placement: Shard(1)','mesh: ranks 0 and 1,','on the processor'].forEach((t,k)=>b+=T(x+8,42+k*20,t,{fs:12.5}));b+=T(x,136,'to_local():',{fs:12.5,fill:M})+cells(v,x,144,Math.min(54,w/2),28,C[r])});
    return PTW.svg(W,208,b,'Both ranks know the whole size, the placement and the mesh. Rank 0 has the columns 1, 3 and 2, 1; rank 1 has 3, 2 and 4, −3')});

  // section 4: relu on parts of a sum
  const drB=$('dt-dr-b'),stepB=i=>{const W=Math.min(620,RD.width(drB)),bw=(W-60)/3,y=[30,98],x=[2,30+bw,58+2*bw];let b='';
    const box=(k,yy,t,v,c,n)=>'<g class="'+(n?'rd-new':'')+'">'+rect(x[k],yy,bw,50,mix(c,16),c)+T(x[k]+8,yy+18,t,{fs:12.5,fill:M})+T(x[k]+8,yy+39,v,{fs:16,w:700})+'</g>',ar=(k,y1,y2)=>PTW.arrow(x[k]+bw+3,y1+25,x[k+1]-4,y2+25,{c:M,w:1.6});
    b+=T(2,16,['Two parts of result 2','Right: add, then relu','Wrong: relu, then add'][i],{fs:14,w:700,fill:[I,G,X][i]})+box(0,y[0],'rank 0','7',C[0])+box(0,y[1],'rank 1','−11',C[1]);
    if(i===1)b+=ar(0,y[0],64)+ar(0,y[1],64)+box(1,64,'the sum','−4',G,1)+ar(1,64,64)+box(2,64,'relu','0',G,1);
    if(i===2)b+=ar(0,y[0],y[0])+ar(0,y[1],y[1])+box(1,y[0],'relu','7',C[0],1)+box(1,y[1],'relu','0',C[1],1)+ar(1,y[0],64)+ar(1,y[1],64)+box(2,64,'the sum','7',X,1);
    drB.innerHTML=PTW.svg(W,196,b+para(['Together 7 − 11 = −4.','This needs a message first. The answer is right.','No message before relu, but the answer should be 0.'][i],2,172,W-8,{fill:M}),['Rank 0 has 7, rank 1 has −11','The sum −4, then relu gives 0','relu gives 7 and 0, the sum is 7: wrong'][i])};
  const B=RD.anim({card:'dt-fig-b',ctl:'dt-ctl-b',n:3,ms:4600,label:'Step of relu on two parts',list:'dt-sx-b',draw:stepB});

  // section 5: four changes. s0, s1 slices (left or upper half), w whole, p parts of a sum
  fig('dt-f-moves',W=>{const bw=Math.min(74,(W-60)/4.4),h=40,x2=W-2*bw-10;let b=defs('dt-pm');
    const one=(k,r,x,y)=>{const c=C[r];let s=rect(x,y,bw,h,k==='p'?'url(#dt-pm'+r+')':'none',k==='w'||k==='p'?c:L,{rx:2,d:k==='s1'||k==='s0'});if(k==='w')s+=rect(x,y,bw,h,mix(c,45),c,{rx:2});if(k==='s1')s+=rect(x+r*bw/2,y,bw/2,h,mix(c,45),c,{rx:2});return s};
    [['s1','w','Shard(1) to Replicate()','all-gather'],['p','w','Partial() to Replicate()','all-reduce'],['p','s1','Partial() to Shard(1)','reduce-scatter'],['w','s1','Replicate() to Shard(1)','no message']].forEach((q,k)=>{const y=k*88;b+=T(2,y+14,q[2]+': '+q[3],{fs:13,w:700,fill:k===3?G:I});[0,1].forEach(r=>{b+=one(q[0],r,2+r*(bw+6),y+22)+one(q[1],r,x2+r*(bw+6),y+22)});b+=PTW.arrow(2*bw+16,y+42,x2-8,y+42,{c:M,w:1.8})});
    return PTW.svg(W,336,b,'Slices to whole: all-gather. Parts of a sum to whole: all-reduce. Parts of a sum to slices: reduce-scatter. Whole to slices: no message')});

  // section 6: the slopes of the inputs, by each cut
  const drD=$('dt-dr-d'),stepD=i=>{const W=Math.min(620,RD.width(drD)),x0=94,cw=(W-x0-2)/4,h=40,own=(r,j)=>i===0?null:i===3?C[j<2?0:1]:C[r];let b='';
    b+=T(2,14,i===3?'both ranks know both slopes':i?'rank 0 knows slope 1, rank 1 slope 2':'the slopes of the results: 1 and 2',{fs:13,fill:M});
    [0,1,2,3].forEach(j=>b+=T(x0+(j+.5)*cw-2,34,'input '+(j+1),{fs:12.5,a:'middle',fill:M}));
    [0,1].forEach(r=>{const y=42+r*(h+8),g=r+1;b+=T(2,y+17,'result '+g,{fs:13,fill:M})+T(2,y+34,'slope '+g,{fs:13,w:700});WE[r].forEach((v,j)=>{const c=own(r,j);b+=rect(x0+j*cw,y,cw-4,h,c?mix(c,30):'var(--soft)',c||L)+T(x0+(j+.5)*cw-2,y+17,(v<0?'('+neg(v)+')':v)+'·'+g,{fs:12.5,a:'middle',fill:M})+T(x0+(j+.5)*cw-2,y+34,neg(v*g),{fs:14,a:'middle',w:700})})});
    const line=(y,t,v,c,n,d)=>'<g class="'+(n?'rd-new':'')+'">'+T(2,y+21,t,{fs:13,w:600})+v.map((q,j)=>q===null?rect(x0+j*cw,y,cw-4,32,'none',L,{d:1}):rect(x0+j*cw,y,cw-4,32,mix(c,14),c,{d})+T(x0+(j+.5)*cw-2,y+21,neg(q),{fs:14.5,a:'middle',w:700})).join('')+'</g>',all=[7,4,7,-2];
    if(i===0)b+=line(148,'slopes',all,G,0);if(i===1||i===2)b+=line(148,'rank 0 finds',WE[0],C[0],i===1,1)+line(186,'rank 1 finds',WE[1].map(v=>2*v),C[1],i===1,1);
    if(i===2)b+=line(224,'added',all,G,1);if(i===3)b+=line(148,'rank 0 finds',[7,4,null,null],C[0],1)+line(186,'rank 1 finds',[null,null,7,-2],C[1],1);
    b+=T(2,278,['One process: each column is added up.','Dashed: parts of a sum, on both ranks for all inputs.','One all-reduce: both ranks have all four.','Finished slices. No message.'][i],{fs:13,w:700,fill:i===3?G:I});
    drD.innerHTML=PTW.svg(W,286,b,['The slopes of the four inputs are 7, 4, 7 and −2','Rank 0 finds 1, 2, 3, 4; rank 1 finds 6, 2, 4, −6','Added up: 7, 4, 7, −2','Rank 0 finds 7 and 4, rank 1 finds 7 and −2, finished'][i])};
  const Dm=RD.anim({card:'dt-fig-d',ctl:'dt-ctl-d',n:4,ms:5200,label:'Step of the way back',list:'dt-sx-d',draw:stepD});

  // section 7: the MLP on two ranks
  const drC=$('dt-dr-c'),stepC=i=>{const W=Math.min(620,RD.width(drC)),full=W-6,q=full/4;let b=defs('dt-pc');
    [0,1].forEach(r=>{const y=r*150,c=C[r],x0=2;b+=T(2,y+14,'rank '+r,{fs:13.5,w:700,fill:c});
      const lab=(yy,t)=>T(x0+q+10,yy+15,t,{fs:12.5,fill:M});
      b+=rect(x0,y+22,q,22,mix(c,45),c,{rx:2})+lab(y+22,'in: all 256');
      b+=rect(x0,y+62,full,22,'none',L,{rx:2,d:1});if(i>0)b+='<g class="'+(i===1?'rd-new':'')+'">'+rect(x0+r*full/2,y+62,full/2,22,mix(c,45),c,{rx:2})+T(x0+(r+.5)*full/2,y+77,(i>1?'gelu of ':'')+(r?'513 to 1,024':'1 to 512'),{fs:12.5,a:'middle',w:600})+'</g>';
      b+=rect(x0,y+102,q,22,'none',L,{rx:2,d:1});if(i>2)b+='<g class="rd-new">'+rect(x0,y+102,q,22,i===3?'url(#dt-pc'+r+')':mix(G,45),i===3?c:G,{rx:2})+'</g>';b+=lab(y+102,'out: '+(i<3?'256':i===3?'parts of 256 sums':'all 256'));
      if(i===1)b+=T(x0+q/2,y+57,'fc',{fs:12.5,a:'middle',w:700});if(i===3)b+=T(x0+q/2,y+97,'proj',{fs:12.5,a:'middle',w:700})});
    const m=i===4;drC.innerHTML=PTW.svg(W,300,b+T(2,292,'messages so far: '+(m?'1, an all-reduce of 524,288 bytes':'0'),{fs:13,w:700,fill:m?G:I}),['Both ranks have the input','Each rank calculates 512 of the 1,024 numbers','gelu, no message','Each rank has parts of the sum of all 256 results','One all-reduce: both ranks have the output'][i])};
  const Cm=RD.anim({card:'dt-fig-c',ctl:'dt-ctl-c',n:5,ms:4600,label:'Step through the MLP on two ranks',list:'dt-sx-c',draw:stepC});

  // section 8: four ranks in a square, and one weight on it
  const drE=$('dt-dr-e'),stepE=i=>{const W=Math.min(620,RD.width(drE)),x=86,w=W-x-4,h=84,y=62,K=['var(--c1)','var(--c2)','var(--c3)','var(--c4)'],side=i===1||i===3,down=i>1;let b='';
    if(i)b+=T(x,14,'"layer", sideways'+(side?': share the MLPs':''),{fs:13,w:side?700:500,fill:side?I:M})+PTW.arrow(x,26,x+w,26,{c:side?I:M,w:side?2.2:1.2});
    if(side)b+=T(x+w/4,48,'columns 1 to 512',{fs:12,a:'middle',fill:M})+T(x+3*w/4,48,'513 to 1,024',{fs:12,a:'middle',fill:M});
    if(down)b+=PTW.arrow(x-8,y,x-8,y+2*h-4,{c:I,w:2.2})+[['rows','1 to 128'],['rows','129 to 256']].map((t,d)=>T(2,y+(d+.5)*h-4,t[0],{fs:12,fill:M})+T(2,y+(d+.5)*h+12,t[1],{fs:12,fill:M})).join('');
    [0,1,2,3].forEach(r=>{const c=r%2,d=r>>1,text=i===0?'':i===1?'(256, 512)':i===2?'(128, 1,024)':'(128, 512)',reads=i===1?'same texts as '+(r^1):i===2?(d?'texts 5 to 8':'texts 1 to 4'):'',col=i===0?L:i===1?K[c]:i===2?K[d*2]:K[r];
      b+='<g class="rd-new">'+rect(x+c*w/2,y+d*h,w/2-(i===2&&!c?0:4),h-(i===1&&!d?0:4),i?mix(col,26):'var(--soft)',col)+'</g>'+T(x+(c+.5)*w/2,y+(d+.5)*h-(i?12:-4),'rank '+r,{fs:14,a:'middle',w:700})+(text?T(x+(c+.5)*w/2,y+(d+.5)*h+7,text,{fs:12.5,a:'middle'}):'')+(reads?T(x+(c+.5)*w/2,y+(d+.5)*h+25,reads,{fs:12,a:'middle',fill:M}):'')});
    b+=down?T(2,y+2*h+18,'"data", downwards: FSDP2, own texts',{fs:13,w:700}):T(2,y+2*h+18,i?'Two ranks in a row have the whole table between them.':'Four processes on one square.',{fs:13,fill:M});
    drE.innerHTML=PTW.svg(W,y+2*h+28,b,['Ranks 0 and 1 above, 2 and 3 below','Ranks 0 and 1 share the columns of the table, so do 2 and 3','Ranks 0 and 2 share the rows and read different texts, so do 1 and 3','Each rank has 128 rows and 512 columns'][i])};
  const Em=RD.anim({card:'dt-fig-e',ctl:'dt-ctl-e',n:4,ms:5200,label:'Step through the square of ranks',list:'dt-sx-e',draw:stepE});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();[A,B,Cm,Dm,Em].forEach(a=>a.redraw())});
})();
