// Lesson 7's figures. Data: window.L7D (22_js_l7_data.js, written by src/lesson7/make_l7_data.py). Curves use the world's LTWD.lossCurves.
(function(){
  if(!window.L7D||!window.LTWD||!window.RD)return;
  const D=window.L7D,$=id=>document.getElementById(id);
  const C=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)'];
  const pts=(bins,step)=>bins.map((y,i)=>[i*step+step/2,y]);
  const curve=(id,o)=>{const el=$(id);if(el)LTWD.draw(el,'lossCurves',o)};
  const W=el=>Math.max(260,Math.floor(el.clientWidth||320));
  const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x+'" y="'+y+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};

  function f1(){
    const b=D.wren.step;
    curve('l7-f1w',{runs:D.wren.none_seeds.map((s,i)=>({name:'run '+(i+1),points:pts(s,b),color:C[0],dash:i?'4 3':null})),
      xLabel:'place in the text',yLabel:'loss (nats)',vlines:[{x:256,label:'trained length 256'}],yRange:D.wren.yr});
    curve('l7-f1g',{runs:[{name:'the guest',points:pts(D.guest.none,D.guest.step),color:C[3]}],
      xLabel:'place in the text',yLabel:'loss (nats)',vlines:[{x:32768,label:'trained length 32,768'}],xFmt:v=>v>=1000?Math.round(v/1024)+'K':v});
  }
  function f2(){
    const r=D.cost.rows;
    curve('l7-f2',{runs:[{name:'weights',points:r.map(x=>[x.T,x.w/1e6]),color:C[1]},{name:'attention',points:r.map(x=>[x.T,x.a/1e6]),color:C[0]}],
      logX:true,logY:true,xLabel:'prompt length T (tokens)',yLabel:'MFLOPs per token',xFmt:v=>v>=1024?Math.round(v/1024)+'K':v});
  }
  function pairsFig(id,rules){
    const el=$(id);if(!el)return;const w=W(el),n=D.hand.pairs.length,narrow=w<480;
    const L=40,R=8,Tp=10,ph=170,H=Tp+ph+58,pw=w-L-R,gw=pw/n,bw=Math.max(2,(gw-4)/rules.length);
    const Y=v=>Tp+ph-ph*Math.log(v)/Math.log(8);
    let s='<svg class="l7-figsvg" width="'+w+'" height="'+H+'" viewBox="0 0 '+w+' '+H+'" role="img" aria-label="How much slower each pair turns under each rule">';
    D.hand.pairs.forEach((p,i)=>{if(!p.seen)s+='<rect x="'+(L+i*gw)+'" y="'+Tp+'" width="'+gw+'" height="'+ph+'" fill="var(--soft)"/>'});
    [1,2,4,8].forEach(v=>{s+='<line x1="'+L+'" x2="'+(L+pw)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+T(L-6,Y(v)+4,'x'+v,{a:'end',fs:11,fill:'var(--mute)'})});
    D.hand.pairs.forEach((p,i)=>{rules.forEach((r,k)=>{const v=Math.max(1,p[r[0]]),y=Y(v);s+='<rect x="'+(L+i*gw+2+k*bw)+'" y="'+Math.min(y,Tp+ph-1.5)+'" width="'+(bw-0.5)+'" height="'+Math.max(1.5,Tp+ph-y)+'" fill="'+r[2]+'"/>'});
      if(!narrow||i%3==0)s+=T(L+i*gw+gw/2,Tp+ph+14,String(i),{a:'middle',fs:11,fill:'var(--mute)'})});
    s+=T(L+pw/2,Tp+ph+30,'pair (fastest left)',{a:'middle',fs:11,fill:'var(--mute)'});
    let x=L;rules.forEach(r=>{s+='<rect x="'+x+'" y="'+(H-14)+'" width="10" height="10" fill="'+r[2]+'"/>'+T(x+14,H-5,r[1],{fs:12});x+=narrow?96:120});
    el.innerHTML=s+'</svg>';
  }
  const R3=[['linear8','interpolation',C[1]],['ntk8','NTK-aware',C[2]]];
  function f3p(){pairsFig('l7-f3p',R3);pairsFig('l7-f4p',R3.concat([['yarn8','YaRN',C[0]]]))}
  function f3w(){
    const b=D.wren.step,R=[['none','plain RoPE',C[3]],['linear8','interpolation x8',C[1]],['ntk8','NTK-aware x8',C[2]]];
    curve('l7-f3w',{runs:R.map(r=>({name:r[1],points:pts(D.wren.mean[r[0]],b),color:r[2]})),xLabel:'place in the text',yLabel:'loss (nats)',vlines:[{x:256,label:'256'}],yRange:D.wren.yr});
  }
  function f4(){
    const b=D.wren.step,R=[['cont_none','1,024: plain',C[3]],['cont_linear4','1,024: interp. x4',C[1]],['cont_yarn4','1,024: YaRN x4',C[0]],['cont256','control: 256',C[4]],['yarn8','YaRN x8, untrained',C[2]]];
    curve('l7-f4',{runs:R.map(r=>({name:r[1],points:pts(D.wren.mean[r[0]],b),color:r[2],dash:r[0]=='yarn8'?'4 3':null})),xLabel:'place in the text',yLabel:'loss (nats)',vlines:[{x:256,label:'256'},{x:1024,label:'1,024'}],yRange:D.wren.yr});
    const g=[['none','as released',C[3]],['linear2','interpolation x2',C[1]],['yarn2','YaRN x2',C[0]],['yarn4','YaRN x4',C[2]]];
    curve('l7-f4g',{runs:g.map(r=>({name:r[1],points:pts(D.guest[r[0]],D.guest.step),color:r[2]})),xLabel:'place in the text',yLabel:'loss (nats)',vlines:[{x:32768,label:'32,768'}],xFmt:v=>v>=1000?Math.round(v/1024)+'K':v});
  }
  function f5m(){
    const el=$('l7-f5m');if(!el)return;const w=W(el),n=12,gap=24,cs=Math.min(16,Math.floor((w-gap-30)/(2*n))),H=n*cs+40;
    let s='<svg class="l7-figsvg" width="'+w+'" height="'+H+'" viewBox="0 0 '+w+' '+H+'" role="img" aria-label="Full causal attention against a window of 4">';
    const x0=[Math.max(4,(w-2*n*cs-gap)/2)];x0.push(x0[0]+n*cs+gap);
    ['full: 78 cells','window 4: 42 cells'].forEach((t,k)=>{s+=T(x0[k]+n*cs/2,14,t,{a:'middle',fs:12,w:600});
      for(let i=0;i<n;i++)for(let j=0;j<n;j++){const on=j<=i&&(k==0||i-j<4),last=i==11;
        s+='<rect x="'+(x0[k]+j*cs)+'" y="'+(22+i*cs)+'" width="'+(cs-1)+'" height="'+(cs-1)+'" rx="2" fill="'+(on?(last?'var(--acc)':'var(--c1)'):'var(--soft)')+'"'+(on?' fill-opacity="'+(last?1:0.55)+'"':'')+'/>'}});
    s+=T(x0[0]-3,22+11*cs+cs-4,'11',{a:'end',fs:11,fill:'var(--mute)'});
    el.innerHTML=s+'</svg>';
  }
  function f5w(){
    const b=D.wren.step;
    curve('l7-f5w',{runs:[{name:'full attention',points:pts(D.wren.mean.none,b),color:C[3]},{name:'window 64',points:pts(D.wren.mean.win64,b),color:C[0]}],xLabel:'place in the text',yLabel:'loss (nats)',vlines:[{x:256,label:'256'}],yRange:D.wren.yr});
  }
  function f6(){
    if(!D.len)return;const R=[['one','one needle',C[0]],['four','four needles, ask one',C[3]]];
    curve('l7-f6',{runs:R.map(r=>({name:r[1],points:D.len[r[0]].map(p=>[p[0],p[1]]),color:r[2]})).concat([{name:'YaRN x2, four needles',points:D.len.four_yarn.map(p=>[p[0],p[1]]),color:C[2],dash:'4 3'}]),
      logX:true,xLabel:'prompt length (tokens)',yLabel:'right answers (%)',yRange:[0,100],vlines:[{x:32768,label:'32,768'}],xFmt:v=>v>=1024?Math.round(v/1024)+'K':v});
  }
  function f7(){
    const el=$('l7-f7');if(!el||!D.heads)return;const h=D.heads,w=W(el),narrow=w<480;
    const rows=[['nothing off',[h.none]],['top 10 off',[h.top10]],['10 random off',h.rand10],['top 20 off',[h.top20]],['20 random off',h.rand20]];
    const L=narrow?96:118,R=62,rh=30,H=rows.length*rh+40,pw=w-L-R,X=v=>L+pw*v/h.n;
    let s='<svg class="l7-figsvg" width="'+w+'" height="'+H+'" viewBox="0 0 '+w+' '+H+'" role="img" aria-label="Right answers with heads switched off">';
    [0,0.25,0.5,0.75,1].forEach(f=>{s+='<line x1="'+X(f*h.n)+'" x2="'+X(f*h.n)+'" y1="6" y2="'+(rows.length*rh+6)+'" stroke="var(--line)"/>'+T(X(f*h.n),rows.length*rh+20,Math.round(f*h.n),{a:'middle',fs:11,fill:'var(--mute)'})});
    rows.forEach((r,i)=>{const y=8+i*rh,v=r[1].slice().sort((a,b)=>a-b),med=v[Math.floor((v.length-1)/2)],top=r[0].startsWith('top');
      s+=T(L-8,y+16,r[0],{a:'end',fs:12,w:top?600:400});
      if(v.length>1){s+='<rect x="'+X(v[0])+'" y="'+(y+3)+'" width="'+Math.max(1,X(v[v.length-1])-X(v[0]))+'" height="'+(rh-10)+'" fill="var(--c2)" fill-opacity=".3"/>';v.forEach(x=>{s+='<line x1="'+X(x)+'" x2="'+X(x)+'" y1="'+(y+3)+'" y2="'+(y+rh-7)+'" stroke="var(--c2)"/>'})}
      else s+='<rect x="'+L+'" y="'+(y+3)+'" width="'+(X(med)-L)+'" height="'+(rh-10)+'" fill="'+(top?'var(--acc)':'var(--c1)')+'"/>';
      s+=T(Math.min(X(v[v.length-1])+4,w-R+4),y+17,v.length>1?v[0]+' to '+v[v.length-1]:String(med),{fs:11})});
    s+=T(L+pw/2,H-4,'right answers, of '+h.n+' prompts',{a:'middle',fs:11,fill:'var(--mute)'});
    el.innerHTML=s+'</svg>';
  }
  const all=()=>{[f1,f2,f3p,f3w,f4,f5m,f5w,f6,f7].forEach(f=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}})};
  RD.onRender(all,'t-read');RD.onResize(all,'t-read');all();
})();
