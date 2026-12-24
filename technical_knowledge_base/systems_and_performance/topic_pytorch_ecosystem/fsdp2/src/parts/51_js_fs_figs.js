// The figures of lesson 19, 2D, with the course's shared drawings (PTW). Every number stands in lesson19/l19.json (checked by lesson19/check_numbers.py).
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',I='var(--ink)',C=['var(--c1)','var(--c2)','var(--c3)','var(--c4)'],O='var(--c5)',G='var(--good)',X='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('fs-strip').innerHTML=PTW.strip({lesson:19});$('fs-place').textContent=PTW.place(19);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||L)+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="4 4"':'')+'/>';
  const para=(s,x,y,W,o)=>PTW.wrap(s,W,13).map((t,k)=>T(x,y+k*17,t,Object.assign({fs:13},o))).join('');
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})};

  // section 1: 4 cards, 4 copies, 4 quarters
  fig('fs-f-keep',W=>{const lab=W>430?112:72,c=(W-lab-4)/4,q=Math.min(20,(c-14)/4),K=W>430?['parameters','slopes',"AdamW's first","AdamW's second"]:['params','slopes','AdamW 1','AdamW 2'];let b='';
    ['DDP','FSDP2'].forEach((n,f)=>{const y0=f*148;b+=T(2,y0+14,n,{fs:14,w:700});for(let r=0;r<4;r++)b+=T(lab+r*c+2*q+3,y0+14,(W>430?'card ':'')+r,{fs:12.5,a:'middle',fill:M});
      K.forEach((k,i)=>{const y=y0+24+i*26;b+=T(2,y+q/2+5,k,{fs:12.5,fill:M});for(let r=0;r<4;r++)for(let p=0;p<4;p++){const on=!f||p===r;b+=rect(lab+r*c+p*(q+2),y,q,q,on?mix(C[p],55):'none',on?C[p]:L,{rx:2,d:!on})}});
      b+=T(lab,y0+138,f?'12.7 MB on each card':'51.0 MB on each card',{fs:13,w:700,fill:f?G:X})});
    return PTW.svg(W,290,b,'With DDP each of four cards keeps all 16 quarters, 51.0 MB. With FSDP2 each card keeps 4 of them, 12.7 MB')});

  // section 2: the table of lesson 18 on two ranks
  const drA=$('fs-dr-a'),RN=["'e'","'h'","'s'"],OWN=[0,0,1],TAB=[[1,6,3],[2,1,2],[3,4,1]],SL=[[[-.2,.05,.15],[-.15,.05,.1],[-.1562,.125,.0312]],[[-.175,.45,-.275],[0,0,0],[-.1562,.125,.0312]]],ME=[[-.1875,.25,-.0625],[-.075,.025,.05],[-.1562,.125,.0312]],neg=v=>String(v).replace('-','−');
  const stepA=i=>{const W=Math.min(620,RD.width(drA)),x0=34,c=(W-x0-4)/3,h=26;let b='';
    [0,1].forEach(r=>{const y=22+r*126;b+=T(2,y-7,'rank '+r+[' keeps',' calculates with the whole table',': slopes from its own characters',' keeps the mean slopes'][i],{fs:13,w:700});
      RN.forEach((n,k)=>{const own=OWN[k]===r,yy=y+k*(h+4),col=C[OWN[k]],show=own||i===1||i===2;b+=T(2,yy+18,n,{fs:13,fill:show?I:M});
        const v=i<2?TAB[k]:i===2?SL[r][k]:ME[k],cl=i===2?C[r]:col;
        b+='<g class="'+((i===1&&!own)||i>=2?'rd-new':'')+'">'+[0,1,2].map(j=>rect(x0+j*c,yy,c-3,h,show?mix(cl,own||i===2?30:10):'none',show?cl:L,{d:!show||(i===1&&!own)})+(show?T(x0+(j+.5)*c-1,yy+18,neg(v[j]),{fs:13,a:'middle',w:600}):'')).join('')+'</g>'})});
    const t=['Three rows on two ranks: two here, one there. An empty row is on the other rank.','The dashed rows are borrowed. They go after the calculation.',"Three rows of slopes on both ranks. The rows of 'e' and 'h' differ.","Row 'e' in full: (−0.2 − 0.175) / 2 = −0.1875."][i];
    drA.innerHTML=PTW.svg(W,292,b+para(t,2,266,W-8,{fill:M}),'step '+(i+1)+': '+t)};
  const A=RD.anim({card:'fs-fig-a',ctl:'fs-ctl-a',n:4,ms:4600,label:'Step of the table on two ranks',list:'fs-sx-a',draw:stepA});

  // section 3: one step on four ranks. seg: [name, bytes, colour]; the sums are the recording's (trace in l19.json)
  const B=3159040,Q=112640,ST=[
    {w:[],g:0,r:0,s:[],t:'Its own quarter, and nothing else.'},
    {w:[0],g:1,r:0,s:[['outer part',Q,4]],t:'The outer part is whole from now on.'},
    {w:[0,1],g:2,r:0,s:[['outer part',Q,4],['block 0',B,0],['the message it came in',B,3]],t:'Block 0 is whole and calculates.'},
    {w:[0,2],g:3,r:0,s:[['outer part',Q,4],['block 1',B,0],['the message it came in',B,3]],t:'Block 0 went, block 1 calculates. Then blocks 2 and 3 in the same way: 5 all-gathers in all.'},
    {w:[0],g:5,r:0,s:[['outer part',Q,4]],t:'No block is whole.'},
    {w:[0,4],a:3,g:7,r:0,s:[['outer part',Q,4],['block 3',B,0],['slopes of block 3',B,1],['block 2 arriving',B,2]],t:'Block 3 calculates backward, block 2 arrives.'},
    {w:[0,3],a:2,o:4,g:8,r:1,s:[['outer part',Q,4],['block 2',B,0],['slopes of block 2',B,1],['block 1 arriving',B,2],['slopes of block 3 leaving',B,3]],t:"Most is borrowed now: four blocks' worth and the outer part."},
    {w:[0,1],o:2,g:9,r:3,s:[['outer part',Q,4],['block 0',B,0],['slopes of block 0',B,1],['slopes of block 1 leaving',B,3]],t:'Block 0 is the last. Then its slopes and those of the outer part leave: 5 reduce-scatters in all.'},
    {w:[],g:9,r:5,s:[],t:'The optimiser moves the own quarter.'}];
  const drB=$('fs-dr-b'),stepB=i=>{const W=Math.min(620,RD.width(drB)),S=ST[i],N=['outer','block 0','block 1','block 2','block 3'],u=(W-4)/4.7;let b='',x=2;
    N.forEach((n,k)=>{const w=(k?1:.7)*u-5,wh=S.w.includes(k),ar=S.a===k,go=S.o===k;b+=rect(x,20,w,72,wh?mix(C[0],22):'none',wh?C[0]:ar?C[2]:L,{d:!wh})+rect(x,74,w,18,mix(C[0],70),C[0])+T(x+w/2,13,n,{fs:12.5,a:'middle',w:wh?700:400,fill:wh?I:M});
      const s=wh?'whole':ar?'arrives':go?'slopes go':'';if(s)b+='<g class="rd-new">'+T(x+w/2,50,s,{fs:12,a:'middle',w:600,fill:wh?I:M})+'</g>';x+=w+5});
    b+=T(2,116,'beside the own quarter: '+(S.s.reduce((a,s)=>a+s[1],0)/1e6).toFixed(1)+' MB',{fs:13.5,w:700});
    const sc=(W-4)/12.75e6;x=2;S.s.forEach((s,k)=>{const c=s[2]===4?O:C[s[2]];b+='<g class="rd-new">'+rect(x,124,s[1]*sc,24,mix(c,45),c,{rx:1})+'</g>';x+=s[1]*sc});b+=line(2,152,W-2,152,L)+T(W-2,167,'12.7 MB, one whole model',{fs:12,a:'end',fill:M});
    S.s.forEach((s,k)=>{const c=s[2]===4?O:C[s[2]],yy=186+k*18;b+=rect(2,yy-10,11,11,mix(c,45),c,{rx:2})+T(20,yy,s[0]+', '+(s[1]/1e6).toFixed(s[1]<1e6?1:2)+' MB',{fs:12.5})});
    b+=T(2,288,'so far: '+S.g+(S.g===1?' all-gather, ':' all-gathers, ')+S.r+(S.r===1?' reduce-scatter':' reduce-scatters'),{fs:13,w:700});
    drB.innerHTML=PTW.svg(W,350,b+para(S.t,2,309,W-8,{fill:M}),'step '+(i+1)+': '+S.t)};
  const Bm=RD.anim({card:'fs-fig-b',ctl:'fs-ctl-b',n:9,ms:5000,label:'Moment of one training step with FSDP2',list:'fs-sx-b',draw:stepB});

  // section 4: five pieces, one piece
  fig('fs-f-units',W=>{const u=(W-4)/4.7,N=['outer','block 0','block 1','block 2','block 3'],col=[O].concat(C);let b='';
    [0,1].forEach(f=>{const y=f*118;b+=T(2,y+14,f?'only fully_shard(model)':'each block, then the model',{fs:13,w:700});let x=2;N.forEach((n,k)=>{const w=(k?1:.7)*u-(f?0:5);b+=rect(x,y+24,w,42,mix(f?O:col[k],26),f?'none':col[k],{rx:f?0:4})+T(x+w/2,y+50,n,{fs:12.5,a:'middle'});x+=w+(f?0:5)});if(f)b+=rect(2,y+24,x-2,42,'none',O,{sw:2});b+=T(2,y+86,f?'gathered at once: 12.7 MB':'gathered at once: 0.1 MB, or 3.16 MB for a block',{fs:12.5,fill:M})});
    return PTW.svg(W,212,b,'With one call for each block and one for the model there are five pieces; with only the last call the whole model is one piece')});

  // section 5: rest and highest moment
  const BI=@@FIG bill@@;
  fig('fs-f-bill',W=>{const s=(W-62)/BI[0][1];let b='';['DDP, any number of ranks','FSDP2, two ranks','FSDP2, four ranks'].forEach((n,k)=>{const y=k*62,[a,z]=BI[k],c=C[k?0:1];b+=T(2,y+14,n,{fs:13,w:700})+rect(2,y+22,a*s,24,mix(c,65),c,{rx:2})+rect(2+a*s,y+22,(z-a)*s,24,mix(c,20),c,{rx:2})+T(2+z*s+6,y+39,(z/1e6).toFixed(1),{fs:13,w:700})+(a*s>50?T(8,y+39,(a/1e6).toFixed(1),{fs:12.5,w:600}):'')});return PTW.svg(W,182,b+T(W-2,180,'MB',{fs:12.5,a:'end',fill:M}),'Highest moment: DDP 518.1 MB, FSDP2 on two ranks 248.9, on four 159.4')});

  // section 6: four files, two ranks
  fig('fs-f-dcp',W=>{const a=W*.44,x1=W*.62,w1=W-x1-2;let b=T(2,14,'the files',{fs:13,w:700})+T(x1,14,'the new ranks',{fs:13,w:700});for(let k=0;k<4;k++){const y=24+k*48;b+=rect(2,y,a-2,40,mix(C[k],28),C[k])+T(12,y+17,'of rank '+k,{fs:12.5,w:600})+T(12,y+33,'rows '+k*256+' to '+(k*256+255),{fs:12,fill:M})}
    [0,1].forEach(r=>{const y=24+r*96;b+=rect(x1,y,w1,44,mix(C[2*r],28),C[2*r],{rx:0})+rect(x1,y+44,w1,44,mix(C[2*r+1],28),C[2*r+1],{rx:0})+T(x1+w1/2,y+40,'rank '+r,{fs:13,a:'middle',w:700})+T(x1+w1/2,y+57,r*512+' to '+(r*512+511),{fs:12,a:'middle',fill:M});[0,1].forEach(j=>{const k=2*r+j;b+=PTW.arrow(a+4,44+k*48,x1-5,y+22+j*44,{c:C[k],w:1.8})})});
    return PTW.svg(W,222,b,'Rank 0 of 2 reads rows 0 to 511 from the files of the old ranks 0 and 1, rank 1 reads rows 512 to 1023 from those of ranks 2 and 3')});

  // section 7: the norm
  fig('fs-f-norm',W=>{const s=Math.min((W-150)/8.085,19),x=100,y=24+7.6101*s,x2=x+8.085*s;let b='<path d="M'+x+' '+r1(y-7.6101*s)+' L'+x+' '+r1(y)+' L'+r1(x2)+' '+r1(y)+' Z" fill="'+mix(G,10)+'" stroke="none"/>'+line(x,y-7.6101*s,x,y,C[0],4)+line(x,y,x2,y,C[1],4)+line(x,y-7.6101*s,x2,y,G,4)+rect(x,y-12,12,12,'none',M,{rx:0});
    b+=T(x-8,y-3.8*s-4,'rank 0',{fs:13,a:'end'})+T(x-8,y-3.8*s+13,'7.6101',{fs:14,a:'end',w:700})+T((x+x2)/2,y+20,'rank 1: 8.0850',{fs:14,a:'middle',w:700})+T((x+x2)/2+10,y-3.8*s-16,'all slopes:',{fs:13})+T((x+x2)/2+10,y-3.8*s+2,'11.1032',{fs:14,w:700,fill:G});return PTW.svg(W,y+30,b,'A right triangle: short sides 7.6101 and 8.0850, long side 11.1032')});

  // section 8: the calculator
  const val=(k,d,lo)=>{const v=parseFloat($('fs-i-'+k).value);return isFinite(v)&&v>=lo?v:d};
  const fit=()=>{const el=$('fs-f-fit');if(!el)return;const W=Math.min(620,RD.width(el)),n=val('n',3,.001),bl=Math.round(val('b',32,1)),c=Math.round(val('c',4,1)),g=val('g',32,.1),kp=val('k',11.7,0),m=4*n,f=v=>v>=100?Math.round(v).toLocaleString('en-US'):v>=10?v.toFixed(1):v>=1?v.toFixed(2):v.toFixed(3),R=[['DDP',5*m,0,6*m],['FSDP2, '+c+(c===1?' card':' cards'),4*m/c,4*m/bl,5*m/c]],mx=Math.max(g,5*m+kp,R[1][1]+R[1][2]+kp),s=(W-6)/mx;let b='';
    R.forEach(([k,a,z,u],i)=>{const y=22+i*84,all=a+z+kp,ok=all<g&&u<g,tight=g-Math.max(all,u)<g/10,co=C[i?0:1];b+=T(2,y+12,k+': '+f(a)+(i?' + '+f(z):'')+' + '+f(kp)+' = '+f(all)+' GB',{fs:13.5,w:700})+rect(2,y+20,a*s,24,mix(co,60),co,{rx:2})+(z?rect(2+a*s,y+20,z*s,24,mix(co,20),co,{rx:2}):'')+rect(2+(a+z)*s,y+20,kp*s,24,mix(co,8),co,{rx:2})+T(2,y+62,'update: '+f(u)+' GB. '+(!ok?'Does not fit':(tight?'Too tight, ':'Fits, ')+f(g-Math.max(all,u))+' GB left'),{fs:13,w:600,fill:ok&&!tight?G:X})});
    const gx=2+g*s;b+=[39,123].map(y=>line(gx,y,gx,y+33,I,1.8,1)).join('')+T(gx<W/2?gx+4:gx-4,13,'the card: '+f(g)+' GB',{fs:12.5,a:gx<W/2?'start':'end',fill:M});
    el.innerHTML=PTW.svg(W,196,b+T(2,190,f(m)+' GB of parameters, '+f(m/bl)+' GB in a block',{fs:12.5,fill:M}),'Memory of one card with DDP and with FSDP2')};
  ['n','b','c','g','k'].forEach(k=>{const e=$('fs-i-'+k);if(e)e.addEventListener('input',fit)});stat.push(fit);

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bm.redraw()});
})();
