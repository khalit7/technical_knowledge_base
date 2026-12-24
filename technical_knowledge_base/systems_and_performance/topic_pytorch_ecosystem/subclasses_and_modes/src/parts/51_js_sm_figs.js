// The figures of lesson 22, 2D, with the course's shared drawings (PTW). Every number stands in lesson22/l22.json or is worked out by hand on the page (lesson22/check_numbers.py).
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',V='var(--c4)',X='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('sm-strip').innerHTML=PTW.strip({lesson:22});$('sm-place').textContent=PTW.place(22);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const box=(x,y,w,h,c,t,o)=>{o=o||{};const l=t.length,y0=y+h/2-(l-1)*8+4.5;return rect(x,y,w,h,o.plain?'var(--card)':mix(c,o.p||18),c,o)+t.map((s,i)=>T(x+w/2,y0+i*16,s,{fs:i?12.5:13.5,a:'middle',w:i?400:700,fill:i&&!o.ink?M:I})).join('')};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})};
  // a table of numbers: rows of strings, cell width cw, height ch
  const grid=(x,y,rows,cw,ch,c,o)=>{o=o||{};let b='';rows.forEach((r,i)=>r.forEach((v,j)=>{b+=rect(x+j*cw,y+i*ch,cw,ch,mix(c,o.p||16),c,{rx:0,sw:1})+T(x+j*cw+cw/2,y+i*ch+ch/2+4.5,v,{fs:o.fs||12.5,a:'middle'})}));return b};

  // section 1: one call through both doors
  const dr=$('sm-dr-a'),S=[['F.linear(x, weight, bias)','your line',I],['upper door','__torch_function__',O],['autograd','takes linear apart',V],['lower door','__torch_dispatch__',G],['CPU kernel','computes',B]],
    logU=[[],['linear'],['linear'],['linear'],['linear'],['linear','backward']],logL=[[],[],[],['t'],['t','addmm'],['t','addmm','t','mm','detach']],at=[0,1,2,3,3,3];
  const step=i=>{const W=Math.min(620,RD.width(dr)),w=Math.round(W*.56),x2=w+26,w2=W-x2-2,h=46,g=20;let b='';
    S.forEach(([n,d,c],j)=>{const y=2+j*(h+g),on=at[i]===j,been=j<at[i]||(i>=3&&j===4);b+=rect(2,y,w,h,j===0?(on?mix(I,10):'var(--card)'):mix(c,on?34:been?16:7),on?I:c,{sw:on?2.6:1.1})+T(2+w/2,y+19,n,{fs:W<400&&j===0?12:13.5,a:'middle',w:700})+T(2+w/2,y+36,j===2&&i===5?'follows its note back':d,{fs:12,a:'middle',fill:M});
      if(j)b+=PTW.arrow(2+w/2,y-g+1,2+w/2,y-3,{c:(at[i]>=j||(i>=3&&j===4))?I:L,w:2})});
    [[1,'upper has seen',logU[i],O],[3,'lower has seen',logL[i],G]].forEach(([j,t,l,c],m)=>{const y=m?168:46,hh=m?144:92;b+=rect(x2,y,w2,hh,'var(--card)',c,{d:1})+T(x2+8,y+17,t,{fs:12,fill:M});const n=m?(i<3?0:i===3?1:2):1;
      l.forEach((s,k)=>{const nw=(m?(i===3&&k===0)||(i===4&&k===1)||(i===5&&k>1):(i===1&&k===0)||(i===5&&k===1));b+='<g'+(nw?' class="rd-new"':'')+'>'+T(x2+8,y+37+k*20,s,{fs:13,w:700,fill:(m?k>1:k>0)?O:I})+'</g>'})});
    const s=['you call F.linear','the upper door sees linear, whole','autograd: linear is t and addmm','the lower door sees t','the lower door sees addmm','the way back, in orange'][i];dr.innerHTML=PTW.svg(W,356,b+T(2,350,(i+1)+'. '+s,{fs:13,fill:M}),'step '+(i+1)+': '+s)};
  const A=RD.anim({card:'sm-fig-a',ctl:'sm-ctl-a',n:6,ms:5200,label:'Step of the call',list:'sm-sx-a',draw:step});

  // section 2: the ruler
  fig('sm-f-ruler',W=>{const x0=34,u=(W-68)/4,X=v=>x0+(v-.60)/.01*u;let b='<line x1="'+(x0-14)+'" x2="'+(W-20)+'" y1="96" y2="96" stroke="'+I+'" stroke-width="1.6"/>';
    [60,61,62,63,64].forEach((k,i)=>{const x=x0+i*u,on=k===62;b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="86" y2="106" stroke="'+(on?B:I)+'" stroke-width="'+(on?3:1.4)+'"/>'+T(x,124,'0.'+k,{fs:12.5,a:'middle',w:on?700:400})+T(x,142,String(k),{fs:13,a:'middle',w:on?700:400,fill:on?B:M})});
    b+=T(W/2,162,'whole number that is stored',{fs:12,a:'middle',fill:M});const p=X(.624),q=X(.62);b+='<circle cx="'+r1(p)+'" cy="96" r="6" fill="'+O+'"/>'+T(p+4,34,'0.624',{fs:14,w:700,a:'start',fill:O})+PTW.arrow(p,70,q+2,70,{c:O,w:2.2})+'<line x1="'+r1(p)+'" x2="'+r1(p)+'" y1="40" y2="88" stroke="'+O+'" stroke-width="1.2" stroke-dasharray="3 3"/>'+T(q-6,66,'0.004',{fs:12.5,a:'end',fill:O,w:700});
    return PTW.svg(W,170,b,'A ruler with a mark every 0.01: the number 0.624 moves by 0.004 to the mark 0.62, which is stored as 62')});

  // section 3: the shell
  fig('sm-f-shell',W=>{const cw=Math.min(50,(W-120)/4),gx=20;let b=rect(3,3,W-6,214,'var(--card)',V,{d:1,sw:2.2})+T(W/2,26,'Int8Weight',{fs:14.5,a:'middle',w:700})+T(W/2,45,'says: 2 by 4, float32',{fs:12.5,a:'middle',fill:M});
    const y=92;b+=T(gx,y-10,'small, int8',{fs:12.5,w:700})+grid(gx,y,[['62','−127','31','5'],['26','50','−127','0']],cw,34,B);const sx=W-20-56;b+=T(sx+56,y-10,'scale',{fs:12.5,w:700,a:'end'})+grid(sx,y,[['0.01'],['0.002']],56,34,O);
    b+=T(gx,y+90,'8 bytes',{fs:12.5,fill:M})+T(sx+56,y+90,'2 × 4 bytes',{fs:12.5,a:'end',fill:M});return PTW.svg(W,220,b,'A dashed shell named Int8Weight says 2 by 4, float32. Inside are an int8 table and two scales')});

  // section 4: the layer step by step
  const db=$('sm-dr-b'),stb=i=>{const W=Math.min(620,RD.width(db)),cw=Math.min(48,(W-96)/4);let b='';const tb=(x,y,turn,on)=>{const R=[['62','−127','31','5'],['26','50','−127','0']];let q=rect(x-8,y-26,4*cw+16+56,104,'var(--card)',V,{d:1,sw:on?2.4:1.3});q+=T(x,y-9,turn?'says 4 by 2, "turned"':'says 2 by 4',{fs:12.5,w:700,fill:turn?O:I});return q+grid(x,y,R,cw,30,B)+grid(x+4*cw+6,y,[['0.01'],['0.002']],46,30,O,{fs:12})};
    const op=['detach','t','addmm','addmm','t','mm'][i],who=['nn.Parameter asks','F.linear asks','F.linear asks','the same call','backward asks','backward asks'][i];b+=box(2,2,Math.min(190,W*.5),42,G,[op,who]);
    b+=tb(12,82,i>=1&&i<4,i<2||i===4);const y=192,w=W-4;
    if(i===0)b+='<g class="rd-new">'+T(2,y+10,'new shell, the same two tables',{fs:13.5,w:700})+T(2,y+30,'nothing is copied',{fs:12.5,fill:M})+'</g>';
    if(i===1)b+='<g class="rd-new">'+T(2,y+10,'new shell with a new sign',{fs:13.5,w:700})+T(2,y+30,'the tables stay as they are',{fs:12.5,fill:M})+'</g>';
    if(i===2||i===3){const c=(w-20)/2;b+=(i===2?'<g class="rd-new">':'<g>')+T(2,y+4,'x times the whole numbers',{fs:12.5,fill:M})+box(2,y+12,c,32,B,['−79'])+box(22+c,y+12,c,32,B,['−255'])+'</g>';
      if(i===3)b+='<g class="rd-new">'+T(2,y+64,'times scale, plus bias',{fs:12.5,fill:M})+box(2,y+72,c,48,O,['−0.29','−79 × 0.01 + 0.5'],{ink:1})+box(22+c,y+72,c,48,O,['−1.01','−255 × 0.002 − 0.5'],{ink:1})+'</g>'}
    if(i===4)b+='<g class="rd-new">'+T(2,y+10,'the sign is taken away',{fs:13.5,w:700})+T(2,y+30,'the note of addmm asks for this',{fs:12.5,fill:M})+'</g>';
    if(i===5){const c=(w-20)/2,d=(w-18)/4;b+='<g class="rd-new">'+T(2,y+4,'slopes of the outputs, 1 and 1, times scale',{fs:12.5,fill:M})+box(2,y+12,c,32,O,['0.01'])+box(22+c,y+12,c,32,O,['0.002'])+T(2,y+64,'times the whole numbers: slopes of x',{fs:12.5,fill:M});['0.672','−1.17','0.056','0.05'].forEach((s,j)=>{b+=box(2+j*(d+6),y+72,d,34,G,[s])});b+='</g>'}
    const s=['detach: a new shell','t: a sign, no turning','addmm: whole numbers first','scale and bias, float32 again','the way back: t, turned back','the way back: mm'][i];db.innerHTML=PTW.svg(W,342,b+T(2,336,(i+1)+'. '+s,{fs:13,fill:M}),'step '+(i+1)+': '+s)};
  const A2=RD.anim({card:'sm-fig-b',ctl:'sm-ctl-b',n:6,ms:5600,label:'Step of the layer',list:'sm-sx-b',draw:stb});

  // section 4: where the scale stands, forward and back
  fig('sm-f-order',W=>{const R=[['62','−127','31','5'],['26','50','−127','0']],Z=['0.01','0.002'],cw=Math.min(46,(W-150)/4),h=30,gw=4*cw;let b='';
    const x0=6;b+=T(2,14,'forward',{fs:14,w:700})+T(x0+gw/2,34,'x goes in',{fs:12.5,a:'middle',fill:M})+PTW.arrow(x0+gw/2,38,x0+gw/2,54,{c:B,w:2})+grid(x0,58,R,cw,h,B);
    R.forEach((r,i)=>{const y=58+i*h;b+=PTW.arrow(x0+gw+2,y+h/2,x0+gw+18,y+h/2,{c:I,w:2})+grid(x0+gw+22,y,[[Z[i]]],52,h,O,{fs:12.5})+T(x0+gw+80,y+h/2+4.5,'out '+(i+1),{fs:12.5,w:700})});b+=T(x0+gw+48,52,'scale last',{fs:12.5,a:'middle',fill:O,w:700});
    const y0=160,x1=W-6-gw;b+='<line x1="2" x2="'+(W-2)+'" y1="138" y2="138" stroke="'+L+'"/>'+T(2,y0,'way back',{fs:14,w:700});R.forEach((r,i)=>{const y=y0+30+i*h;b+=T(x1-122,y+h/2+4.5,'slope 1',{fs:12.5,w:700})+grid(x1-74,y,[[Z[i]]],52,h,O,{fs:12.5})+PTW.arrow(x1-20,y+h/2,x1-3,y+h/2,{c:I,w:2})});
    b+=T(x1-48,y0+22,'scale first',{fs:12.5,a:'middle',fill:O,w:700})+grid(x1,y0+30,R,cw,h,B);['0.672','−1.17','0.056','0.05'].forEach((s,j)=>{const x=x1+j*cw+cw/2;b+=PTW.arrow(x,y0+92,x,y0+108,{c:B,w:1.8})+T(x,y0+124,s,{fs:12.5,a:'middle',w:700})});b+=T(x1-10,y0+124,'slopes of x',{fs:12.5,a:'end',fill:M});
    return PTW.svg(W,y0+132,b,'Forward: x goes through the whole numbers, then each row takes its scale. Way back: each slope takes the scale of its row, then goes through the whole numbers, and the columns are added up')});

  // section 4: bytes
  fig('sm-f-bytes',W=>{const u=(W-4)/12747776;let b='';[['float32',12582912,'12,747,776 bytes'],['8 bits',3182592,'3,347,456 bytes']].forEach(([n,v,t],i)=>{const y=i*62;b+=T(2,y+15,n,{fs:13.5,w:700})+T(W-2,y+15,t,{fs:13,a:'end'})+rect(2,y+22,v*u,26,mix(B,60),B,{rx:2})+rect(2+v*u,y+22,164864*u,26,M,M,{rx:0,sw:.5})});return PTW.svg(W,114,b,'All parameters: 12,747,776 bytes with float32 weights, 3,347,456 bytes with 8-bit weights')});

  // section 5: where the write goes
  fig('sm-f-quiet',W=>{const w=W-4,c=(w-18)/2;let b=T(2,14,'Quiet',{fs:14,w:700})+T(W-2,14,'optimiser: add_',{fs:12.5,a:'end',fill:M});
    b+=box(2,24,c,48,V,['8-bit weight','not changed'])+box(20+c,24,c,48,O,['float32 copy','add_ writes here'],{d:1})+PTW.arrow(3+c,48,18+c,48,{c:I,w:2})+PTW.arrow(20+c*1.5,75,20+c*1.5,98,{c:O,w:2})+box(20+c,102,c,34,M,['thrown away'],{plain:1,d:1})+T(2,112,'no error,',{fs:13,fill:X,w:700})+T(2,129,'loss still falls',{fs:13,fill:X,w:700});
    b+='<line x1="2" x2="'+(W-2)+'" y1="154" y2="154" stroke="'+L+'"/>'+T(2,178,'Int8Weight',{fs:14,w:700})+T(W-2,178,'optimiser: add_',{fs:12.5,a:'end',fill:M})+box(2,188,c,48,V,['8-bit weight','not changed'])+box(20+c,188,c,48,G,['stop','"no code for add_"'],{plain:1,ink:1,sw:2.2});
    return PTW.svg(W,240,b,'Quiet: the optimiser writes into a float32 copy that is thrown away. Int8Weight: an error that names the operator')});

  // section 6: who catches which
  fig('sm-f-who',W=>{const x=12,w=Math.min(170,W*.44),C=[['x @ table',0,1],['layer(x)',1,1],['x + 1',0,1],['layer(x)',1,0]];let b=rect(3,24,W-6,170,mix(G,7),G,{d:1,sw:1.6})+T(10,17,'with mode:',{fs:13,w:700});
    C.forEach(([t,s,m],i)=>{const y=i<3?36+i*52:210;b+=box(x,y,w,42,s?V:B,s?[t,'8-bit weight']:[t]);const tx=x+w+14;if(m)b+=T(tx,y+(s?17:26),W<400?'mode':'caught by the mode',{fs:12.5,fill:G,w:700});if(s)b+=T(tx,y+(m?35:26),W<400?(m?'then the weight':'the weight only'):(m?'then by the weight':'caught by the weight only'),{fs:12.5,fill:V,w:700})});
    return PTW.svg(W,258,b,'Three calls stand in the with block and are caught by the mode; the two calls that use the 8-bit weight are caught by the weight, also the one outside the block')});

  // section 7: FLOPs, and the three counts
  fig('sm-f-flops',W=>{const D=[['linear layers, forward',3232497664,B],['linear layers, way back',6464995328,B],['attention, forward',134217728,O],['attention, way back',335544320,O]],u=(W-66)/6464995328;let b='';D.forEach(([n,v,c],i)=>{const y=i*46;b+=T(2,y+13,n,{fs:12.5})+rect(2,y+19,Math.max(2,v*u),18,mix(c,55),c,{rx:2})+T(2+Math.max(2,v*u)+7,y+33,Math.round(v/1e6).toLocaleString('en-US'),{fs:13,w:700})});return PTW.svg(W,184,b,'Millions of FLOPs: linear layers forward 3,232, on the way back 6,465, attention forward 134, on the way back 336')});
  fig('sm-f-own',W=>{const u=(W-60)/120;let b='';[['a @ b',120],['table_product(a, b)',0],['table_product, with a formula',120]].forEach(([n,v],i)=>{const y=i*46;b+=T(2,y+13,n,{fs:12.5})+rect(2,y+19,Math.max(3,v*u),18,v?mix(G,45):mix(X,60),v?G:X,{rx:2})+T(2+Math.max(3,v*u)+7,y+33,v,{fs:13,w:700,fill:v?I:X})});return PTW.svg(W,138,b,'a @ b counts 120, table_product counts 0, with a formula it counts 120')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();A2.redraw()});
})();
