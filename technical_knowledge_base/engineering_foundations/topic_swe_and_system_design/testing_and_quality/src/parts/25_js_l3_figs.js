// ---- Lesson 3's Reading figures: static SVGs drawn from window.L3 (23_js_l3_data.js, written by src/code/l3_page.py)
// and the course world's drawings (window.SWWD). No controls; each redraws at the measured width when the tab opens or resizes.
(function(){
if(!window.L3||!window.TQS)return;
const S=window.TQS,L=window.L3,T=S.T,box=S.box,arrow=S.arrow,svg=S.svg;
const sys=(id,o)=>{const el=document.getElementById(id);if(!el||!window.SWWD)return;const f=()=>{try{window.SWWD.draw(el,'systemDiagram',o)}catch(e){window.__jsErr&&window.__jsErr(id+': '+e.message)}};f();RD.onRender(f);RD.onResize(f)};
sys('l3-sys',{blocks:['db','model'],wall:{at:'app',label:'a change no check caught'},notes:{db:'real in sections 3, 5, 6',model:'the stub fails on command'}});
sys('l3-sumsys',{blocks:['db','model'],wall:{at:'app',label:'changes, checked by CI'},notes:{db:'tested in a container',model:'faults injected'}});

// 1. what a unit test runs: the test process box with the test and auth.py; outside, crossed out, Postgres and the model
S.mount('l3-fig-unit',w=>{const h=200,pw=Math.min(w-16,w*0.62),x0=8;let b=box(x0,10,pw,h-20,{hl:1});
  b+=T(x0+10,28,'one Python process (the test run)',{fs:11.5,fill:'var(--acc)',w:600});
  const bw=pw-20;b+=box(x0+10,40,bw,52)+T(x0+18,58,'test_bad_tokens_rejected',{mono:1,fs:11})+T(x0+18,76,'7 headers, assert ... is None',{fs:10.5,fill:'var(--mute)'});
  b+=arrow(x0+10+bw/2,92,x0+10+bw/2,112);
  b+=box(x0+10,114,bw,52)+T(x0+18,132,'chatapp/auth.py',{mono:1,fs:11})+T(x0+18,150,'user_from_token: real code',{fs:10.5,fill:'var(--mute)'});
  const rx=x0+pw+14,rw=w-rx-6;
  if(rw>70){[['Postgres',50],['the model',120]].forEach(([n,y])=>{b+=box(rx,y,rw,40,{dash:1})+T(rx+rw/2,y+18,n,{a:'middle',fs:11,fill:'var(--mute)'})+T(rx+rw/2,y+33,'\u00d7 not used',{a:'middle',fs:10.5,fill:'var(--bad)',w:600})});
    }
  b+=T(x0+10,h-2,L.tokens.U_N+' unit tests: '+L.tokens.U_S+' s in all',{fs:11,w:600});
  return svg(w,h+8,b,'A unit test runs the token check inside one process; Postgres and the model are not used')});

// 2. three spends against the fake (one after another) and against Postgres (reads overlap)
S.mount('l3-fig-race',w=>{const lane=26,left=Math.min(110,w*0.28),right=w-10,step=(right-left)/9;let b='';
  const row=(y0,title,sub,ops)=>{let s=T(8,y0,title,{fs:12,w:700})+T(8,y0+15,sub,{fs:10.5,fill:'var(--mute)'});
    ['A','B','C'].forEach((r,i)=>{const y=y0+28+i*lane;s+=T(left-10,y+13,'spend '+r,{a:'end',fs:11});s+='<line x1="'+left+'" y1="'+(y+9)+'" x2="'+right+'" y2="'+(y+9)+'" stroke="var(--line)"/>';
      ops.filter(o=>o.r===i).forEach(o=>{const x=left+o.t*step,bw=step*0.92;s+=box(x,y,bw,18,{rx:4,fill:o.k==='r'?'var(--soft)':'var(--acc2)',stroke:o.k==='r'?'var(--line)':'var(--acc)'})+
        T(x+bw/2,y+13,(o.k==='r'?'read ':'write ')+o.v,{a:'middle',fs:Math.min(10.5,bw/6.2)})})});return s};
  const seq=[];[[10,9],[9,8],[8,7]].forEach(([rv,wv],i)=>{seq.push({r:i,t:i*3,k:'r',v:rv},{r:i,t:i*3+1,k:'w',v:wv})});
  b+=row(16,'The fake: 10 charged, balance 0 (pass)','nothing waits, so each spend reads and writes before the next',seq);
  const ov=[];[0,1,2].forEach(i=>{ov.push({r:i,t:i,k:'r',v:10},{r:i,t:4+i*1.5,k:'w',v:9})});
  b+=row(150,'Postgres: '+L.tokens.RR_CHARGED+' charged, balance '+L.tokens.RR_FINAL_MIN+' to '+L.tokens.RR_FINAL_MAX,'each read is a round trip; the others start meanwhile',ov);
  b+=T(left,286,'time \u2192',{fs:10.5,fill:'var(--mute)'});
  return svg(w,294,b,'Three spends: sequential on the fake, overlapping on Postgres')});

// 3. which store catches the broken spend: 3 stores x 2 methods, share of runs failed
S.mount('l3-fig-int',w=>{const r=L.race,rows=[['fake','The fake'],['fake_pause','The fake, pausing'],['postgres','Postgres']],cols=[['read_then_write','read, check, write'],['one_statement','one statement']];
  const lw=Math.min(130,w*0.34),cw=(w-lw-12)/2,ch=46,top=44;let b=T(lw+cw/2,16,'the broken spend',{a:'middle',fs:11.5,w:700,fill:'var(--bad)'})+T(lw+cw*1.5,16,"the app's spend",{a:'middle',fs:11.5,w:700,fill:'var(--good)'});
  cols.forEach((c,j)=>{b+=T(lw+cw*j+cw/2,32,c[1],{a:'middle',fs:10.5,fill:'var(--mute)'})});
  rows.forEach((rw,i)=>{const y=top+i*(ch+6);b+=T(lw-8,y+ch/2+4,rw[1],{a:'end',fs:11.5});
    cols.forEach((c,j)=>{const d=r[rw[0]+'.'+c[0]],x=lw+cw*j+2,caught=d.caught,bug=j===0;
      const fill=caught?'color-mix(in srgb,var(--good) 18%,var(--bg))':(bug?'color-mix(in srgb,var(--bad) 14%,var(--bg))':'var(--soft)');
      b+=box(x,y,cw-4,ch,{fill,stroke:caught?'var(--good)':(bug?'var(--bad)':'var(--line)')});
      b+=T(x+(cw-4)/2,y+19,'failed '+caught+' of '+d.runs,{a:'middle',fs:12,w:700});
      b+=T(x+(cw-4)/2,y+35,bug?(caught?'caught':'missed'):'correct: no bug',{a:'middle',fs:10.5,fill:bug?(caught?'var(--good)':'var(--bad)'):'var(--mute)'})})});
  return svg(w,top+3*(ch+6)+4,b,'Share of runs in which the race test failed, per store and spend')});

// 4. one property run (seed 0): a tick per call, failures red; then found-of-50 bars per budget
S.mount('l3-fig-prop',w=>{const s0=L.s0,n=s0.total,fails=new Map(s0.fails.map(f=>[f[0],f[1]])),x0=10,x1=w-10,dx=(x1-x0)/n;let b=T(x0,14,'seed 0: '+n+' calls of the test',{fs:11.5,w:600});
  for(let i=1;i<=n;i++){const f=fails.has(i);b+='<rect x="'+(x0+(i-1)*dx).toFixed(1)+'" y="'+(f?22:30)+'" width="'+Math.max(1,dx-0.6).toFixed(1)+'" height="'+(f?28:12)+'" fill="'+(f?'var(--bad)':'var(--good)')+'" opacity="'+(f?1:.5)+'"/>'}
  const first=s0.fails[0],last=s0.fails[s0.fails.length-1];
  b+=T(x0+(first[0]-1)*dx,66,'input '+first[0]+": '"+first[1]+"' fails",{a:'end',fs:10.5,fill:'var(--bad)'});
  b+=T(x1,82,"shrunk to '"+last[1]+"'",{a:'end',fs:10.5,fill:'var(--bad)',w:700});
  const P=L.prop,bars=[['text_100','100 inputs'],['text_1000','1,000 inputs']],top=112,lw=86,bw=w-lw-60;
  b+=T(x0,top-8,'runs that found the crash, of 50 seeds',{fs:11.5,w:600});
  bars.forEach(([k,lab],i)=>{const y=top+i*30,v=P[k].found;b+=T(x0,y+15,lab,{fs:11})+box(lw,y,bw,20,{rx:3,fill:'var(--soft)'})+box(lw,y,bw*v/50,20,{rx:3,fill:'var(--bad)',stroke:'var(--bad)'})+T(lw+bw*v/50+6,y+15,v+' of 50',{fs:11,w:700})});
  b+=T(x0,top+70,'the fixed check: '+L.prop_fixed.text_100+' and '+L.prop_fixed.text_1000+' of 50',{fs:11,fill:'var(--good)',w:600});
  return svg(w,top+80,b,'One Hypothesis run, and how often a run finds the crash')});

// 5. how long the user waited per injected fault
S.mount('l3-fig-fault',w=>{const f=L.fault,rows=[['model error',f.err,'503, refunded',1],['hang, 300 ms deadline',f.dl,'503, refunded',1],['hang, no deadline',f.hang,'waited the whole hang',0],['cut after 5 tokens',f.cut,'503, refunded (in-process)',1]];
  const lw=Math.min(150,w*0.38),bw=w-lw-14,max=3.5,sx=v=>lw+bw*v/max,top=18;let b='';
  [0,1,2,3].forEach(t=>{b+='<line x1="'+sx(t)+'" y1="'+(top-4)+'" x2="'+sx(t)+'" y2="'+(top+rows.length*38)+'" stroke="var(--line)"/>'+T(sx(t),top+rows.length*38+14,t+' s',{a:'middle',fs:10,fill:'var(--mute)'})});
  b+='<line x1="'+sx(1)+'" y1="'+(top-8)+'" x2="'+sx(1)+'" y2="'+(top+rows.length*38)+'" stroke="var(--bad)" stroke-dasharray="4 3"/>'+T(sx(1)+4,top-6+4,'the test allows 1 s',{fs:10,fill:'var(--bad)'});
  rows.forEach(([n,v,o,ok],i)=>{const y=top+8+i*38;b+=T(lw-8,y+13,n,{a:'end',fs:11})+box(lw,y,Math.max(3,sx(v)-lw),18,{rx:3,fill:ok?'var(--good)':'var(--bad)',stroke:'none'});
    const lx=sx(v)+6,txt=(v<0.1?v.toFixed(3):v.toFixed(2))+' s: '+o;b+=(lx+txt.length*5.6<w)?T(lx,y+13,txt,{fs:10.5}):T(lw+4,y+31,txt,{fs:10.5,fill:'var(--mute)'})});
  return svg(w,top+rows.length*38+22,b,'Seconds until the app answered, per injected model fault')});

// 5b. the cut, step by step: in-process (the transport buffers, so the cut lands before the first token: refund) and over a network
S.mount('l3-fig-cut',w=>{const tok=n=>Array.from({length:n},(_,i)=>'t'+(i+1)).join(' ');
  const A=S.cards(w,[{t:'1. The stub sends '+tok(5)+', then the cut',l:['It raises ConnectionResetError (an OSError) after the fifth token.']},
    {t:'2. ASGITransport runs the stub to its end or error first',l:['No token reaches the app yet; the cut is raised to the app while it still waits for its first token.']},
    {t:'3. The handler\'s first-token branch catches it',l:['It catches OSError: refund, 503. No reply stored.'],tone:'good'}],{arrows:1,minW:150});
  const B=S.cards(w,[{t:'1. The stub sends '+tok(5)+', then the cut',l:['The connection drops after the fifth token.']},
    {t:'2. The tokens cross the network one by one',l:['The app has its first token, so it is past the refund branch and streams each token on to the user.']},
    {t:'3. The cut arrives mid-stream',l:['The app\'s streaming loop raises and has no refund; the user\'s client sees RemoteProtocolError. 5 tokens delivered, 1 credit spent, no reply stored.'],tone:'bad'}],{arrows:1,minW:150});
  let y=16,b=T(0,y,'In the test process (httpx\'s ASGITransport)',{fs:12,w:700});y+=10;
  b+='<g transform="translate(0,'+y+')">'+A.body+'</g>';y+=A.h+26;
  b+=T(0,y,'Over a real network (the end-to-end test)',{fs:12,w:700});y+=10;
  b+='<g transform="translate(0,'+y+')">'+B.body+'</g>';y+=B.h+4;
  return svg(w,y,b,'The same cut after 5 tokens: refunded in the test process, charged and lost over a network')});

// 6. the pyramid with measured counts and times
S.mount('l3-fig-pyr',w=>{const lv=L.levels,rows=[['End to end',lv.e2e,'three containers over the network'],['Integration',lv.integ,'code + Postgres in a container'],['Unit',lv.unit,'one function, one process']];
  const h=230,cx=w/2,base=Math.min(w-20,420),top=10,band=(h-30)/3;let b='';
  rows.forEach(([n,d,sub],i)=>{const y=top+i*band,wt=base*(i+0.55)/3.2,wb=base*(i+1.55)/3.2;
    b+='<path d="M'+(cx-wt/2)+','+y+' L'+(cx+wt/2)+','+y+' L'+(cx+wb/2)+','+(y+band-4)+' L'+(cx-wb/2)+','+(y+band-4)+'Z" fill="'+['var(--c5)','var(--c2)','var(--c1)'][i]+'" opacity=".22" stroke="'+['var(--c5)','var(--c2)','var(--c1)'][i]+'"/>';
    b+=T(cx,y+band/2-6,n+': '+d.n+' tests',{a:'middle',fs:12,w:700});
    b+=T(cx,y+band/2+10,(d.setup?('setup '+d.setup.toFixed(1)+' s + '):'')+'run '+d.run.toFixed(2)+' s',{a:'middle',fs:11});
  });
  b+=T(cx,h-6,'higher: more is real, more it costs, fewer tests',{a:'middle',fs:10.5,fill:'var(--mute)'});
  return svg(w,h+2,b,'The test pyramid with measured counts and times')});

// 8. six batches of the flaky test
S.mount('l3-fig-flaky',w=>{const v=L.flaky,max=120,top=14,h=170,x0=34,bw=(w-x0-10)/v.length,sy=c=>top+h-h*c/max;let b='';
  [0,50,100].forEach(t=>{b+='<line x1="'+x0+'" y1="'+sy(t)+'" x2="'+(w-6)+'" y2="'+sy(t)+'" stroke="var(--line)"'+(t===100?' stroke-dasharray="5 4" stroke="var(--mute)"':'')+'/>'+T(x0-6,sy(t)+4,String(t),{a:'end',fs:10,fill:'var(--mute)'})});
  v.forEach((c,i)=>{const x=x0+i*bw+bw*0.18,bwid=bw*0.64;b+=box(x,sy(c),bwid,top+h-sy(c),{rx:3,fill:'var(--bad)',stroke:'none'})+T(x+bwid/2,sy(c)-5,String(c),{a:'middle',fs:11,w:700})+T(x+bwid/2,top+h+15,'batch '+(i+1),{a:'middle',fs:10,fill:'var(--mute)'})});
  b+=T(w-8,sy(100)-5,'5% of 2,000',{a:'end',fs:10,fill:'var(--mute)'});
  return svg(w,top+h+22,b,'Failed runs in six batches of 2,000 runs of one unchanged test')});

// 9. three CI runs: job boxes on a time axis
S.mount('l3-fig-ci',w=>{const ci=L.ci,rows=[['base','The app, fixed'],['spend_change','Spend rewrite'],['auth_revert','Token revert']],lw=Math.min(104,w*0.28),max=32,sx=s=>(w-lw-10)*s/max,top=8,rh=46;let b='';
  rows.forEach(([k,n],i)=>{const y=top+i*rh,jobs=ci[k].jobs;b+=T(lw-8,y+21,n,{a:'end',fs:11});let x=lw;
    [['unit',jobs.unit],['integration',jobs.integration]].forEach(([jn,j])=>{const ww=j.result==='skipped'?Math.max(70,sx(8)):Math.max(24,sx(j.seconds));
      const c=j.result==='success'?'var(--good)':j.result==='failure'?'var(--bad)':'var(--mute)';
      b+=box(x,y+4,ww-4,26,{rx:5,fill:'color-mix(in srgb,'+c+' 16%,var(--bg))',stroke:c,dash:j.result==='skipped'});
      b+=T(x+6,y+21,jn+(j.result==='skipped'?' (skipped)':' '+j.seconds.toFixed(0)+' s'),{fs:10.5,fill:c,w:600});x+=ww});
  });
  b+=T(lw,top+3*rh+8,'job boxes to scale; whole runs '+L.tokens.CI_BASE_S+', '+L.tokens.CI_SPEND_CHANGE_S+' and '+L.tokens.CI_AUTH_REVERT_S+' s',{fs:10,fill:'var(--mute)'});
  return svg(w,top+3*rh+14,b,'Three runs of the CI workflow, job by job')});
})();
