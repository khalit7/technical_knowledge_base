// ---- Static figures of the Reading tab: hero (ext around Claude Code), guardrail counts, the compaction sawtooth, the spending runs. ----
// Every number is the post's (its figure data, tables or text); window.EBD holds the counts and window.ARTICLE.saw the sawtooth series,
// so src/check_page.mjs can tie them to the captions. Drawn at the card's measured width, redrawn on resize.
window.EBD={
  guard:[ // name, bad accepted, of, good rejected, of
    ['Crash rollback',2625,2625,0,1829],['Benchmark gate (sample)',7,8,0,8],['Gate with cost check (sample)',2,8,4,8],
    ['Regression suites A and B',0,2625,0,1829],['Regression suite C',6,2625,2,1829],['Sonnet review, formal rules',0,108,0,50],
    ['Sonnet review, prose rules',0,60,10,30],['Haiku review, prose rules',0,60,29,30],['ext verifier',0,2625,0,1829]],
  spend:{cap:0.30,rows:[ // model, harness, [cost, right of 3] x2
    ['Haiku 5.5','ext',[[0.188,3],[0.167,3]]],['Haiku 5.5','Exo',[[0.012,3],[0.015,3]]],
    ['Sonnet 5.5','ext',[[0.143,3],[0.096,3]]],['Sonnet 5.5','Exo',[[0.240,3],[0.141,3]]],
    ['Opus 5.5','ext',[[0.284,0],[0.201,3]]],['Opus 5.5','Exo',[[0.436,3],[0.554,3]]]]}
};
(function(){
  if(!window.RD||!document.getElementById('eb-hero-svg'))return;
  const $=id=>document.getElementById(id), t=RD.t, D=window.EBD;
  const fmt=n=>n.toLocaleString('en-US');

  // a box with a title line and body lines; kind 'a' agent-written (warm, dashed), 'h' harness (blue)
  function box(x,y,w,lines,kind,title){
    const c=kind==='a'?'var(--c2)':'var(--c1)',h=26+lines.length*16;
    let s='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="8" fill="var(--card)" stroke="'+c+'" stroke-width="2"'+(kind==='a'?' stroke-dasharray="6 4"':'')+'/>';
    s+=t(x+10,y+18,title,{fs:13,w:600,fill:c});
    lines.forEach((l,i)=>s+=t(x+10,y+36+i*16,l,{fs:12}));
    return [s,h];
  }
  const arrow=(x1,y1,x2,y2,c)=>{c=c||'var(--mute)';const a=Math.atan2(y2-y1,x2-x1),hx=x2-8*Math.cos(a),hy=y2-8*Math.sin(a);
    return '<line x1="'+x1+'" y1="'+y1+'" x2="'+hx+'" y2="'+hy+'" stroke="'+c+'" stroke-width="1.6"/><path d="M'+x2+' '+y2+' L'+(hx-5*Math.sin(a))+' '+(hy+5*Math.cos(a))+' L'+(hx+5*Math.sin(a))+' '+(hy-5*Math.cos(a))+'Z" fill="'+c+'"/>'};

  function hero(){
    const el=$('eb-hero-svg'),W=RD.width(el),two=W>=560,m=6,bw=W-2*m;let s='',y=4,r;
    r=box(m,y,bw,['loop-free Python subset; reads typed state,','returns a decision (compact? keep? effort?)'],'a','Policy written by the agent');s+=r[0];y+=r[1];
    s+=arrow(W/2,y+2,W/2,y+26)+t(two?W/2+8:m,y+18,two?'before it loads, and on every revision':'before each load',{fs:11.5,a:two?'start':'start',fill:'var(--mute)'});y+=30;
    r=box(m,y,bw,['any valid hook input that breaks a rule?','11 default rules + the operator\'s; about 24 ms'],'h','Z3 verifier');s+=r[0];y+=r[1];
    s+=t(m+4,y+18,'yes: counterexample back to the author',{fs:12,fill:'var(--bad)'})+t(W-m-4,y+(two?18:36),'no: policy loads',{fs:12,a:'end',fill:'var(--good)'});
    y+=two?38:52;
    // the trust boundary and the two sides
    const by=y;s+='<line x1="0" x2="'+W+'" y1="'+by+'" y2="'+by+'" stroke="var(--mute)" stroke-dasharray="4 4"/>';y+=8;
    if(two){const cw=(bw-34)/2;
      const a=box(m,y,cw,['its own loop, tools,','permissions, sandbox','hooks: PreCompact, PostToolUse,','Stop'],'h','Claude Code, unmodified');
      const b=box(m+cw+34,y,cw,['answers each hook in microseconds:','defer or allow a compaction,','shape an output, hold a stop;','falls back to native if it fails'],'h','ext runtime (host side)');
      s+=a[0]+b[0];const mid=y+Math.max(a[1],b[1])/2;s+=arrow(m+cw+2,mid-8,m+cw+32,mid-8)+arrow(m+cw+32,mid+8,m+cw+2,mid+8);
      s+=t(m+2,by-5,'trust boundary',{fs:11.5,fill:'var(--mute)'});y+=Math.max(a[1],b[1]);
    }else{
      s+=t(m+2,by-5,'trust boundary',{fs:11.5,fill:'var(--mute)'});
      r=box(m,y,bw,['its own loop, tools, permissions, sandbox','hooks: PreCompact, PostToolUse, Stop'],'h','Claude Code, unmodified');s+=r[0];y+=r[1];
      s+=arrow(W/2-20,y+2,W/2-20,y+24)+arrow(W/2+20,y+24,W/2+20,y+2);y+=26;
      r=box(m,y,bw,['answers each hook in microseconds:','defer a compaction, shape an output,','hold a stop; native behaviour on failure'],'h','ext runtime (host side)');s+=r[0];y+=r[1];
    }
    s+=arrow(W/2,y+2,W/2,y+24)+t(W/2+8,y+17,'every model request',{fs:11.5,fill:'var(--mute)'});y+=26;
    r=box(m,y,bw,['counts tokens, reserves worst-case cost,','sets effort, refuses past the cap','then the model API'],'h','Host-side proxy');s+=r[0];y+=r[1];
    el.innerHTML=RD.svg(W,y+6,s,'ext around an unmodified Claude Code: agent-written policy, Z3 verifier, hooks across the trust boundary, proxy');
  }

  function guard(){
    const el=$('eb-guard-svg'),W=RD.width(el),narrow=W<520,lw=narrow?0:190,bh=11,row=narrow?58:40;let s='',y=6;
    const L=lw+8,R=W-8,bw=(R-L);
    D.guard.forEach((g,i)=>{const ext=i===D.guard.length-1;
      if(narrow){s+=t(L,y+12,g[0],{fs:12,w:600,fill:ext?'var(--c1)':'var(--ink)'});y+=18}
      else s+=t(lw,y+15,g[0],{fs:12,a:'end',w:600,fill:ext?'var(--c1)':'var(--ink)'});
      [[g[1],g[2],'var(--bad)','accepted'],[g[3],g[4],'var(--c4)','rejected']].forEach((b,j)=>{const yy=y+j*(bh+4),f=b[0]/b[1],lab=fmt(b[0])+' of '+fmt(b[1])+' '+b[3];
        s+='<rect x="'+L+'" y="'+yy+'" width="'+(bw*0.55)+'" height="'+bh+'" rx="3" fill="var(--soft)"/>';
        if(f>0)s+='<rect x="'+L+'" y="'+yy+'" width="'+Math.max(2,bw*0.55*f)+'" height="'+bh+'" rx="3" fill="'+b[2]+'"/>';
        s+=t(L+bw*0.55+6,yy+bh-1,lab,{fs:11,fill:'var(--mute)'});});
      y+=row-(narrow?18:0);});
    el.innerHTML=RD.svg(W,y,s,'Rule-breaking edits accepted and valid edits rejected by each acceptance check');
  }

  function saw(){
    const S=window.ARTICLE&&window.ARTICLE.saw;const el=$('eb-saw-svg');if(!S)return;
    const W=RD.width(el),H=W<520?238:278,L=W<520?40:48,R=W-10,T=18,B=H-30,n=128,ymax=100000;
    const x=i=>L+(i-1)/(n-1)*(R-L),y=v=>B-v/ymax*(B-T);let s='';
    [0,25000,50000,75000,100000].forEach(v=>{s+='<line x1="'+L+'" x2="'+R+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="'+(v===ymax?'var(--bad)':'var(--line)')+'"'+(v===ymax?' stroke-dasharray="5 4"':'')+'/>'+t(L-5,y(v)+4,v/1000+'K',{fs:11,a:'end',fill:'var(--mute)'})});
    s+=t(R,y(ymax)-5,'100K budget',{fs:11,a:'end',fill:'var(--bad)'});
    [1,32,64,96,128].forEach(i=>s+=t(x(i),B+14,i,{fs:11,a:'middle',fill:'var(--mute)'}));
    s+=t((L+R)/2,H-3,'tool call',{fs:11,a:'middle',fill:'var(--mute)'});
    [['ext','var(--c1)'],['def','var(--mute)']].forEach(([k,c])=>{const d=S[k];
      s+='<polyline fill="none" stroke="'+c+'" stroke-width="2" points="'+d.s.map((v,i)=>x(i+1).toFixed(1)+','+y(v).toFixed(1)).join(' ')+'"/>';
      d.c.forEach(i=>s+='<circle cx="'+x(i)+'" cy="'+y(d.s[i-1])+'" r="3.6" fill="var(--card)" stroke="'+c+'" stroke-width="1.8"/>');
      const last=d.s.length;
      if(k==='def'){const lx=x(26),ly=y(14000);s+='<line x1="'+x(22)+'" y1="'+(y(d.s[21])+6)+'" x2="'+lx+'" y2="'+(ly-11)+'" stroke="'+c+'" stroke-width="1"/>'+t(lx,ly,'breaker after 22 calls, '+d.t+' tests',{fs:12,w:600,fill:c});}
      else s+=t(x(last)-4,y(d.s[last-1])+22,d.t+' tests',{fs:12,w:600,a:'end',fill:c});});
    el.innerHTML=RD.svg(W,H,s,'Context tokens after each tool call for the vanilla and ext Opus runs');
  }

  function spend(){
    const el=$('eb-spend-svg'),W=RD.width(el),narrow=W<520,lw=narrow?0:120,row=narrow?44:30,top=6,P=D.spend;
    const L=lw+10,R=W-14,mx=0.6,x=v=>L+v/mx*(R-L),n=P.rows.length,H=top+n*row+34;let s='';
    [0,0.1,0.2,0.3,0.4,0.5,0.6].forEach(v=>{s+='<line x1="'+x(v)+'" x2="'+x(v)+'" y1="'+top+'" y2="'+(top+n*row)+'" stroke="'+(v===P.cap?'var(--bad)':'var(--line)')+'"'+(v===P.cap?' stroke-width="2" stroke-dasharray="5 4"':'')+'/>'+t(x(v),top+n*row+14,'$'+v.toFixed(1),{fs:11,a:'middle',fill:'var(--mute)'})});
    s+=t(x(P.cap)+5,top+n*row+28,'$0.30 cap',{fs:11.5,fill:'var(--bad)'});
    P.rows.forEach((r,i)=>{const yy=top+i*row+(narrow?32:row/2+2),lab=r[0]+', '+r[1];
      if(i%2===0&&i)s+='<line x1="0" x2="'+W+'" y1="'+(top+i*row)+'" y2="'+(top+i*row)+'" stroke="var(--line)"/>';
      s+=narrow?t(L,yy-14,lab,{fs:12,w:600}):t(lw,yy+4,lab,{fs:12,a:'end',w:600,fill:r[1]==='ext'?'var(--c1)':'var(--ink)'});
      r[2].forEach(p=>s+='<circle cx="'+x(p[0])+'" cy="'+yy+'" r="6" fill="'+(p[1]===3?'var(--good)':'var(--bad)')+'" stroke="var(--card)" stroke-width="1.5"/>');});
    el.innerHTML=RD.svg(W,H,s,'Spend per run against the $0.30 cap, ext and Exo, two runs per model');
  }

  const all=()=>{hero();guard();saw();spend()};
  RD.onRender(all);RD.onResize(all);
})();
