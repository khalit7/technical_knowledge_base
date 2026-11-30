// Section 1: the request path under the partial port (March 2026) and the full port (September 2026), redrawn from the article's Figure 2.
// Static: rows are the steps, columns the two ports; a numbered dot marks each language crossing on the output path.
(function(){
  const el=document.getElementById('mr-path-svg');if(!el)return;
  const ROWS=['Hand over request','Check request','Build prompt','Model','Receive tokens','Safety, rate limits','Parse','Send reply'];
  const PART=['','Py','Py','M','Rs','Py','Rs','Py'], FULL=['Py','Rs','Rs','M','Rs','Rs','Rs','Rs'];
  const FILL={Py:'var(--c5)',Rs:'var(--c1)',M:'var(--mute)'}, NAME={Py:'Python',Rs:'Rust',M:'model'};
  function draw(){
    const W=RD.width(el),narrow=W<480,lw=narrow?112:150,gap=10,cw=(W-lw-gap*2)/2,rh=30,rg=8,T=34;
    const H=T+ROWS.length*(rh+rg)+30;let s='';
    const cx=[lw+gap,lw+gap*2+cw];
    s+=RD.t(cx[0]+cw/2,16,narrow?'Partial (Mar)':'Partial, March 2026',{a:'middle',fs:12.5,w:600});
    s+=RD.t(cx[1]+cw/2,16,narrow?'Full (Sep)':'Full, September 2026',{a:'middle',fs:12.5,w:600});
    ROWS.forEach((r,i)=>{const y=T+i*(rh+rg);
      s+=RD.t(0,y+rh/2+4,r,{fs:12,fill:'var(--ink)'});
      [PART,FULL].forEach((col,j)=>{const v=col[i],x=cx[j];
        if(!v){s+='<rect x="'+x+'" y="'+y+'" width="'+cw+'" height="'+rh+'" rx="7" fill="none" stroke="var(--line)" stroke-dasharray="4 3"/>'+RD.t(x+cw/2,y+rh/2+4,'(Python does it all)',{a:'middle',fs:11,fill:'var(--mute)'});return}
        s+='<rect x="'+x+'" y="'+y+'" width="'+cw+'" height="'+rh+'" rx="7" fill="'+FILL[v]+'" fill-opacity="'+(v==='M'?.12:.28)+'" stroke="'+FILL[v]+'"'+(j===1&&i===0?' stroke-dasharray="4 3"':'')+'/>';
        s+=RD.t(x+cw/2,y+rh/2+4,NAME[v],{a:'middle',fs:12,w:600,fill:'var(--ink)'})});
    });
    // crossings on the partial column, output path: rows 4|5, 5|6, 6|7
    [[4,1],[5,2],[6,3]].forEach(([i,n])=>{const y=T+(i+1)*(rh+rg)-rg/2,x=cx[0]+cw-14;
      s+='<line x1="'+cx[0]+'" x2="'+(cx[0]+cw)+'" y1="'+y+'" y2="'+y+'" stroke="var(--bad)" stroke-width="2" stroke-dasharray="5 3"/>';
      s+='<circle cx="'+x+'" cy="'+y+'" r="9" fill="var(--bad)"/>'+RD.t(x,y+4,String(n),{a:'middle',fs:11.5,w:700,fill:'var(--bg)'})});
    const yb=T+ROWS.length*(rh+rg)+16;
    s+=RD.t(cx[0]+cw/2,yb,'3 crossings per token',{a:'middle',fs:12,w:600,fill:'var(--bad)'});
    s+=RD.t(cx[1]+cw/2,yb,'none per token',{a:'middle',fs:12,w:600,fill:'var(--good)'});
    el.innerHTML=RD.svg(W,H,s,'Partial port: Python checks, builds the prompt, applies safety and sends, Rust receives and parses, three crossings per token. Full port: Python hands over the request, Rust does every other step.');
  }
  RD.onRender(draw);RD.onResize(draw);draw();
})();
