// The figures of lesson 21, 2D, with the course's shared drawings (PTW). Recorded data is filled in by lesson21/build_data.py; numbers written here are checked by lesson21/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',X='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('ow-strip').innerHTML=PTW.strip({lesson:21});$('ow-place').textContent=PTW.place(21);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="7" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.3)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const path=(p,c,w,d)=>'<path d="M'+p.map(q=>r1(q[0])+' '+r1(q[1])).join('L')+'" fill="none" stroke="'+c+'" stroke-width="'+w+'"'+(d?' stroke-dasharray="6 5"':'')+'/>';
  const stat=[],fig=(id,f,max)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(max||640,RD.width(el)))})};
  const box=(x,y,w,a,b,c,o)=>rect(x,y,w,50,c?mix(c,14):'var(--card)',c||'var(--dim)',o)+T(x+w/2,y+20,a,{fs:12.5,a:'middle',fill:M})+T(x+w/2,y+40,b,{fs:15,w:700,a:'middle'});

  // section 2: forward and back for 3 and 5
  fig('ow-f-func',W=>{const cw=(W-14)/2,ys=[2,96,190];let b='';
    [[3,9,10,6,60],[5,25,4,10,40]].forEach(([x,y,g,s,r],k)=>{const l=k*(cw+14)+2,w=cw-4,a=l+w*.24,c=l+w*.68;
      b+=box(l,ys[0],w,'x','= '+x,B)+box(l,ys[1],w,'result','= '+y,B)+box(l,ys[2],w,'part of the loss',g+' × '+y+' = '+g*y);
      b+=PTW.arrow(a,53,a,94,{c:B,w:2})+PTW.arrow(a,147,a,188,{c:B,w:2})+PTW.arrow(c,188,c,147,{c:O,w:2.4})+PTW.arrow(c,94,c,53,{c:O,w:2.4});
      b+=T(a+8,79,'square',{fs:12,fill:B})+T(a+8,173,'× '+g,{fs:12,fill:B})+T(c+9,79,''+r,{fs:15,w:700,fill:O})+T(c+9,173,''+g,{fs:15,w:700,fill:O});
      b+=T(l+w/2,262,'back: '+g+' × '+s+' = '+r,{fs:13.5,a:'middle',w:700,fill:O})});
    return RD.svg(W,272,b,'Forward: 3 becomes 9, 5 becomes 25. Back: 10 arrives and 60 leaves, 4 arrives and 40 leaves')});

  // section 3: the parabola at 3
  fig('ow-f-slope',W=>{const H=300,L=30,x=v=>L+(v-1.8)/2.6*(W-L-12),y=v=>H-40-(v-2)/16*(H-56);let b='';
    [4,8,12,16].forEach(v=>{b+='<line x1="'+L+'" x2="'+(W-8)+'" y1="'+r1(y(v))+'" y2="'+r1(y(v))+'" stroke="var(--line)"/>'+T(L-6,y(v)+4,v,{fs:12,a:'end',fill:M})});[2,3,4].forEach(v=>{b+=T(x(v),H-22,v,{fs:12,a:'middle',fill:M})});
    const P=[];for(let v=1.8;v<=4.21;v+=.05)P.push([x(v),y(v*v)]);
    b+=path([[x(2),y(6)],[x(4.2),y(12.6)]],O,2.4,1)+path([[x(2),y(3)],[x(4.2),y(16.2)]],G,2.4)+path(P,B,3)+'<circle cx="'+r1(x(3))+'" cy="'+r1(y(9))+'" r="6" fill="'+I+'"/>';
    b+='<g class="hl">'+T(x(3)-10,y(9)-12,'3 becomes 9',{fs:13,w:700,a:'end'})+T(x(3.62),y(9.4),'claimed: slope 3',{fs:13,w:700,fill:O,a:'middle'})+T(x(3.72),y(14.6),'true: slope 6',{fs:13,w:700,fill:G,a:'end'})+'</g>'+T((L+W)/2,H-4,'the input x',{fs:12.5,a:'middle',fill:M})+T(L+2,12,'x · x',{fs:12.5,fill:M});
    return RD.svg(W,H,b,'The curve of x times x; at 3 the true line has slope 6, the wrong rule claims slope 3')});

  // section 3: the two trainings
  const DOT=@@DOTS@@;
  fig('ow-f-cmp',W=>{const H=300,L=36,y=v=>H-46-(v-1.6)/.9*(H-66),gw=(W-L)/2;let b='';
    [1.6,1.8,2,2.2,2.4].forEach(v=>{b+='<line x1="'+L+'" x2="'+(W-4)+'" y1="'+r1(y(v))+'" y2="'+r1(y(v))+'" stroke="var(--line)"/>'+T(L-6,y(v)+4,v.toFixed(1),{fs:12,a:'end',fill:M})});
    DOT.forEach((d,k)=>{const cx=L+gw*(k>>1)+gw*(k%2?.7:.3),c=k%2?O:G,m=d.reduce((a,q)=>a+q,0)/4;b+=d.map((v,i)=>'<circle cx="'+r1(cx+(i-1.5)*11)+'" cy="'+r1(y(v))+'" r="5" fill="'+c+'" fill-opacity=".75"/>').join('')+T(cx,y(Math.max(...d))-12,(W<430?'':'mean ')+m.toFixed(2),{fs:12.5,w:700,a:'middle',fill:c})+T(cx,H-28,k%2?'half slopes':'right rule',{fs:12.5,a:'middle',fill:M})});
    b+=['in the bend','in the norm'].map((s,k)=>T(L+gw*(k+.5),H-8,s,{fs:13.5,w:700,a:'middle'})).join('')+T(L,12,'loss on unseen text',{fs:12.5,fill:M});
    return RD.svg(W,H,b,'Loss after 600 steps. In the bend: about 1.76 with the right rule and 1.78 with half slopes. In the norm: about 1.89 and 2.37')});

  // sections 4 and 7: a row of slots
  const row=(W,y,name,S)=>{const n=S.length,g=6,w=(W-4-g*(n-1))/n;let b=T(2,y+13,name,{fs:13,w:700});S.forEach(([k,s,c,on],i)=>{const x=2+i*(w+g);b+='<g class="'+(on?'rd-new':'')+'">'+rect(x,y+22,w,62,c?mix(c,on?28:14):'var(--card)',c||'var(--dim)',{sw:on?3:1.4,d:!c})+T(x+w/2,y+42,k,{fs:n>3&&W<430?11:12.5,w:700,a:'middle'})+T(x+w/2,y+66,s,{fs:12.5,a:'middle',fill:c?I:M})+'</g>'});return b};
  fig('ow-f-row',W=>{const D=[['CPU','x * x',B],['CUDA','x * x',B],['SparseCPU','x * x',B]];
    return RD.svg(W,208,row(W,2,'custom_op only',[['AutogradCPU','error',O]].concat(D))+row(W,114,'and register_autograd',[['AutogradCPU','rule',G,true]].concat(D)),'The row of shop::square. Before: a guard at AutogradCPU, the kernel at CPU, CUDA and SparseCPU. After: the rule at AutogradCPU')});

  // section 5: shapes through the feed-forward part
  fig('ow-f-shapes',W=>{const cw=(W-16)/2,N=['fc','relu','shop::square','proj'];let b='';
    [0,1].forEach(q=>{const l=2+q*(cw+14),w=cw-2,S=q?['(8, 64, 1024)','(8, 64, 1024)','(8, 64, 1024)','(8, 64, 256)']:['(8, 64, 1024)','(8, 64, 1024)','?','not reached'];
      b+=T(l+w/2,15,q?'with a fake kernel':'without',{fs:13,w:700,a:'middle',fill:q?G:X})+T(l+w/2,38,'(8, 64, 256)',{fs:12.5,a:'middle',fill:M});
      N.forEach((n,k)=>{const y=62+k*70,bad=!q&&k===2,off=!q&&k===3,c=bad?X:q&&k===2?G:off?null:B;
        if(!off)b+=PTW.arrow(l+w/2,y-20,l+w/2,y-3,{c:M,w:1.6});b+=box(l,y,w,n,S[k],c,{d:off,sw:bad||(q&&k===2)?2.6:1.3})});});
    return RD.svg(W,326,b,'Without a fake kernel the shapes stop at shop::square; with it they go on to (8, 64, 256)')});

  // section 6: who finds what (recorded)
  const GR=@@JSON grid@@,NM=[['complete','complete'],['no fake kernel','no fake kernel'],['fake kernel with a wrong shape','fake kernel: wrong shape'],['writes and does not say so','hidden write'],['no rule','no rule'],['half slope','half slopes'],['rule returns None','rule returns None']],TS=['test_schema','test_autograd_registration','test_faketensor','test_aot_dispatch_dynamic','gradcheck'],HD=['schema','auto-grad','fake','com-piled','grad-check'];
  $('ow-f-grid').innerHTML='<table class="ow-gr"><thead><tr><th></th><th colspan="4">opcheck</th><th class="g">slope</th></tr><tr><th>version</th>'+HD.map((h,i)=>'<th'+(i===4?' class="g"':'')+'>'+h.replace('-','&shy;')+'</th>').join('')+'</tr></thead><tbody>'+NM.map(([k,n],i)=>'<tr'+(i>4?' class="hi"':'')+'><td>'+n+'</td>'+TS.map((t,j)=>{const ok=GR[k][t]==='SUCCESS';return '<td class="'+(ok?'y':'n')+(j===4?' g':'')+'" title="'+(ok?'passed':'found something')+'">'+(ok?'✓':'✗')+'</td>'}).join('')+'</tr>').join('')+'</tbody></table>';

  // section 7: the row of cpp::square fills up; pieces and lost slopes as counted
  const drA=$('ow-dr-a'),NAME=['called directly, past the row','the kernel only','and the fake kernel','and the rule'],PC=[4,4,1,1],LOST=[16,16,16,0];
  const stepA=i=>{const W=Math.min(640,RD.width(drA)),none=['none',null];let b;
    if(!i)b=T(2,15,NAME[0],{fs:13,w:700})+rect(2,24,W-4,62,'none','var(--dim)',{d:1})+T(W/2,60,'the dispatcher is not asked',{fs:13,a:'middle',fill:M});
    else b=row(W,2,'cpp::square, '+NAME[i],[['AutogradCPU',i>2?'your rule':'stand-in',i>2?G:null,i===3],['CPU','your C++',B,i===1],['Meta',i>1?'your fake':'stand-in',i>1?G:null,i===2]]);
    b+=T(2,116,'different pieces for the compiler: '+PC[i],{fs:13.5,w:700,fill:PC[i]>1?X:G});const g=8,pw=(W-4-g*(PC[i]-1))/PC[i];for(let k=0;k<PC[i];k++)b+=rect(2+k*(pw+g),126,pw,26,mix(PC[i]>1?X:G,22),PC[i]>1?X:G);
    b+=T(2,184,'tensors without a slope: '+LOST[i]+' of 52',{fs:13.5,w:700,fill:LOST[i]?X:G});const c=(W-4)/26;for(let k=0;k<52;k++)b+='<rect x="'+r1(2+(k%26)*c)+'" y="'+(194+(k>25?1:0)*20)+'" width="'+r1(c-3)+'" height="15" rx="3" fill="'+(k<LOST[i]?X:mix(G,45))+'"/>';
    drA.innerHTML=RD.svg(W,236,b,NAME[i]+': '+PC[i]+' pieces, '+LOST[i]+' of 52 tensors without a slope')};
  const A=RD.anim({card:'ow-fig-a',ctl:'ow-ctl-a',n:4,ms:6000,label:'What is registered',list:'ow-sx-a',draw:stepA});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw()});
})();
