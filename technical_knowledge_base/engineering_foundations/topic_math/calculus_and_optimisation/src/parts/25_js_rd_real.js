// ---- The real runs: the edge of stability (Reading, section 9) ----
(function(){
  const $=id=>document.getElementById(id),T=CO.T,D=CO.D;
  const reg=f=>{RD.onRender(f);RD.onResize(f);try{f()}catch(e){window.__jsErr&&__jsErr(e.message)}},regA=f=>{RD.onAdv(f);RD.onAdvResize(f);try{f()}catch(e){window.__jsErr&&__jsErr(e.message)}};

  // edge of stability
  const ET=['0.02','0.05','0.1','0.2','0.3'],EC=['var(--c6)','var(--c3)','var(--c5)','var(--c2)','var(--c4)'];let sel='0.2';
  const seg=$('rd-eos-seg');seg.innerHTML=ET.map((e,k)=>'<button data-m="'+e+'"'+(e===sel?' class="on"':'')+' style="border-left:5px solid '+EC[k]+'">step '+e+'</button>').join('');
  function eos(){const el=$('rd-eos-svg');if(!el)return;const W=Math.min(680,RD.width(el));const E=D.eos;
    const ser=(key,f)=>ET.map((e,k)=>({pts:E[e][key].map((v,i)=>[i*E[e].every,f?f(v):v]),col:EC[k],w:e===sel?2.6:1.1}));
    const c=CO.chart({id:'eos1',w:W,h:250,x:[0,6000],y:[0,24],xt:[0,2000,4000,6000],yt:[0,5,10,15,20],xl:'update',yl:'sharpness',ml:40,series:ser('sharp'),
      extra:(sx,sy)=>ET.map((e,k)=>{const v=2/ +e;if(v>24)return '';return '<line x1="'+sx(0)+'" x2="'+sx(6000)+'" y1="'+sy(v)+'" y2="'+sy(v)+'" style="stroke:'+EC[k]+';stroke-dasharray:5 4;stroke-width:'+(e===sel?1.6:1)+'"/>'+T(sx(6000)-4,sy(v)-4,'2 ÷ step = '+(+v.toFixed(2)),'end',10,EC[k])}).join('')+T(sx(6000)-4,sy(23),'2 ÷ step = 100 and 40: off the chart','end',10,'var(--mute)')});
    el.innerHTML=c.svg;
    const el2=$('rd-eos-svg2');const z=E.zoom;
    const c2=CO.chart({id:'eos2',w:W,h:200,logy:true,x:[0,6000],y:[0.004,2],xt:[0,2000,4000,6000],yt:[0.01,0.1,1],ytf:v=>v,xl:'update',yl:'loss',ml:40,series:ser('loss')});
    const zw=W,zl=z.loss,zmin=Math.min(...zl),zmax=Math.max(...zl);
    const c3=CO.chart({id:'eos3',w:zw,h:150,x:[z.from,z.from+100],y:[zmin-(zmax-zmin)*0.08,zmax+(zmax-zmin)*0.08],xt:[z.from,z.from+50,z.from+100],yt:[zmin,zmax],ytf:v=>v.toFixed(3),ml:52,xl:'step 0.2, every update from '+z.from+' to '+(z.from+100),
      series:[{pts:zl.map((v,i)=>[z.from+i,v]),col:'var(--c2)',w:1.4,dots:true,r:1.6}]});
    el2.innerHTML=c2.svg+c3.svg;
    const s=E[sel].sharp,half=s.slice(Math.floor(s.length/2)),mean=half.reduce((a,b)=>a+b,0)/half.length;const L=E[sel].loss;
    $('rd-eos-out').innerHTML=RD.stat('limit, 2 ÷ step','<span id="rd-eos-lim">'+(+(2/ +sel).toFixed(3))+'</span>','')+RD.stat('sharpness, mean of the second half','<span id="rd-eos-mean">'+mean.toFixed(2)+'</span>','start '+s[0].toFixed(2)+', max '+Math.max(...s).toFixed(2))+RD.stat('final loss','<span id="rd-eos-loss">'+L[L.length-1]+'</span>','after 6,000 updates')}
  RD.seg(seg,m=>{sel=m;eos()});reg(eos);
})();
