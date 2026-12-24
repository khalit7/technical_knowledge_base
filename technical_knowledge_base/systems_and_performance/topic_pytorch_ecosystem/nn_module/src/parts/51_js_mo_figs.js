// The figures of lesson 4, 2D, with the course's shared drawings (PTW). Counts and numbers: lesson4/l4.json, checked by lesson4/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',B='var(--c1)',R='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=PTW.num;
  $('mo-strip').innerHTML=PTW.strip({lesson:4});$('mo-place').textContent=PTW.place(4);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const cell=(x,y,w,h,v,c,fs)=>rect(x+1,y+1,w-2,h-2,c?mix(c,28):'var(--card)',c||'var(--dim)',{rx:4})+T(x+w/2,y+h/2+4.8,v,{fs:fs||14,a:'middle',w:600});
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(640,RD.width(el)))})},ptw=(id,o)=>{const el=$(id);if(el)stat.push(()=>PTW.draw(el,'grid',o(RD.width(el))))};
  const PART=[['table',1376],['layer 0',1056],['layer 1',1056],['out',1419]],ALL=4907;
  // one bar of the four parts, to size; c(i) gives a part's colour
  const bar=(W,y,h,c,txt)=>{let x=2,b='';PART.forEach(([n,k],i)=>{const w=(W-4)*k/ALL;b+=rect(x+1,y,w-2,h,mix(c(i),30),c(i),{rx:4})+T(x+w/2,y+18,n,{fs:13,a:'middle',w:600})+T(x+w/2,y+36,txt?txt(i):num(k),{fs:12.5,a:'middle'});x+=w});return b};

  // the opening
  fig('mo-f-bars',W=>PTW.svg(W,140,T(2,14,'Run 1, after 300 steps: 2,795 changed, 2,112 not',{fs:13,w:700})+bar(W,22,44,i=>i===1||i===2?R:B)+T(2,88,'Run 2: all 4,907 changed',{fs:13,w:700})+bar(W,94,44,()=>B),'Run 1: table 1,376 and out 1,419 changed, the two layers of 1,056 did not. Run 2: all changed'));

  // section 2: the line, the model with its list, the loop
  fig('mo-f-model',W=>{const n=W<480,lw=n?W-4:W*.4,mx=n?2:W-(W*.52)-2,mw=n?W-4:W*.52,my=n?92:2,mh=196;let b='';
    b+=rect(2,n?2:52,lw,56,'var(--soft)',L)+T(14,n?25:75,'self.table =',{fs:13,w:600})+T(14,n?45:95,'nn.Parameter(scores)',{fs:13,w:600});
    b+=n?PTW.arrow(W/2,60,W/2,90,{c:'var(--ink)',w:2}):PTW.arrow(lw+4,80,mx-2,80,{c:'var(--ink)',w:2});
    b+=rect(mx,my,mw,mh,mix(B,9),B,{rx:10})+T(mx+12,my+21,'model, a TableModel',{fs:13,w:700})+T(mx+12,my+43,'its list of Parameters, one entry:',{fs:12.5,fill:M});
    const c=Math.min(62,(mw-28)/3),gx=mx+(mw-3*c)/2;b+=rect(mx+8,my+52,mw-16,136,'var(--card)',B,{rx:8})+T(mx+18,my+71,'table, shape (3, 3)',{fs:13,w:700});
    [[0,1.7918,1.0986],[.6931,0,.6931],[1.0986,1.3863,0]].forEach((r,i)=>r.forEach((v,j)=>{b+=cell(gx+j*c,my+80+i*33,c,33,v?v.toFixed(c<50?2:4):'0',B,13)}));
    const y=my+mh+30;b+=PTW.arrow(mx+mw/2,my+mh+2,mx+mw/2,y-2,{c:'var(--ink)',w:2})+rect(2,y,W-4,54,'var(--soft)',L)+T(14,y+22,'for p in model.parameters():',{fs:13,w:600})+T(14,y+42,'the update for each p, whatever its name',{fs:12.5,fill:M});
    return PTW.svg(W,y+58,b,'The line self.table = nn.Parameter(scores) puts an entry table on the list of the model; the loop over model.parameters() reads that list')});

  // section 3: Linear by hand
  fig('mo-f-lin',W=>{const c=Math.min(92,(W-124)/5),h=38,x0=2,bx=x0+3*c+28,ox=bx+c+46,H=[1,2,3],WT=[[1,0,2],[1,-1,1]],bi=[10,20],o=[17,22],m=[7,2];let b=T(x0,14,'in, shape (3,)',{fs:13,w:700});H.forEach((v,j)=>{b+=cell(x0+j*c,22,c,h,v,B)});
    const y=106;b+=T(x0,y-10,'weight, (2, 3)',{fs:13,w:700})+T(bx,y-10,'bias, (2,)',{fs:13,w:700})+T(ox,y-10,'out, (2,)',{fs:13,w:700});
    WT.forEach((r,i)=>{const yy=y+i*76;r.forEach((v,j)=>{b+=cell(x0+j*c,yy,c,h,String(v).replace('-','−'),'var(--c6)')});b+=T(bx-13,yy+24,'+',{fs:15,a:'middle',w:700})+cell(bx,yy,c,h,bi[i],'var(--c4)')+PTW.arrow(bx+c+6,yy+h/2,ox-6,yy+h/2,{c:'var(--ink)'})+cell(ox,yy,c,h,o[i],G)+T(x0,yy+h+18,(i?'1×1 + 2×(−1) + 3×1 = 2':'1×1 + 2×0 + 3×2 = 7')+', and '+m[i]+' + '+bi[i]+' = '+o[i],{fs:12.5,fill:M})});
    return PTW.svg(W,y+142,b,'1, 2, 3 meets the row 1, 0, 2: 7, plus 10 is 17. It meets the row 1, -1, 1: 2, plus 20 is 22')});

  // section 6
  const PL=['place 0','place 1','place 2','place 3'];
  ptw('mo-f-back',w=>({data:[['1','0','0','0'],['1/2','1/2','0','0'],['1/3','1/3','1/3','0'],['1/4','1/4','1/4','1/4']],title:'back, shape (4, 4)',rows:PL,cols:['from 0','from 1','from 2','from 3'],lit:[[2,null]],cell:Math.max(48,Math.min(110,(w-70)/4))}));
  ptw('mo-f-back2',w=>({data:[[2,6,1,11],[2,4,3,5]],title:'one number at each place',rows:['before','mean so far'],cols:PL,lit:[[0,0],[0,1],[0,2]],good:[[1,2]],cell:Math.max(48,Math.min(110,(w-92)/4))}));

  // section 8: the trained models and what a new model gets from their state_dict
  fig('mo-f-state',W=>{const row=(y,head,red,l1,l2)=>T(2,y,head,{fs:13,w:700})+T(2,y+22,'trained: loss '+l1,{fs:12.5,fill:M})+bar(W,y+29,44,()=>B)+PTW.arrow(W/2,y+77,W/2,y+99,{c:'var(--ink)',w:2})+T(W/2+12,y+93,'state_dict, '+(red?3:7)+' entries',{fs:12.5,fill:M})+bar(W,y+103,44,i=>red&&(i===1||i===2)?R:B,i=>red&&(i===1||i===2)?'random':'loaded')+T(2,y+165,'new model: loss '+l2,{fs:12.5,fill:M});
    return PTW.svg(W,386,row(14,'Layers in a Python list',1,'2.3834','3.1389')+row(210,'Layers in an nn.ModuleList',0,'2.1440','2.1440'),'List: three entries loaded, the two layers stay random, loss 2.3834 becomes 3.1389. ModuleList: seven entries, loss 2.1440 both times')});

  // section 9: one table, two names
  fig('mo-f-tied',W=>{const w=Math.min(190,(W-20)/2),xr=W-w-2,c=W/2,O='var(--c2)';let b='';[[2,'table.weight','looks up a row'],[xr,'out.weight','makes 43 scores']].forEach(([x,n,u],k)=>{b+=rect(x,2,w,48,'var(--soft)',L)+T(x+w/2,22,n,{fs:13,a:'middle',w:700})+T(x+w/2,40,u,{fs:12.5,a:'middle',fill:M});
      const x1=x+w/2,x2=c+(k?46:-46);b+=PTW.arrow(x1-7,52,x2-7,116,{c:'var(--ink)',w:2})+PTW.arrow(x1+9,52,x2+9,116,{c:O,w:2,dash:true})});
    b+=T(Math.max(2,2+w/2-76),100,'−0.0171',{fs:13,w:700})+T(Math.min(W-52,xr+w/2+22),100,'−0.0286',{fs:13,w:700});
    b+=rect(c-120,118,240,76,mix(B,24),B,{rx:8})+T(c,140,'one Parameter, (43, 32)',{fs:13,a:'middle',w:700})+T(c,159,'1,376 numbers',{fs:12.5,a:'middle'})+T(c,182,'.grad of one: −0.0457',{fs:13,a:'middle',w:700});
    return PTW.svg(W,198,b,'table.weight and out.weight lead to one Parameter of 1,376 numbers; the slopes -0.0171 and -0.0286 add up to -0.0457')});

  // the puzzle: what gets onto the list, line by line
  const dr=$('mo-dr-a'),LINE=['super().__init__()','self.table = nn.Embedding(43, 32)','self.layers = [nn.Linear, nn.Linear]','self.out = nn.Linear(32, 43)','net.parameters()','self.layers = nn.ModuleList([...])'];
  const draw=i=>{const W=Math.min(640,RD.width(dr)),n=W<500,w=(W-14)/2,x2=w+14,E=44,top=62,H=196;let b=rect(2,2,W-4,34,'var(--soft)',L)+T(12,24,LINE[i],{fs:n?12.5:14,w:700});
    b+=rect(2,top,w-2,H,mix(B,9),B,{rx:10})+T(12,top+20,'registered',{fs:13,w:700})+rect(x2,top,w-2,H,'var(--soft)',L,{rx:10})+T(x2+10,top+20,'other attributes',{fs:13,w:700});
    const ent=(x,k,name,sub,c,on,isNew)=>{const y=top+32+k*(E+9);return '<g class="'+(on&&isNew?'rd-new':'')+'">'+rect(x+8,y,w-18,E,on?mix(c,28):'none',on?c:L,{d:!on})+(on?T(x+18,y+19,name,{fs:13,w:700})+T(x+18,y+36,sub,{fs:12}):'')+'</g>'},ml=i===5;
    b+=ent(2,0,'table',i>=4?'gives 1,376':n?'a module':'a module: yes',B,i>=1,i===1)+ent(2,1,'layers',n?'gives 2,112':'hands on: 2,112',G,ml,true)+ent(2,2,'out',i>=4?'gives 1,419':n?'a module':'a module: yes',B,i>=3,i===3);
    b+=ent(x2,0,'layers',n?'a list: 2,112':'a list, 2,112 numbers inside',R,i>=2&&!ml,i===2);
    const s=['Nothing is registered yet.','An Embedding is a module.','A list is none of the three types.','A Linear is a module.','1,376 + 1,419 = 2,795 of 4,907','1,376 + 2,112 + 1,419 = 4,907'][i];b+=T(W/2,top+H+28,s,{fs:15,a:'middle',w:700,fill:i===4?R:i===5?G:'var(--ink)'});
    if(i===1||i===3)b+=PTW.arrow(w/2,38,w/2,top-3,{c:'var(--ink)',w:2});if(i===2)b+=PTW.arrow(x2+w/2,38,x2+w/2,top-3,{c:'var(--ink)',w:2});if(ml)b+=PTW.arrow(w/2,38,w/2,top-3,{c:G,w:2});if(i===4)b+=PTW.arrow(w/2,top-3,w/2,38,{c:'var(--ink)',w:2});
    dr.innerHTML=PTW.svg(W,top+H+40,b,'step '+(i+1)+': '+LINE[i]+'. '+s)};
  const A=RD.anim({card:'mo-fig-a',ctl:'mo-ctl-a',n:6,ms:4800,label:'Step of registration',list:'mo-sx-a',draw});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw()});
})();
