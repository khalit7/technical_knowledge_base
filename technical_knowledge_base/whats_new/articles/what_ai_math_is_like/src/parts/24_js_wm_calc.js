// Section 5 and 6: what each faster method's exponent buys at a real size, every constant set to 1 (calculated, not measured).
// The same leading terms as src/recompute.py; src/check_page.mjs compares this widget's readouts with them.
(function(){
  const $=id=>document.getElementById(id),t=RD.t;if(!$('wm-calc'))return;
  const K=Math.pow(2,-182),LG3=Math.log2(3);
  const lgstar=x=>{let k=0;while(x>1){x=Math.log2(x);k++}return k};   // iterated log2 until <= 1
  // each method: name, year, log2 of its operation count for n = 2^s bits
  const MUL=[['Schoolbook','n²','',s=>2*s],['Karatsuba','n^1.585','1962',s=>LG3*s],
    ['Schönhage–Strassen','n lg n lg lg n','1971',s=>s+Math.log2(s)+Math.log2(Math.log2(s))],
    ['Fürer line','n lg n 4^lg* n','2007',s=>s+Math.log2(s)+2*(1+lgstar(s))],
    ['Harvey–van der Hoeven','n lg n','2019',s=>s+Math.log2(s)],
    ['OpenAI','n (lg n)^(1−2⁻¹⁸²)','2026',s=>s+(1-K)*Math.log2(s)],
    ['Floor under Weak ETH','n (lg n)^½','Nov 2026',s=>s+0.5*Math.log2(s)]];
  const ECC=[['Pollard rho','2^(b/2)','1978',b=>b/2],['Rumoured attack','2^(b/3)','rumoured',b=>b/3]];
  let mode='mul';
  // gain of row k over row k-1 as a readable factor; the OpenAI step is 1 + kappa ln(lg n), too close to 1 for doubles
  function gain(k,s,r){r=r===undefined?k-1:r;if(mode==='mul'&&k===5&&r===4)return '1 + '+(K*Math.log(s)).toExponential(1).replace('e-','×10^−');
    const rows=mode==='mul'?MUL:ECC,d=rows[r][3](s)-rows[k][3](s);
    if(Math.abs(d)<1e-9)return '1';const f=Math.pow(2,Math.abs(d));
    const txt=f<1e4?(f<10?f.toFixed(1):Math.round(f).toLocaleString('en-US')):'2^'+Math.abs(d).toFixed(1);return d>0?txt+' faster':txt+' slower'}
  window.WM_CALC={MUL,ECC,gain:(m,k,s,r)=>{const o=mode;mode=m;const g=gain(k,s,r);mode=o;return g},lgstar};
  function draw(){const el=$('wm-calc-svg');const w=Math.min(640,RD.width(el)),s=+$('wm-calc-s').value,rows=mode==='mul'?MUL:ECC;
    const vals=rows.map(r=>r[3](s)),vmax=Math.max(...vals),lw=w<470?118:150,bw=w-lw-60,rh=w<470?42:34;let o='',y=6;
    rows.forEach((r,k)=>{const v=vals[k],len=Math.max(2,bw*v/vmax),col=k===rows.length-1?'var(--c2)':(mode==='mul'&&k===5?'var(--c2)':'var(--c1)');
      o+=t(4,y+13,r[0],{fs:12,w:600})+t(4,y+28,r[1]+(r[2]?' · '+r[2]:''),{fs:11,fill:'var(--mute)'});
      o+='<rect x="'+lw+'" y="'+(y+4)+'" width="'+len.toFixed(1)+'" height="'+(rh-14)+'" rx="5" fill="'+col+'" fill-opacity=".35" stroke="'+col+'"/>';
      o+=t(lw+len+6,y+rh/2+2,'2^'+v.toFixed(v<100?2:1),{fs:12});y+=rh});
    el.innerHTML=RD.svg(w,y+4,o,'Bars of log2 operation count for each method at the chosen size');
    const out=$('wm-calc-out');
    if(mode==='mul'){const st=(k,v,d)=>RD.stat(k,v,d);
      out.innerHTML=st('Karatsuba over schoolbook',gain(1,s,0),'')+st('2019 over 1971',gain(4,s,2),'Harvey–van der Hoeven over Schönhage–Strassen')+st('Fürer line over 1971',gain(3,s,2),'4^lg* n = '+Math.pow(4,1+lgstar(s)).toLocaleString('en-US'))+st('OpenAI 2026 over 2019',gain(5,s,4),'the factor (lg n)^κ')+st('Floor over 2019',gain(6,s,4),'the most any log exponent could buy here')}
    else{const g=s/6;out.innerHTML=RD.stat('Pollard rho',('2^'+(s/2).toFixed(1)),'')+RD.stat('Rumoured attack','2^'+(s/3).toFixed(1),'')+RD.stat('Break-even overhead','2^'+g.toFixed(1),'≈ '+Number(Math.pow(2,g).toPrecision(2)).toExponential(1)+'; any constant below this still wins')}
    $('wm-calc-e').textContent=String(s);}
  function setMode(m){mode=m;const sl=$('wm-calc-s');
    if(m==='mul'){sl.min=10;sl.max=64;sl.value=30;$('wm-calc-l').innerHTML='Number size: 2<sup id="wm-calc-e">30</sup> bits';$('wm-calc-t').textContent='What each faster method buys at a real size, constants set to 1'}
    else{sl.min=128;sl.max=521;sl.value=256;$('wm-calc-l').innerHTML='Curve group size: <span id="wm-calc-e">256</span> bits';$('wm-calc-t').textContent='The rumoured attack would win by 2^(b/6): room for huge constants'}
    draw()}
  RD.seg($('wm-calc-m'),setMode);
  $('wm-calc-s').addEventListener('input',draw);
  RD.onRender(draw);RD.onResize(draw);draw();
})();
