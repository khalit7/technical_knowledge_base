// ---- Reading figures: the toys (sections 1 to 5). Data: window.IT3D (22_js_it3_data.js, written by src/l3/make_l3_data.py). ----
(function(){
  if(!window.RD||!window.IT3D)return;
  const D=IT3D,t=RD.t;
  const wOf=el=>Math.max(290,Math.min(640,RD.width(el)-8));
  const draws=[];const reg=f=>draws.push(f);
  const ACC='var(--acc)',MUTE='var(--mute)',LINE='var(--line)',INK='var(--ink)';
  const f2=x=>x.toFixed(2);
  function frame(el,ttl,W,H,body,lab,after){el.innerHTML='<p class="it3-ttl">'+ttl+'</p>'+RD.svg(W,H,body,lab)+(after||'')}

  // 1. the model, then the 20 arrow lengths: linear against ReLU, dense, seed 0
  const e1=document.getElementById('it3-f1');
  if(e1&&D.f1)reg(()=>{
    const W=wOf(e1),small=W<460;let s='';
    // the model as boxes
    const bx=(x,y,w,h,lab,sub)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="7" fill="var(--soft)" stroke="'+LINE+'"/>'+t(x+w/2,y+h/2+(sub?-3:4),lab,{a:'middle',fs:12.5,w:600})+(sub?t(x+w/2,y+h/2+13,sub,{a:'middle',fs:11,fill:MUTE}):'');
    const ar=(x1,x2,y,lab)=>'<line x1="'+x1+'" x2="'+(x2-5)+'" y1="'+y+'" y2="'+y+'" stroke="'+MUTE+'" stroke-width="1.5"/><path d="M'+(x2-6)+','+(y-4)+' L'+x2+','+y+' L'+(x2-6)+','+(y+4)+'z" fill="'+MUTE+'"/>'+(lab?t((x1+x2)/2,y-6,lab,{a:'middle',fs:11,fill:MUTE}):'');
    const bw=small?(W-40)/3.6:(W-60)/4,y0=8,hh=40;
    const xs=[4,4+bw*1.3,4+bw*2.6];
    s+=bx(xs[0],y0,bw,hh,'x','20 features')+ar(xs[0]+bw,xs[1],y0+hh/2,'W')+bx(xs[1],y0,bw,hh,'h = W x','5 numbers')+ar(xs[1]+bw,xs[2],y0+hh/2,'W\u1d40, +b')+bx(xs[2],y0,Math.min(bw,W-xs[2]-4),hh,'x\u2032 = ReLU(\u2026)','20 outputs');
    // bars
    const top=80,rowH=92,x0=34,bwid=(W-x0-8)/20;
    [['linear model (no ReLU)',D.f1.lin],['ReLU output model',D.f1.relu]].forEach(([name,v],r)=>{
      const yb=top+r*rowH+70;
      s+=t(x0,top+r*rowH+10,name+', seed 0',{fs:12,w:600});
      s+='<line x1="'+x0+'" x2="'+(W-6)+'" y1="'+yb+'" y2="'+yb+'" stroke="'+LINE+'"/>';
      s+='<line x1="'+x0+'" x2="'+(W-6)+'" y1="'+(yb-0.5*50)+'" y2="'+(yb-0.5*50)+'" stroke="'+MUTE+'" stroke-dasharray="3 3"/>'+t(x0-4,yb-0.5*50+4,'0.5',{a:'end',fs:11,fill:MUTE})+t(x0-4,yb+4,'0',{a:'end',fs:11,fill:MUTE});
      v.forEach((L,i)=>{const h=Math.min(1.25,L)*50,x=x0+i*bwid+1.5;s+='<rect x="'+x+'" y="'+(yb-h)+'" width="'+Math.max(2,bwid-3)+'" height="'+h+'" fill="'+(L>0.5?ACC:MUTE)+'" opacity="'+(L>0.5?1:.5)+'"/>';
        if(!small||i%2===0)s+=t(x+bwid/2-1.5,yb+13,String(i),{a:'middle',fs:11,fill:MUTE})});
    });
    s+=t(x0,top+2*rowH+24,'feature i (importance 0.7^i: most important on the left)',{fs:11.5,fill:MUTE});
    frame(e1,'Every feature present: both models keep the same 5',W,top+2*rowH+32,s,'arrow length of each of 20 features, linear and ReLU models',
      '<p class="it3-cap">Bar height: the length of feature i\'s arrow W<sub>i</sub> (kept when above 0.5, dashed line). Linear: '+D.f1.lin.slice(0,6).map(f2).join(', ')+' ... ; ReLU: '+D.f1.relu.slice(0,6).map(f2).join(', ')+' ... (features 0 to 5). Features 0 to 4 kept in both, in all five seeds.</p>');
  });

  // 2. the 5-in-2 toy as sparsity rises: an animation over the 7 trained toys, seed 0
  const e2=document.getElementById('it3-f2svg');
  if(e2&&D.f2){
    const caps=D.f2.S.map((S,i)=>'S = '+S+': '+D.f2.kept[i]+' of 5 features kept (arrow longer than 0.5)');
    const col=['#4e79a7','#f28e2b','#59a14f','#b07aa1','#e15759'];
    const draw=i=>{const W=wOf(e2),H=Math.min(300,W*0.72),cx=W/2,cy=H/2,R=Math.min(W,H)/2-26,sc=R/1.25;
      let s='<circle cx="'+cx+'" cy="'+cy+'" r="'+(sc*0.5)+'" fill="none" stroke="'+LINE+'" stroke-dasharray="3 3"/><circle cx="'+cx+'" cy="'+cy+'" r="'+sc+'" fill="none" stroke="'+LINE+'"/>';
      s+=t(cx+sc*0.5+3,cy-3,'0.5',{fs:11,fill:MUTE})+t(cx+sc+3,cy-3,'1',{fs:11,fill:MUTE});
      s+='<line x1="'+(cx-R-10)+'" x2="'+(cx+R+10)+'" y1="'+cy+'" y2="'+cy+'" stroke="'+LINE+'"/><line y1="'+(cy-R-10)+'" y2="'+(cy+R+10)+'" x1="'+cx+'" x2="'+cx+'" stroke="'+LINE+'"/>';
      const Wm=D.f2.W[i];
      for(let f=0;f<5;f++){const x=Wm[0][f],y=Wm[1][f],L=Math.hypot(x,y),ex=cx+x*sc,ey=cy-y*sc,k=L>0.5;
        s+='<g class="rd-new"><line x1="'+cx+'" y1="'+cy+'" x2="'+ex+'" y2="'+ey+'" stroke="'+col[f]+'" stroke-width="'+(k?3:1.5)+'" opacity="'+(k?1:.45)+'"/><circle cx="'+ex+'" cy="'+ey+'" r="'+(k?5:3)+'" fill="'+col[f]+'" opacity="'+(k?1:.45)+'"/>';
        const lx=cx+x*sc*(L>0.2?1:0)+(x>=0?8:-8)*(L>0.2?1:0),ly=cy-y*sc+(y>=0?-6:14);
        s+=t(lx,ly,'f'+f,{a:x>=0?'start':'end',fs:12,fill:col[f],w:600})+'</g>';}
      s+=t(8,18,'S = '+D.f2.S[i],{fs:13,w:700})+t(8,34,D.f2.kept[i]+' kept',{fs:12,fill:MUTE});
      e2.innerHTML=RD.svg(W,H,s,'five feature arrows in the plane of two hidden numbers, S = '+D.f2.S[i]);
      document.getElementById('it3-f2cap').textContent=caps[i];};
    const A=RD.anim({card:'it3-f2',ctl:'it3-f2ctl',n:D.f2.S.length,draw,list:'it3-sx2',label:'Sparsity step',ms:4200});
    RD.onResize(()=>A.redraw());
  }

  // 3. dimensions per feature against how often a feature is present, 200 into 20
  const e3=document.getElementById('it3-f3');
  if(e3&&D.f3)reg(()=>{
    const W=wOf(e3),H=290,x0=44,x1=W-10,y0=240,y1=22,p=D.f3.p,lg=v=>Math.log10(v);
    const X=v=>x0+(lg(v)-(-3))/3*(x1-x0),Y=v=>y0-(v/1.1)*(y0-y1);
    let s='';
    [0,0.25,0.5,0.75,1].forEach(v=>{s+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="'+LINE+'"/>'+t(x0-5,Y(v)+4,String(v),{a:'end',fs:11,fill:MUTE})});
    [0.001,0.01,0.1,1].forEach(v=>{s+=t(X(v),y0+15,String(v),{a:'middle',fs:11,fill:MUTE})});
    s+=t((x0+x1)/2,y0+32,'1 \u2212 S: how often a feature is present (log scale)',{a:'middle',fs:11.5,fill:MUTE});
    // plateau band and labels
    s+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(0.5)+'" y2="'+Y(0.5)+'" stroke="'+ACC+'" stroke-dasharray="4 3" opacity=".6"/>';
    let band='',line='';
    p.forEach((v,i)=>{band+=(i?'L':'M')+X(v)+','+Y(D.f3.max[i])});for(let i=p.length-1;i>=0;i--)band+='L'+X(p[i])+','+Y(D.f3.min[i]);
    p.forEach((v,i)=>{line+=(i?'L':'M')+X(v)+','+Y(D.f3.mean[i])});
    s+='<path d="'+band+'z" fill="'+ACC+'" opacity=".18"/><path d="'+line+'" fill="none" stroke="'+ACC+'" stroke-width="2.2"/>';
    p.forEach((v,i)=>{s+='<circle cx="'+X(v)+'" cy="'+Y(D.f3.mean[i])+'" r="2.6" fill="'+ACC+'"/>'});
    const pi=D.f3.plat;s+=t(X(p[pi[pi.length-1]])-4,Y(0.5)-10,'plateau at \u00bd: antipodal pairs',{a:'end',fs:11.5,fill:INK});
    s+=t(x1-2,Y(1)-8,'dense: 1',{a:'end',fs:11.5,fill:INK});
    s+=t(X(0.001)+4,Y(D.f3.mean[D.f3.mean.length-1])-10,'all 200 kept: '+D.f3.minv,{fs:11.5,fill:INK});
    s+=t(x0,12,'D* = m / ||W||\u00b2 (dimensions per feature)',{fs:11.5,fill:MUTE});
    frame(e3,'Dimensions per feature fall as features get rarer, pausing at one half',W,H,s,'dimensions per feature against feature frequency',
      '<p class="it3-cap">200 features into 20 numbers, equal importance, 30 sparsities. Line: mean of 5 seeds; band: lowest to highest seed (at most '+D.f3.spread+' apart). Plateau: '+D.f3.platv+' for 1 \u2212 S of '+D.f3.plath+' to '+D.f3.platl+'.</p>');
  });

  // 4. W^T W: dense against S = 0.99, 20 into 5, seed 0
  const e4=document.getElementById('it3-f4');
  if(e4&&D.f4){
    let mode='0.99';
    const draw=()=>{const W=wOf(e4),n=20,cell=Math.floor(Math.min((W-60)/n,17)),x0=30,y0=40;let s='';
      const G=D.f4[mode];
      s+=t(x0,14,'column j',{fs:11,fill:MUTE})+t(4,y0-6,'row i',{fs:11,fill:MUTE});
      for(let i=0;i<n;i++){if(i%2===0){s+=t(x0+i*cell+cell/2,y0-6,String(i),{a:'middle',fs:10.5,fill:MUTE});s+=t(x0-4,y0+i*cell+cell/2+4,String(i),{a:'end',fs:10.5,fill:MUTE})}
        for(let j=0;j<n;j++){const v=G[i][j],a=Math.min(1,Math.abs(v)/1.1);
          s+='<rect x="'+(x0+j*cell)+'" y="'+(y0+i*cell)+'" width="'+(cell-1)+'" height="'+(cell-1)+'" fill="'+(v>=0?'#c2703a':'#4e79a7')+'" fill-opacity="'+(a<0.02?0:a.toFixed(3))+'" stroke="'+LINE+'" stroke-width=".4"/>';}}
      const yl=y0+n*cell+16;
      s+='<rect x="'+x0+'" y="'+(yl-9)+'" width="12" height="12" fill="#c2703a"/>'+t(x0+16,yl+1,'positive: reading i picks up j',{fs:11.5})+'<rect x="'+x0+'" y="'+(yl+9)+'" width="12" height="12" fill="#4e79a7"/>'+t(x0+16,yl+19,'negative: cut by the ReLU when only j is present',{fs:11.5});
      e4.querySelector('.it3-hm').innerHTML=RD.svg(W,yl+28,s,'the matrix W transpose W for the 20-into-5 toy');
      const k=D.f4.kept[mode];e4.querySelector('.it3-cap').innerHTML=(mode==='0'?'Every feature present: ':'S = 0.99: ')+k+' features kept. Each cell is W<sub>i</sub> \u00b7 W<sub>j</sub>; colour strength up to 1.1 in size. Diagonal: squared arrow lengths. '+(mode==='0'?'Off the diagonal: all within 0.01 of 0.':'Feature 0 and feature '+D.f4.neg+': '+D.f4.negov+'; features '+D.f4.pos+' and '+D.f4.fz+': '+D.f4.fzov+'.');};
    e4.innerHTML='<p class="it3-ttl">Sharing shows up off the diagonal of W\u1d40W</p><div class="it3-seg" role="group" aria-label="Which toy"><button data-m="0">every feature present</button><button data-m="0.99" class="on">S = 0.99</button></div><div class="it3-hm"></div><p class="it3-cap"></p>';
    RD.seg(e4.querySelector('.it3-seg'),m=>{mode=m;draw()});reg(draw);
  }

  // 5. phase diagram: 2 features into 1, importance of feature 2 against sparsity, best of 5 seeds
  const e5=document.getElementById('it3-f5');
  if(e5&&D.f5)reg(()=>{
    const W=wOf(e5),x0=52,yT=26,cw=Math.floor((W-x0-10)/15),ch=Math.min(18,cw),H=yT+15*ch+64;let s='';
    const colr={'0':'#4e79a7','1':'#59a14f','2':'#c2703a','3':'#b07aa1','-1':'var(--soft)'};
    for(let r=0;r<15;r++)for(let j=0;j<15;j++){const c=r*15+j,g=D.f5.reg[c],a=D.f5.agree[c],yy=yT+(14-r)*ch;
      s+='<rect x="'+(x0+j*cw)+'" y="'+yy+'" width="'+(cw-1)+'" height="'+(ch-1)+'" fill="'+colr[String(g)]+'"/>';
      if(a!==1)s+='<circle cx="'+(x0+j*cw+(cw-1)/2)+'" cy="'+(yy+(ch-1)/2)+'" r="'+Math.max(1.6,Math.min(cw,ch)/6)+'" fill="#fff" stroke="#222" stroke-width=".6"/>';}
    [0,7,14].forEach(r=>{s+=t(x0-4,yT+(14-r)*ch+ch/2+4,String(D.f5.rel[r]),{a:'end',fs:11,fill:MUTE})});
    [0,5,10,14].forEach(j=>{s+=t(x0+j*cw+cw/2,yT+15*ch+13,String(D.f5.S[j]),{a:'middle',fs:10.5,fill:MUTE})});
    s+=t(x0,yT+15*ch+28,'sparsity S of both features \u2192',{fs:11.5,fill:MUTE});
    s+=t(4,14,'importance of feature 1 (feature 0: 1), log scale \u2191',{fs:11.5,fill:MUTE});
    const lg=[['0','feature 0 only'],['1','feature 1 only'],['2','both, opposite (superposition)'],['3','both, same way']];
    let lx=x0,ly=yT+15*ch+46;lg.forEach(([k,n])=>{const w=n.length*6.3+24;if(lx+w>W){lx=x0;ly+=16}s+='<rect x="'+lx+'" y="'+(ly-9)+'" width="11" height="11" fill="'+colr[k]+'"/>'+t(lx+15,ly+1,n,{fs:11.5});lx+=w});
    frame(e5,'Rarer features get stored together; less important ones need to be rarer first',W,ly+10,s,'phase diagram of the 2-into-1 toy',
      '<p class="it3-cap">Each cell: one importance of feature 1 (rows, 0.1 to 10) and one sparsity (columns, 0 to 0.999), coloured by what the lowest-loss of 5 seeds stores. Cells with a dot: not all 5 seeds store the same ('+D.f5.dis+' of 225).</p>');
  });

  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
})();
