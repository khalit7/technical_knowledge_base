// "Will it fit?": the peak of one float32 step of the course's GPT. The same sums stand in lesson13/calc.py, which checks them against the measured grid.
(function(){
  const el=document.getElementById('lab-ctl');if(!el||!window.PTW)return;const $=id=>document.getElementById(id),T=PTW.text;
  const S={B:8,T:64,d:256,L:4,V:43,ck:false},O={B:[1,2,4,8,16,32,64,128],T:[64,128,256,512,1024,2048],d:[256,512,768,1024,2048],L:[4,8,12,24,48],V:[43,50257]},N={B:'windows',T:'places',d:'width',L:'blocks',V:'vocabulary'};
  const calc=s=>{const {B,T,d,L,V}=s,H=d/64,BT=B*T,P=V*d+T*d+L*(12*d*d+13*d)+2*d,W=33554432/4,blk=BT*(16*d+4+H),inp=s.ck?BT*d:blk,made=s.ck?blk-BT*d:0,way=5*BT*d,sc=BT*V,sb=12*d*d+13*d,tail=2*BT*d+BT*V;
    const m=[['the beginning of backward, at the scores',0,L*inp+tail,2*BT*V,0],['the beginning of backward, in the last block',V*d+4*d*d,L*inp+made,way,W],['the end of backward, in the first block',V*d+(L-1)*sb+4*d*d,inp+made,way,W],['the end of backward',P,0,BT*d,W],['the update',P,0,P,0]];
    return {P:4*P,m:m.map(q=>({n:q[0],p:[3*P,q[1],q[2],q[3]+sc,q[4]].map(v=>4*v)}))}};
  const big=v=>v>=1e9?(v/1e9).toFixed(v>=1e10?1:2)+' GB':(v/1e6).toFixed(1)+' MB';
  el.innerHTML=Object.keys(O).map(k=>'<label>'+N[k]+' <select id="lab-'+k+'">'+O[k].map(v=>'<option value="'+v+'"'+(v===S[k]?' selected':'')+'>'+v.toLocaleString('en-US')+'</option>').join('')+'</select></label>').join(' ')+' <label><input type="checkbox" id="lab-ck"> checkpointing</label>';
  function draw(){const r=calc(S),W=Math.min(660,RD.width($('lab-fig'))),K=[['var(--c1)','floor'],['var(--c2)','slopes'],['var(--c4)','kept or made again'],['var(--c5)','on their way'],['var(--mute)','place to work']],sum=m=>m.p.reduce((a,b)=>a+b,0),top=r.m.reduce((a,b)=>sum(b)>sum(a)?b:a),mx=sum(top);
    let y=24,b=T(2,16,'peak: about '+big(mx)+'; the model alone '+big(r.P),{fs:15,w:700});r.m.forEach(m=>{y+=17;b+=T(2,y,m.n+': '+big(sum(m)),{fs:13,w:m===top?700:400});y+=6;let x=3;m.p.forEach((v,i)=>{const w=v/mx*(W-6);if(w>.3)b+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+w.toFixed(1)+'" height="18" fill="color-mix(in srgb,'+K[i][0]+' 36%,var(--card))" stroke="'+K[i][0]+'"/>';x+=w});y+=25});
    let lx=2;y+=4;K.forEach(([c,s])=>{const w=PTW.textWidth(s,12.5)*1.06+30;if(lx+w>W){lx=2;y+=19}b+='<rect x="'+(lx+.5)+'" y="'+(y+1)+'" width="12" height="12" rx="2" fill="color-mix(in srgb,'+c+' 36%,var(--card))" stroke="'+c+'"/>'+T(lx+18,y+12,s,{fs:12.5});lx+=w});
    $('lab-fig').innerHTML=PTW.svg(W,y+20,b,'peak about '+big(mx)+' at '+top.n);
    $('lab-why').innerHTML='<b>Now:</b> the highest moment is '+top.n+'. '+(top===r.m[4]?'Only fewer parameters, a leaner optimiser or <code>fused=True</code> make it lower.':top===r.m[0]?'The scores of the large vocabulary fill it. A loss in chunks helps (Advanced, A2), or fewer windows.':top===r.m[1]?(S.ck?'Checkpointing is on; fewer windows at a time make it lower still.':'Checkpointing or fewer windows at a time make it lower.'):'The slopes are nearly all there. Fewer windows or checkpointing help only a little.')}
  Object.keys(O).forEach(k=>$('lab-'+k).addEventListener('change',e=>{S[k]=+e.target.value;draw()}));$('lab-ck').addEventListener('change',e=>{S.ck=e.target.checked;draw()});
  window.FMcalc=s=>{const r=calc(s);return Math.max(...r.m.map(m=>m.p.reduce((a,b)=>a+b,0)))/1e6};draw();RD.onRender(draw);RD.onResize(draw);
})();
