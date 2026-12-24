// The figures of lesson 2, 2D, with the course's shared drawings (PTW). Numbers: the course's example by hand; checked by lesson2/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',B='var(--c1)',O='var(--c2)',G='var(--good)',X='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('ct-strip').innerHTML=PTW.strip({lesson:2});$('ct-place').textContent=PTW.place(2);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',sup=s=>'('+s.join(', ')+(s.length===1?',':'')+')';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const cell=(x,y,w,h,v,c,o)=>{o=o||{};return rect(x+1,y+1,w-2,h-2,o.empty||!c?'var(--card)':mix(c,o.p||30),o.empty?L:c||'var(--dim)',{d:o.empty||o.d})+(o.empty?'':T(x+w/2,y+h/2+4.7,v,{fs:o.fs||13.5,a:'middle',w:600,fill:o.mute?M:undefined}))};
  const note=(y,s,W)=>PTW.wrap(s,W-8,12.5).map((t,k)=>T(2,y+k*16,t,{fs:12.5,fill:M})).join('');
  const stat=[],ptw=(id,o)=>{const el=$(id);if(el)stat.push(()=>PTW.draw(el,'grid',typeof o==='function'?o(RD.width(el)):o))},fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})};
  const ch=['e','h','s'],XS=[[2,0,0,1],[0,2,0,0]],YS=[[0,0,1,0],[2,0,0,2]],SC=[[0,1.7918,1.0986],[.6931,0,.6931],[1.0986,1.3863,0]],PR=[[.1,.6,.3],[.4,.2,.4],[.375,.5,.125]];

  // section 1: the step
  const SL=[[-.1875,.25,-.0625],[-.075,.025,.05],[-.15625,.125,.03125]],NW=[[.75,.7918,1.3486],[.9931,-.1,.4931],[1.7236,.8863,-.125]],three=(id,d,t,g)=>ptw(id,w=>({data:d,title:t,rows:ch,cols:ch,digits:4,[g?'good':'lit']:[[0,1]],cell:Math.min(92,(w-30)/3)}));
  three('ct-f-t',SC,'table');three('ct-f-s',SL,'slopes');three('ct-f-n',NW,'table - 4 * slopes',1);

  // section 3: rows divided by a sum
  const PW=[[1,6,3],[2,1,2],[3,4,1]],sums=PW.map(r=>r[0]+r[1]+r[2]),withSum=d=>d.map(r=>r.concat(r.reduce((a,b)=>a+b,0)));
  const share=(id,t,f,k)=>ptw(id,w=>({data:withSum(PW.map((r,i)=>r.map((v,j)=>+(v/f(i,j)).toFixed(4)))),title:t,rows:ch,cols:ch.concat('row sum'),[k]:[[null,3]],cell:Math.min(76,(w-30)/4)}));
  share('ct-f-bad','powers / powers.sum(dim=1): columns divided by 10, 5, 8',(i,j)=>sums[j],'bad');share('ct-f-good','powers / powers.sum(dim=1, keepdim=True): rows divided by 10, 5, 8',i=>sums[i],'good');

  // section 4: five ways to index
  const GR=[[10,20,30],[40,50,60]];[['ct-f-i1','grid[1, 2]: ()',[[1,2]]],['ct-f-i2','grid[1]: (3,)',[[1,null]]],['ct-f-i3','grid[:, 1]: (2,)',[[null,1]]],['ct-f-i4','grid[:, 1:2]: (2, 1)',[[null,1]]],['ct-f-i5','grid[grid > 25]: (4,)',[[0,2],[1,null]]]].forEach(([id,t,l])=>ptw(id,{data:GR,title:t,lit:l,cell:46}));

  // section 5: the look-up
  const CO=[B,'var(--c3)',O];
  fig('ct-f-look',W=>{const two=W>=440,c=Math.min(66,two?(W/2-60)/3:(W-60)/3),h=28;let b=T(2,14,'table, shape (3, 3)',{fs:13,w:700}),y=22;
    const line=(x,y,k,lab)=>T(x+34,y+18.5,lab,{fs:12.5,a:'end',w:600,fill:M})+SC[k].map((v,j)=>cell(x+42+j*c,y,c,h,v.toFixed(4),CO[k],{fs:13})).join('');
    ch.forEach((a,k)=>{b+=line(2,y,k,a+' ('+k+')');y+=h});y+=26;
    XS.forEach((w,i)=>{const x=two?2+i*(W/2+4):2,y0=two?y:y+i*(4*h+36);b+=T(x,y0,'scores['+i+'], "'+w.map(v=>ch[v]).join('')+'"',{fs:13,w:700});w.forEach((v,t)=>{b+=line(x,y0+8+t*h,v,ch[v]+' ('+v+')')})});y+=(two?0:4*h+36)+8+4*h;
    return PTW.svg(W,y+4,b,'The table with one colour for each row, and the scores of the two windows made of these rows')});

  // section 6: one number out of every row
  ptw('ct-f-two',w=>({data:PR,title:'three.gather(1, which): one number from each row',rows:['row 0','row 1','row 2'],cols:['column 0','column 1','column 2'],good:[[0,2],[1,1],[2,0]],cell:Math.min(84,(w-60)/3)}));
  ptw('ct-f-pick',w=>({data:XS.map(r=>r.map(v=>PR[v])),title:'p',names:['p[0], "seeh"','p[1], "esee"'],rows:XS.map((r,i)=>r.map((v,t)=>ch[v]+', then '+ch[YS[i][t]])),cols:ch,good:YS.flatMap((r,i)=>r.map((v,t)=>[i,t,v])),cell:w>560?52:0}));
  ptw('ct-f-right',w=>({data:XS.map((r,i)=>r.map((v,t)=>PR[v][YS[i][t]])),title:'right.squeeze(2), shape (2, 4)',rows:['window 0','window 1'],cols:['place 0','place 1','place 2','place 3'],good:[[null,null]],cell:Math.max(52,Math.min(84,(w-90)/4))}));

  // section 2: the rule in six steps
  const S4='var(--c4)',drA=$('ct-dr-a'),stepA=i=>{const W=Math.min(620,RD.width(drA)),c=Math.min(50,(W-48)/9),h=30,gap=(W-9*c)/2,x2=3*c+gap,x3=6*c+2*gap;let b='';
    const P=i<4?{n:'row',s:[3]}:i===4?{n:'column',s:[2,1]}:{n:'two',s:[2]},bad=i===5,bw=46,bx=k=>108+k*(bw+8);
    const sizes=(y,name,s,full)=>{let q=T(2,y+20,name,{fs:13.5,w:700});for(let k=0;k<2;k++){const o=k-(2-s.length),v=o<0?(full?1:null):s[o];if(v===null)q+=rect(bx(k)+1,y+1,bw-2,28,'none',L,{d:1});else{const one=v===1&&[2,3][k]!==1,cc=bad&&k===1?X:one?S4:B;q+=rect(bx(k)+1,y+1,bw-2,28,mix(cc,28),cc,{d:o<0})+T(bx(k)+bw/2,y+20,v,{fs:14.5,a:'middle',w:700})}}return q};
    b+=sizes(0,'grid',[2,3],1)+sizes(34,P.n,P.s,i>0);
    const say=[['','equal'],['1: stretch','equal'],['1: stretch','equal'],['1: stretch','equal'],['equal','1: stretch'],['1: stretch','3 and 2: no']][i];say.forEach((t,k)=>{if(t)b+=T(bx(k)+(k?4:bw-4),82,t,{fs:12.5,w:600,a:k?'start':'end',fill:/no/.test(t)?X:/str/.test(t)?S4:B})});
    const y=106;b+=T(2,y,'grid',{fs:13,w:700})+GR.map((r,a)=>r.map((v,j)=>cell(j*c,y+8+a*h,c,h,v,B)).join('')).join('')+T(3*c+gap/2,y+8+h+5,'+',{fs:16,a:'middle',w:700});
    const st=i>=2;let R=null,Q='';
    if(i<4){Q=T(x2,y,st?'row, stretched':'row',{fs:13,w:700});[0,1].forEach(a=>[1,2,3].forEach((v,j)=>{Q+=a&&!st?cell(x2+j*c,y+8+a*h,c,h,'',0,{empty:1}):'<g class="'+(a&&i===2?'rd-new':'')+'">'+cell(x2+j*c,y+8+a*h,c,h,v,S4,{d:a,p:a?14:32})+'</g>'}));if(i===3)R=GR.map((r)=>r.map((v,j)=>v+j+1))}
    else if(i===4){Q=T(x2,y,'column, stretched',{fs:13,w:700});[100,200].forEach((v,a)=>[0,1,2].forEach(j=>{Q+=cell(x2+j*c,y+8+a*h,c,h,v,S4,{d:j,p:j?14:32,fs:12.5})}));R=GR.map((r,a)=>r.map(v=>v+(a+1)*100))}
    else{Q=T(x2,y,'two',{fs:13,w:700});[100,200].forEach((v,j)=>{Q+=cell(x2+j*c,y+8,c,h,v,X,{fs:12.5})});Q+=cell(x2+2*c,y+8,c,h,'?',X,{d:1,p:8});[0,1,2].forEach(j=>{Q+=cell(x2+j*c,y+8+h,c,h,'',0,{empty:1})})}
    b+=Q+T(x3-gap/2,y+8+h+5,'=',{fs:16,a:'middle',w:700})+T(x3,y,bad?'refused':'result',{fs:13,w:700,fill:bad?X:R?undefined:M})+[0,1].map(a=>[0,1,2].map(j=>R?'<g class="rd-new">'+cell(x3+j*c,y+8+a*h,c,h,R[a][j],G,{fs:12.5})+'</g>':cell(x3+j*c,y+8+a*h,c,h,'',0,{empty:1})).join('')).join('');
    const cap=['From the right: 3 under 3. The 2 has no partner.','The missing size counts as 1 (dashed box).','The dashed row is the same three numbers, read again.','(2, 3) and (2, 3): element by element.','Here the 1 stands on the right, so the column is stretched sideways.','No size of 1 here, so nothing can be stretched.'][i];
    b+=note(y+8+2*h+22,cap,W);drA.innerHTML=PTW.svg(W,y+8+2*h+44,b,'step '+(i+1)+': '+cap)};
  const A=RD.anim({card:'ct-fig-a',ctl:'ct-ctl-a',n:6,ms:5000,label:'Step of the broadcasting rule',list:'ct-sx-a',draw:stepA});

  // section 3: (8,) against (8, 1)
  const drB=$('ct-dr-b'),N8=[1,2,3,4,5,6,7,8],stepB=i=>{const w=RD.width(drB);drB.innerHTML=i<3?PTW.broadcast({a:N8,b:N8,aName:'guess',bName:'truth',upTo:i,lit:'diagonal',width:w}):PTW.grid({data:N8.map(q=>N8.map(p=>(p-q)*(p-q))),title:'(guess - truth) ** 2, shape (8, 8)',good:N8.map((_,k)=>[k,k]),cell:Math.max(30,Math.min(44,(w-6)/8)),note:'the 64 squares add up to 672; 672 / 64 = 10.5',width:w})};
  const Bm=RD.anim({card:'ct-fig-b',ctl:'ct-ctl-b',n:4,ms:5000,label:'Step of the unwanted stretch',list:'ct-sx-b',draw:stepB});

  // section 7: rows meet columns
  const drC=$('ct-dr-c'),AA=[[1,2,0],[0,1,3]],WW=[[1,0,2,1],[0,1,1,2],[2,1,0,0]],stepC=i=>{const W=Math.min(620,RD.width(drC)),c=Math.min(54,(W-26)/7),h=32,x0=(W-7*c-22)/2,xr=x0+3*c+22,yw=22,ya=yw+3*h+30;let b=T(xr,14,'W, shape (3, 4)',{fs:13,w:700})+T(x0,ya-8,'A, shape (2, 3)',{fs:13,w:700});
    const at=[null,[0,0],[0,1],[0,null],[1,null]][i],done=(r,k)=>i>=4||(r===0&&(i===3||(i===2&&k<2)||(i===1&&k===0)));
    WW.forEach((r,a)=>r.forEach((v,k)=>{b+=cell(xr+k*c,yw+a*h,c,h,v,at&&(at[1]===null||at[1]===k)?O:0)}));AA.forEach((r,a)=>r.forEach((v,k)=>{b+=cell(x0+k*c,ya+a*h,c,h,v,at&&at[0]===a?B:0)}));
    [0,1].forEach(a=>[0,1,2,3].forEach(k=>{const v=AA[a].reduce((s,q,j)=>s+q*WW[j][k],0),now=at&&at[0]===a&&(at[1]===null||at[1]===k);b+=done(a,k)?'<g class="'+(now?'rd-new':'')+'">'+cell(xr+k*c,ya+a*h,c,h,v,G,{p:now?38:14})+'</g>':cell(xr+k*c,ya+a*h,c,h,'',0,{empty:1})}));
    const y=ya+2*h+22,cap=['A @ W will be (2, 4): a row for each place, a column for each score.','1 × 1 + 2 × 0 + 0 × 2 = 1','1 × 0 + 2 × 1 + 0 × 1 = 2','The columns 2 and 3 of W give 2 + 2 + 0 = 4 and 1 + 4 + 0 = 5.','0 + 0 + 6 = 6, 0 + 1 + 3 = 4, 0 + 1 + 0 = 1, 0 + 2 + 0 = 2'][i];b+=note(y,cap,W);drC.innerHTML=PTW.svg(W,y+24,b,'step '+(i+1)+': '+cap)};
  const Cm=RD.anim({card:'ct-fig-c',ctl:'ct-ctl-c',n:5,ms:4800,label:'Step of the matmul',list:'ct-sx-c',draw:stepC});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bm.redraw();Cm.redraw()});
})();
