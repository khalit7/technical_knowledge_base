// ---- Lesson 9 (Reading tab): the figures. Data: window.L9D (26_js_l9_data.js, written by src/lesson9/make_l9_data.py). ----
(function(){
const D=window.L9D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const P=(pts,c,o)=>{o=o||{};return '<polyline fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+' points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'"/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="l9-figsvg" ')};
const fx=(v,d)=>{const s=(+v).toFixed(d==null?3:d);return s.replace(/\.?0+$/,'')||'0'};
const vec=v=>'('+v.map(x=>fx(x,3)).join(', ')+')';
const mat=m=>'['+m.map(r=>r.map(x=>fx(x,3)).join(' ')).join('; ')+']';
const ST='var(--c1)',CA='var(--c2)',GD='var(--good)',MU='var(--mute)';
const WORDS=['dog','bone','the'],ROWS=[[0,2],[2,0],[1,0]],TY=D.toy;
const NEW=(on)=>on?'rd-new':'';

// 0. the guest's cache against a fixed-size memory, log-log
function grow(){const f=el('l9-grow');if(!f)return;const g=D.guest,w=W(f),h=Math.round(Math.min(300,w*0.62)),ml=52,mr=12,mt=24,mb=36;
  const x0=Math.log10(16),x1=Math.log10(32768),y0=Math.log10(0.05),y1=Math.log10(1000);
  const X=t=>ml+(Math.log10(t)-x0)/(x1-x0)*(w-ml-mr),Y=m=>mt+(1-(Math.log10(m)-y0)/(y1-y0))*(h-mt-mb);let b='';
  [0.1,1,10,100,1000].forEach(v=>{b+=L(ml,Y(v),w-mr,Y(v),'var(--line)',{d:'2 3'})+T(ml-5,Y(v)+4,v>=1?String(v):String(v),{fs:11,a:'end',fill:MU})});
  [16,256,4096,32768].forEach(t=>{b+=T(X(t),h-mb+15,t.toLocaleString('en-US'),{fs:11,a:t===32768?'end':t===16?'start':'middle',fill:MU})});
  b+=T(ml+(w-ml-mr)/2,h-4,'tokens in the conversation',{fs:11.5,a:'middle',fill:MU});b+=T(4,13,'MiB',{fs:11.5,fill:MU});
  const mib=t=>g.cache_bytes_per_token*t/1048576;const pts=[];for(let e=x0;e<=x1+1e-9;e+=0.05)pts.push([X(10**e),Y(mib(10**e))]);
  b+=P(pts,CA,{sw:2.5})+P([[X(16),Y(g.state_mib)],[X(32768),Y(g.state_mib)]],ST,{sw:2.5});
  const xe=X(g.equal_at_tokens),ye=Y(g.state_mib);b+=C(xe,ye,4,'var(--ink)')+T(xe+6,ye+16,'equal at about '+Math.round(g.equal_at_tokens)+' tokens',{fs:11.5});
  b+=C(X(32768),Y(mib(32768)),4,CA)+T(X(32768)-6,Y(mib(32768))+28,'384 MiB',{fs:12,a:'end',w:700,fill:CA});
  b+=T(X(40),Y(mib(40))+20,'KV cache, grows',{fs:12,w:600,fill:CA});b+=T(X(32768)-4,ye-7,'fixed memory, '+g.state_mib.toFixed(2)+' MiB',{fs:12,a:'end',w:600,fill:ST});
  put(f,w,h,b,'The guest\'s KV cache grows with the number of tokens; a fixed-size memory stays at '+g.state_mib.toFixed(2)+' MiB')}

// 1. a state of two numbers (stepper)
function rnn(i){const f=el('l9-rnn');if(!f)return;const w=W(f),nw=w<470,cw=(w-16)/3,top=8;let b='';
  WORDS.forEach((wd,k)=>{const x=8+k*cw,on=i>=k+1,cur=i===k+1;b+=R(x+3,top,cw-6,40,cur?'var(--acc2)':'var(--soft)',{st:cur?'var(--acc)':'var(--line)',rx:7})+T(x+cw/2,top+17,wd,{fs:13.5,a:'middle',w:700})+T(x+cw/2,top+33,'('+ROWS[k].join(', ')+')',{fs:12,a:'middle',fill:MU});
    const sy=top+58;if(on){const s=TY.rnn_states[k];b+=L(x+cw/2,top+42,x+cw/2,sy-2,ST,{sw:1.5});b+=R(x+10,sy,cw-20,30,'none',{st:ST,rx:6,cls:NEW(cur)})+T(x+cw/2,sy+20,'state '+vec(s),{fs:nw?11.5:12.5,a:'middle',w:600,fill:ST,cls:NEW(cur)})}
    else b+=R(x+10,sy,cw-20,30,'none',{st:'var(--line)',d:'3 3',rx:6})});
  let y=top+110;
  if(i===0)b+=T(8,y+8,'state starts at (0, 0); each word: halve it, add the row',{fs:12,fill:MU});
  if(i>=1&&i<=3)b+=T(8,y+8,'new state = 0.5 × old state + the word\'s row',{fs:12,fill:MU});
  if(i>=4){const sc=TY.rnn_scores,mx=4,bw=w-150;b+=T(8,y+8,'(2, 0.5) scored against each row',{fs:12,fill:MU,cls:NEW(i===4)});
    ['bone','the','dog'].forEach((wd,k)=>{const yy=y+18+k*22;b+=T(60,yy+13,wd,{fs:12.5,a:'end',w:wd==='bone'?700:400})+R(66,yy+2,bw*sc[wd]/mx,15,wd==='bone'?ST:MU,{op:wd==='bone'?.85:.45,cls:NEW(i===4)})+T(70+bw*sc[wd]/mx,yy+14,String(sc[wd]),{fs:12})})}
  if(i>=5){const yy=y+92,s1=TY.rnn_same.bone,s2=TY.rnn_same.bone_the_the;b+=T(8,yy+12,'"bone"  →  '+vec(s1),{fs:12.5,w:600,cls:'rd-new'})+T(8,yy+32,'"bone the the"  →  '+vec(s2),{fs:12.5,w:600,cls:'rd-new'})+T(8,yy+52,'same state: the reader cannot tell them apart',{fs:12,fill:'var(--bad)',w:600,cls:'rd-new'})}
  put(f,w,top+110+(i>=5?150:i>=4?92:20),b,'A state of two numbers worked by hand, step '+(i+1))}
const a1=el('l9-rnn-card')?RD.anim({card:'l9-rnn-card',ctl:'l9-rnn-ctl',n:6,ms:4400,label:'Step',list:'sx-l9-rnn',draw:rnn}):null;

// 2. linear attention two ways (stepper)
function lin(i){const f=el('l9-lin-fig');if(!f)return;const w=W(f),nw=w<470;let b='',y=8;
  const bars=(y,lab,ws,col,cur)=>{let s=T(8,y+12,lab,{fs:12,fill:MU,cls:NEW(cur)});const bw=w-150;WORDS.forEach((wd,k)=>{const yy=y+18+k*20;s+=T(52,yy+12,wd,{fs:12,a:'end'})+R(58,yy+2,Math.max(1,bw*ws[k]),13,col,{op:.8,cls:NEW(cur)})+T(62+bw*ws[k],yy+13,fx(ws[k],3),{fs:12,cls:NEW(cur)})});return s};
  b+=T(8,y+12,'"the" asks with (1, 0); scores: dog 0, bone 2, the 1',{fs:12.5,w:600});y+=24;
  if(i>=1){b+=bars(y,'softmax weights → '+vec(TY.soft_out.map(v=>+v.toFixed(3))),TY.soft_w,MU,i===1);y+=84}
  if(i>=2){b+=bars(y,'scores ÷ their sum → (1.667, 0)',TY.lin_w,ST,i===2);y+=84}
  if(i>=3){const k=Math.min(2,i-3+(i>=4?1:0)),seq=TY.lin_running,shown=i===3?[0]:[0,1,2];b+=T(8,y+12,'running sums (add v kᵀ to S, k to z)',{fs:12,fill:MU});
    const cw=(w-16)/3;shown.forEach(j=>{const x=8+j*cw,cur=(i===3&&j===0)||(i===4&&j>0);b+=R(x+3,y+20,cw-6,54,'var(--soft)',{st:j===2&&i>=5?ST:'var(--line)',rx:6,cls:NEW(cur)})+T(x+cw/2,y+36,'after '+WORDS[j],{fs:11.5,a:'middle',fill:MU,cls:NEW(cur)})+T(x+cw/2,y+52,'S '+mat(seq[j].S),{fs:nw?11:12,a:'middle',w:600,cls:NEW(cur)})+T(x+cw/2,y+68,'z '+vec(seq[j].z),{fs:nw?11:12,a:'middle',cls:NEW(cur)})});
    if(i===3)[1,2].forEach(j=>{b+=R(8+j*cw+3,y+20,cw-6,54,'none',{st:'var(--line)',d:'3 3',rx:6})});y+=84}
  if(i>=5){const r=TY.lin_read;b+=T(8,y+12,'S × (1, 0) = '+vec(r.Sq)+';  z · (1, 0) = '+fx(r.zq),{fs:12.5,cls:'rd-new'})+T(8,y+32,'answer (5, 0) / 3 = (1.667, 0): the same, from 6 numbers',{fs:12.5,w:700,fill:ST,cls:'rd-new'});y+=40}
  put(f,w,Math.max(y+6,120),b,'Linear attention worked two ways, step '+(i+1))}
const a2=el('l9-lin-card')?RD.anim({card:'l9-lin-card',ctl:'l9-lin-ctl',n:6,ms:4600,label:'Step',list:'sx-l9-lin',draw:lin}):null;

// 3. fixed decay against a gate: each word's share of the weight
function dec(){const f=el('l9-dec');if(!f)return;const w=W(f),nw=w<470,ws=TY.long_words,n=ws.length,cw=(w-16)/n,bh=90;let b='';
  [['fixed forget factor 0.5',TY.long_fixed,MU],['gate: 1 at "the", 0.5 elsewhere',TY.long_gate,ST]].forEach((r,ri)=>{const y0=8+ri*(bh+56);b+=T(8,y0+12,r[0],{fs:12.5,w:700,fill:r[2]});
    r[1].weights.forEach((v,k)=>{const x=8+k*cw,hh=bh*v/0.5,hot=ws[k]==='bone';b+=R(x+cw*0.18,y0+20+bh-hh,cw*0.64,Math.max(hh,v>0?1:0),hot?'var(--c2)':r[2],{op:hot?.95:.6})+T(x+cw/2,y0+16+bh-hh,v>0?(+(v*100).toFixed(1)).toString()+'%':'0',{fs:nw?10.5:11.5,a:'middle',w:hot?700:400})+T(x+cw/2,y0+bh+36,ws[k],{fs:nw?11:12,a:'middle',w:hot?700:400})})});
  put(f,w,8+2*(bh+56),b,'Each word\'s share of the weight at the last "the": fixed decay against a gate')}

// 4. the two forms on the toy
function par(){const f=el('l9-par');if(!f)return;const w=W(f),nw=w<500,A=TY.par_A,sc=TY.par_scores;let b='';
  const tw=nw?w-16:Math.min(300,(w-24)*0.55),cs=(tw-58)/3,top=24;b+=T(8,14,'parallel form: the whole table at once',{fs:12,fill:MU});
  WORDS.forEach((wd,j)=>{b+=T(58+j*cs+cs/2,top+12,wd,{fs:12,a:'middle',fill:MU})});
  WORDS.forEach((wd,i)=>{const y=top+18+i*34;b+=T(52,y+21,wd,{fs:12,a:'end',fill:MU});WORDS.forEach((_,j)=>{const x=58+j*cs;
    if(j>i){b+=R(x+2,y+2,cs-4,30,'var(--soft)',{op:.9})+T(x+cs/2,y+21,'masked',{fs:11,a:'middle',fill:MU})}
    else{const k=i-j,txt=k?fx(sc[i][j])+' × '+fx(0.5**k,2)+' = '+fx(A[i][j]):fx(A[i][j]);b+=R(x+2,y+2,cs-4,30,'none',{st:i===2?ST:'var(--line)',rx:4})+T(x+cs/2,y+21,txt,{fs:nw?11:(k?11:12.5),a:'middle',w:i===2?700:400})}})});
  const yb=top+18+3*34+6;b+=T(8,yb+14,'row "the": (0 × dog + 1 × bone + 1 × the) ÷ 2 = (1.5, 0)',{fs:12,w:600,fill:ST});
  const x2=nw?8:tw+24,y2=nw?yb+36:24;b+=T(x2,y2-10,'recurrent form: S and z only',{fs:12,fill:MU});
  TY.dec_running.forEach((s,k)=>{const y=y2+k*44;b+=R(x2,y,(nw?w-16:w-x2-8),38,'var(--soft)',{st:k===2?ST:'var(--line)',rx:6})+T(x2+8,y+16,'after '+WORDS[k],{fs:11.5,fill:MU})+T(x2+8,y+31,'S '+mat(s.S)+'  z '+vec(s.z),{fs:nw?11.5:12,w:600})});
  const ye=y2+3*44;b+=T(x2,ye+14,'(3, 0) ÷ 2 = (1.5, 0)',{fs:12,w:600,fill:ST});
  put(f,w,Math.max(yb+24,ye+22),b,'The parallel form and the recurrent form give the same answer on the toy')}

// 5. wren: held-out loss of each kind, three runs each, and the split by seen pairs
function wren(){const f=el('l9-wren-fig');if(!f||!D.wren)return;const w=W(f),K=D.wren.kinds,ml=nw2(w)?78:96,mr=14;let b='';
  const all=K.flatMap(k=>k.heldout),lo=Math.floor((Math.min(...all)-0.03)*20)/20,hi=Math.ceil((Math.max(...all)+0.03)*20)/20;const X=v=>ml+(v-lo)/(hi-lo)*(w-ml-mr);
  b+=T(8,14,nw2(w)?'held-out loss (lower is better)':'held-out loss per token (lower is better); dots: three runs',{fs:12,fill:MU});
  for(let v=lo;v<=hi+1e-9;v+=0.05){b+=L(X(v),22,X(v),22+K.length*26,'var(--line)',{d:'2 3'})+T(X(v),34+K.length*26,v.toFixed(2),{fs:11,a:'middle',fill:MU})}
  K.forEach((k,i)=>{const y=30+i*26;b+=T(ml-6,y+5,(nw2(w)?k.label.replace('-style',''):k.label),{fs:12,a:'end',w:k.id==='attn'?700:400});k.heldout.forEach(v=>{b+=C(X(v),y,4.5,k.id==='attn'?CA:ST,{op:.85})})});
  let y=52+K.length*26;b+=T(8,y+8,nw2(w)?'minus attention (left of 0: better)':'each kind minus attention, on new and on seen targets (left of 0: better)',{fs:12,fill:MU});
  const O=K.filter(k=>k.id!=='attn'&&k.new_each),A=K.find(k=>k.id==='attn');const dv=[];O.forEach(k=>{k.new_each.forEach(v=>dv.push(v-A.new));k.seen_each.forEach(v=>dv.push(v-A.seen))});
  const m=Math.max(0.05,...dv.map(Math.abs))*1.15,Z=v=>ml+(v+m)/(2*m)*(w-ml-mr);
  b+=L(Z(0),y+16,Z(0),y+22+O.length*34,'var(--ink)',{sw:1.2});[-0.1,-0.05,0.05,0.1].filter(v=>Math.abs(v)<m).forEach(v=>{b+=L(Z(v),y+16,Z(v),y+22+O.length*34,'var(--line)',{d:'2 3'})+T(Z(v),y+36+O.length*34,(v>0?'+':'−')+Math.abs(v).toFixed(2),{fs:11,a:'middle',fill:MU})});
  O.forEach((k,i)=>{const yy=y+28+i*34;b+=T(ml-6,yy+8,(nw2(w)?k.label.replace('-style',''):k.label),{fs:12,a:'end'});
    k.new_each.forEach(v=>{b+=C(Z(v-A.new),yy,4,MU,{op:.8})});k.seen_each.forEach(v=>{b+=C(Z(v-A.seen),yy+12,4,ST,{op:.9})})});
  b+=C(ml+4,y+46+O.length*34,4,MU)+T(ml+12,y+50+O.length*34,'new targets',{fs:11.5})+C(ml+110,y+46+O.length*34,4,ST)+T(ml+118,y+50+O.length*34,'seen targets',{fs:11.5});
  put(f,w,y+60+O.length*34,b,'Held-out loss of wren with attention and with fixed-size layers, and the difference on new and seen targets');return;
  put(f,w,y+24+K.length*38,b,'Held-out loss of wren with attention and with fixed-size layers')}
const nw2=w=>w<470;

// 6. Pythia against Mamba: copying a repeated random text
function copy(){const f=el('l9-copy');if(!f||!D.copy)return;const w=W(f),h=Math.round(Math.min(280,w*0.6)),ml=44,mr=14,mt=24,mb=40,M=D.copy.models,Ls=D.copy.copy_lengths;let b='';
  const X=L=>ml+(Math.log2(L)-Math.log2(Ls[0]))/(Math.log2(Ls[Ls.length-1])-Math.log2(Ls[0]))*(w-ml-mr),Y=a=>mt+(1-a)*(h-mt-mb);
  [0,0.25,0.5,0.75,1].forEach(v=>{b+=L(ml,Y(v),w-mr,Y(v),'var(--line)',{d:'2 3'})+T(ml-5,Y(v)+4,(v*100)+'%',{fs:11,a:'end',fill:MU})});
  Ls.forEach(Lx=>{b+=T(X(Lx),h-mb+15,String(Lx),{fs:11,a:'middle',fill:MU})});b+=T(ml+(w-ml-mr)/2,h-6,'length of the random text, in tokens (it is then repeated)',{fs:11.5,a:'middle',fill:MU});
  b+=T(8,14,'share of the second copy predicted exactly; dots: 20 texts each',{fs:12,fill:MU});
  M.forEach((m,mi)=>{const col=mi?ST:CA;m.copy.forEach(c=>{c.acc_each.forEach(a=>{b+=C(X(c.L)+(mi?3:-3),Y(a),2.2,col,{op:.35})})});
    b+=P(m.copy.map(c=>[X(c.L),Y(c.acc)]),col,{sw:2.5});m.copy.forEach(c=>{b+=C(X(c.L),Y(c.acc),3.5,col)});
    if(m.story)b+=P(m.story.map(c=>[X(c.L),Y(c.acc)]),col,{sw:2,d:'5 4'});
    const lc=m.copy.find(c=>c.L===256)||m.copy[m.copy.length-1];b+=mi?T(X(lc.L)+8,Y(lc.acc)-6,m.label+', random',{fs:12,w:700,fill:col}):T(X(lc.L)-8,Y(lc.acc)+20,m.label+', random',{fs:12,a:'end',w:700,fill:col});
    if(m.story){const ls=m.story[m.story.length-1];b+=T(X(ls.L)-4,Y(ls.acc)+(mi?16:-8),'stories',{fs:11.5,a:'end',fill:col})}});
  put(f,w,h,b,'Pythia-160M and Mamba-130M copying a repeated random text')}

function all(){grow();dec();par();wren();copy();if(a1)a1.redraw();if(a2)a2.redraw()}
RD.onRender(all);RD.onResize(all);all();
})();
