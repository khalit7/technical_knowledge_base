// ---- Static figures of the Reading tab: the nine lags on a time axis (hero), the staircase rule, and the alternatives. ----
// Every number is printed by the post (its chart's labels and its text) or recomputed in src/recompute.py from public
// release dates; window.ARTICLE.lags holds that output, so src/check_page.mjs can tie the drawing to it and to the captions.
// Drawn at the card's measured width and redrawn on resize. Nothing animates: these are static figures.
(function(){
  if(!window.RD||!document.getElementById('ow-hero-svg'))return;
  const $=id=>document.getElementById(id), t=RD.t, L=(window.ARTICLE&&window.ARTICLE.lags)||null;
  if(!L)return;
  const D=d=>{const [y,m,dd]=d.split('-').map(Number);return Date.UTC(y,m-1,dd)/864e5};  // days since epoch
  const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  const fmt=d=>{const [y,m,dd]=d.split('-').map(Number);return dd+' '+MON[m-1]+' '+y};
  const col=r=>r.o==='CN'?'var(--c1)':'var(--c3)';

  // hero: one row per open release, the bar running from the first proprietary match to the weights date
  function hero(){
    const el=$('ow-hero-svg'),W=RD.width(el),narrow=W<560,rowH=narrow?42:30,lw=narrow?0:124,top=narrow?8:14;
    const rows=L.rows,H=top+rowH*rows.length+34,x0=D('2024-04-01'),x1=D('2026-12-20');
    const X0=lw+10,X1=W-(narrow?38:44),x=d=>X0+(D(d)-x0)/(x1-x0)*(X1-X0);
    let s='';
    (narrow?['2024-07-01','2025-07-01','2026-07-01']:['2024-07-01','2025-01-01','2025-07-01','2026-01-01','2026-07-01','2026-12-01']).forEach(d=>{
      s+='<line x1="'+x(d)+'" x2="'+x(d)+'" y1="'+top+'" y2="'+(top+rowH*rows.length)+'" stroke="var(--line)"/>'
       +t(x(d),top+rowH*rows.length+14,fmt(d).slice(2),{fs:11,a:'middle',fill:'var(--mute)'});});
    rows.forEach((r,i)=>{const y=top+i*rowH+(narrow?30:rowH/2+4),c=col(r),xa=x(r.md),xb=x(r.w);
      const lab='<tspan font-weight="600">'+r.n+'</tspan> <tspan fill="var(--mute)">after '+r.m+'</tspan>';
      s+=narrow?t(10,y-16,lab,{fs:12}):t(lw+2,y-5,r.n,{fs:12,a:'end',w:600})+t(lw+2,y+8,'after '+r.m,{fs:11,a:'end',fill:'var(--mute)'});
      if(L.asof[r.n]!==undefined){const xc=x(L.asof_date);
        s+='<line x1="'+xb+'" x2="'+xc+'" y1="'+y+'" y2="'+y+'" stroke="'+c+'" stroke-width="2" stroke-dasharray="3 3"/>';}
      s+='<line x1="'+xa+'" x2="'+xb+'" y1="'+y+'" y2="'+y+'" stroke="'+c+'" stroke-width="3"/>'
       +'<line x1="'+xa+'" x2="'+xa+'" y1="'+(y-5)+'" y2="'+(y+5)+'" stroke="var(--mute)" stroke-width="2"/>'
       +'<circle cx="'+xb+'" cy="'+y+'" r="5" fill="'+c+'"/>'
       +t(Math.min(W-6,x(r.w)+(L.asof[r.n]!==undefined?x(L.asof_date)-xb:0)+8),y+4,r.lag,{fs:12,w:600,fill:c});});
    s+=t(X0,H-4,narrow?'bar: days behind at the weights release':'bar: days from the first public proprietary model at that score to the weights release',{fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H,s,'Each open-weight release and how many days back the proprietary frontier first reached its score');
  }

  // the rule: a schematic staircase of 2026 with the two leaders' lines drawn back to their match
  function rule(){
    const el=$('ow-rule-svg'),W=RD.width(el),H=W<480?250:270,m={l:36,r:12,t:16,b:34};
    const x0=D('2026-04-01'),x1=D('2026-12-20'),x=d=>m.l+(D(d)-x0)/(x1-x0)*(W-m.l-m.r);
    const lo=300,hi=380,y=v=>m.t+(hi-v)/(hi-lo)*(H-m.t-m.b);
    // only the three levels the post's own numbers fix: the level Kimi K3 sits on (read from the chart, about 320),
    // Claude Fable 5 at 323 (Ergo's level) from 9 June, Claude Fable 5.1 at 337 (Kimi K3.1 Pro's level) from 1 September.
    // Steps between them are not drawn: the post prints no other score.
    const ST=[['2026-04-23',320],['2026-06-09',323],['2026-09-01',337]];
    let s='',d='';
    [300,320,340,360,380].forEach(v=>s+='<line x1="'+m.l+'" x2="'+(W-m.r)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+t(m.l-5,y(v)+4,v,{fs:11,a:'end',fill:'var(--mute)'}));
    ['2026-05-01','2026-07-01','2026-09-01','2026-11-01'].forEach(dd=>s+=t(x(dd),H-12,fmt(dd).slice(2,-5),{fs:11,a:'middle',fill:'var(--mute)'}));
    ST.forEach((p,i)=>{const nx=i+1<ST.length?x(ST[i+1][0]):x('2026-12-03');
      d+=(i?'L':'M')+x(p[0])+' '+y(p[1])+'L'+nx+' '+y(p[1])+(i+1<ST.length?'L'+nx+' '+y(ST[i+1][1]):'');});
    s+='<path d="'+d+'" fill="none" stroke="var(--ink)" stroke-width="2.5"/>';
    s+='<path d="M'+x('2026-09-01')+' '+y(337)+'L'+x('2026-12-03')+' '+y(337)+'L'+x('2026-12-03')+' '+y(368)+'" fill="none" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="4 3"/>';
    s+=t(x('2026-06-09')+4,y(323)+17,'Fable 5: 323 from 9 Jun (paused to 1 Jul)',{fs:11,fill:'var(--mute)'});
    s+=t(W-m.r-2,y(368)-7,'Fable 5.2: 368 on 3 Dec',{fs:11,a:'end',fill:'var(--ink)',w:600});
    s+=t(W-m.r-2,y(368)+9,'steps between not drawn',{fs:11,a:'end',fill:'var(--mute)'});
    [['2026-12-01',323,'2026-06-09','Amazon Ergo 323: 175 days','var(--c3)',3],
     ['2026-11-04',337,'2026-09-01','Kimi K3.1 Pro 337: 64 days','var(--c1)',0]].forEach(r=>{
      const yy=y(r[1])+r[5];  // Ergo's line sits just under the staircase step at the same score, so both stay visible
      s+='<line x1="'+x(r[2])+'" x2="'+x(r[0])+'" y1="'+yy+'" y2="'+yy+'" stroke="'+r[4]+'" stroke-width="2"/>'
       +'<circle cx="'+x(r[0])+'" cy="'+yy+'" r="5" fill="'+r[4]+'"/>'
       +t(x(r[0])-8,yy-8,r[3],{fs:11,a:'end',fill:r[4],w:600});});
    s+=t(x('2026-04-23')+3,y(320)-9,'Kimi K3: about 320',{fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H,s,'A schematic of the 2026 staircase with the two leaders lines drawn back to their first match');
  }

  // alternatives: each model's published lag against the same lag with one rule changed
  function alt(){
    const el=$('ow-alt-svg'),W=RD.width(el),m={l:W<480?12:132,r:14,t:10},rowH=W<480?42:26;
    const A=L.alt,H=m.t+rowH*A.length+26,X1=W-m.r-34,x=v=>m.l+v/230*(X1-m.l);
    let s='',last='';
    [0,60,120,180].forEach(v=>s+='<line x1="'+x(v)+'" x2="'+x(v)+'" y1="'+m.t+'" y2="'+(m.t+rowH*A.length)+'" stroke="var(--line)"/>'+t(x(v),m.t+rowH*A.length+14,v+'d',{fs:11,a:'middle',fill:'var(--mute)'}));
    A.forEach((r,i)=>{const y=m.t+i*rowH+(W<480?28:rowH/2+4),first=r[0]!==last;last=r[0];
      const c=r[0].indexOf('Ergo')>=0||r[0].indexOf('Llama')>=0?'var(--c3)':'var(--c1)';
      const lab=(first?'<tspan font-weight="600">'+r[0]+'</tspan> ':'')+'<tspan fill="var(--mute)">'+r[1]+'</tspan>';
      if(first&&i)s+='<line x1="0" x2="'+W+'" y1="'+(m.t+i*rowH)+'" y2="'+(m.t+i*rowH)+'" stroke="var(--line)" stroke-dasharray="3 3"/>';
      s+=W<480?t(10,y-15,lab,{fs:11.5}):(first?t(m.l-8,y-3,r[0],{fs:12,a:'end',w:600}):'')+t(m.l-8,y+(first?10:4),r[1],{fs:11,a:'end',fill:'var(--mute)'});
      const pub=r[1].slice(0,13)==='as published ';
      s+=pub?'<circle cx="'+x(r[2])+'" cy="'+y+'" r="6" fill="'+c+'"/>':'<circle cx="'+x(r[2])+'" cy="'+y+'" r="6" fill="var(--card)" stroke="'+c+'" stroke-width="2"/>';
      s+=t(x(r[2])+11,y+4,r[2]+' days',{fs:11.5,w:600,fill:c});});
    s+=t(m.l,H-2,'filled: the post; hollow: one rule changed',{fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H,s,'Each lag as published against the same lag under one changed rule');
  }

  const all=()=>{hero();rule();alt()};
  RD.onRender(all);RD.onResize(all);
})();
