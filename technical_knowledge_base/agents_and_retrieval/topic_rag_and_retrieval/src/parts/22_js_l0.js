// ---- lesson 0: the figures of the Reading tab. Every number is checked against lesson0/out/l0.json and world/numbers.json by lesson0/check_lesson.py ----
(function(){
const el=id=>document.getElementById(id);if(!el('l0-bf'))return;
const W=e=>Math.min(680,RD.width(e)),t=RD.t,MU='var(--mute)',INK='var(--ink)';
const rect=(x,y,w,h,c,o)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+h.toFixed(1)+'" rx="'+((o&&o.r)||5)+'" fill="'+c+'"'+(o&&o.a||'')+'/>';
RGW.draw(document.createElement('div'),'claim',{name:'self-harm'});   // the world's stylesheet, for the prompts that make_static.mjs wrote as HTML

// 3. four counts, one after the other; the rows still to come are empty outlines
// name, right verdicts, colour, step it appears; the last two numbers: of these supported and contradicted (shown at the split)
const N=188,BAR=[['From memory',106,'var(--c4)',0],['With three passages',125,'var(--c5)',0],['Always says "Supported"',124,'var(--mute)',1,124,0],['From memory, must choose',141,'var(--c4)',2,103,38],['With passages, must choose',150,'var(--c5)',2,99,51]];
const SAY=['106 of 188 from memory, 125 with passages.','Reading nothing and always saying "Supported": 124.','Without "Unable to answer": 141 from memory, 150 with passages.','The same totals, split: supported claims (plain) and contradicted claims (striped). 38 became 51, and 103 became 99.'];
function bars(i){const e=el('l0-bf'),w=W(e),rh=50,h=BAR.length*rh+6;let s='<defs><pattern id="l0-st" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2.4" height="6" fill="var(--card)"/></pattern></defs>';
  BAR.forEach(([n,v,c,at,a,b],k)=>{const y=k*rh,on=i>=at,sp=i===3&&a!==undefined,L=w-46,q=i===at||(i===3&&sp)?' class="rd-new"':'';
    s+=t(0,y+15,n,{fs:13.5,w:i===at?700:500,fill:on?INK:MU})+rect(0,y+22,L,16,'var(--soft)',{a:' stroke="var(--line)"'+(on?'':' stroke-dasharray="4 4"')});
    if(on)s+='<g'+q+'>'+rect(0,y+22,L*v/N,16,c)+(sp?(b?rect(L*a/N,y+22,L*b/N,16,'url(#l0-st)')+'<line x1="'+L*a/N+'" x2="'+L*a/N+'" y1="'+(y+20)+'" y2="'+(y+40)+'" stroke="var(--ink)" stroke-width="2"/>':'')+t(w-48,y+15,a+' + '+b,{a:'end',fs:13,w:700,fill:INK}):'')+t(w-40,y+35,v,{fs:15,w:700,fill:INK})+'</g>'});
  if(i===1||i===2){const x=(w-46)*124/N;s+='<line x1="'+x+'" y1="18" x2="'+x+'" y2="'+(h-4)+'" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="3 3"/>'}
  e.innerHTML=RD.svg(w,h,s,'Right verdicts out of 188. '+SAY.slice(0,i+1).join(' '));el('l0-bn').textContent=SAY[i]}

// 4. how often wren abstains, on the claims with and without a verdict
const UN=[['From memory',[['188 claims with a verdict',57,188],['112 claims without',40,112]]],['With passages, without the instruction',[['188 claims with a verdict',30,188],['112 claims without',78,112]]],['With passages and the instruction',[['188 claims with a verdict',42,188],['112 claims without',87,112]]]];
function unable(){const e=el('l0-uf'),w=W(e);let s='',y=0;
  UN.forEach(([n,rs])=>{s+=t(0,y+16,n,{fs:14.5,w:700,fill:INK});y+=24;
    rs.forEach(([a,k,m],j)=>{const L=w-52;s+=t(0,y+14,a+': '+k+' of '+m,{fs:13,fill:INK})+rect(0,y+20,L,18,'var(--soft)',{a:' stroke="var(--line)"'})+rect(0,y+20,L*k/m,18,j?'var(--acc)':'var(--dim)',{a:' stroke="var(--mute)" stroke-width=".8"'})+t(w-44,y+34,Math.round(100*k/m)+'%',{fs:15,w:700,fill:INK});y+=48});y+=14});
  e.innerHTML=RD.svg(w,y-10,s,'Share of claims on which wren abstains. From memory 30% and 36%; with passages but without the instruction 16% and 70%; with both 22% and 78%.')}

// 8. one square per claim
const HALF=[['Found: a marked abstract is in the prompt, 167',[['good',118],['un',28],['bad',21]]],['Missed: no marked abstract in the prompt, 21',[['good',7],['un',14]]]];
function waffle(){const e=el('l0-wf'),w=W(e),n=w<420?16:21,g=4,z=Math.min(26,(w-g*(n-1))/n);let s='',y=0;
  HALF.forEach(([name,gs])=>{s+=t(0,y+15,name,{fs:w<360?12:13.5,w:700,fill:INK});y+=26;let i=0;
    gs.forEach(([k,m])=>{for(let j=0;j<m;j++,i++){const x=(i%n)*(z+g),v=y+Math.floor(i/n)*(z+g);s+=rect(x,v,z,z,k==='un'?'var(--card)':'var(--'+k+')',{r:4,a:k==='un'?' stroke="var(--mute)" stroke-width="1.4"':''})+(k==='good'?'':t(x+z/2,v+z/2+4,k==='bad'?'×':'?',{a:'middle',fs:12,w:700,fill:k==='bad'?'var(--card)':MU}))}});
    y+=Math.ceil(i/n)*(z+g)+16});
  e.innerHTML=RD.svg(w,y-12,s,'188 squares. Found 167: 118 right, 28 unable, 21 wrong. Missed 21: 7 right, 14 unable.')}

// 9. the path: two lanes and what stands around them; later steps are faint until their turn
function path(i){const e=el('l0-pf'),w=W(e),g=w<460?26:54,lw=(w-g)/2,R=lw+g,bh=46,gap=22,Y=k=>38+k*(bh+gap),small=w<460;let s='';
  const box=(x,k,a,b,st,c)=>{const on=i===st,past=i>st||i===6;return '<g opacity="'+(on||past?1:.3)+'"'+(on?' class="rd-new"':'')+'>'+rect(x+1,Y(k),lw-2,bh,on?'var(--acc2)':'var(--card)',{r:8,a:' stroke="'+(on?'var(--acc)':'var(--line)')+'" stroke-width="'+(on?2:1.3)+'"'})+t(x+lw/2,Y(k)+(b?19:28),a,{a:'middle',fs:small?12.5:14,w:600,fill:INK})+(b?t(x+lw/2,Y(k)+36,b,{a:'middle',fs:small?11:12,fill:MU}):'')+'</g>'};
  const line=(x1,y1,x2,y2)=>{const a=Math.atan2(y2-y1,x2-x1),p=d=>(x2-7*Math.cos(a+d)).toFixed(1)+','+(y2-7*Math.sin(a+d)).toFixed(1);return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="var(--mute)" stroke-width="1.5"/><polygon points="'+x2+','+y2+' '+p(.45)+' '+p(-.45)+'" fill="var(--mute)"/>'},down=(x,k)=>line(x+lw/2,Y(k)+bh+2,x+lw/2,Y(k+1)-2);
  s+=t(lw/2,14,small?'Once per document':'Once, for each document',{a:'middle',fs:13,w:700,fill:INK})+t(R+lw/2,14,'For every question',{a:'middle',fs:13,w:700,fill:INK});
  [['Documents','',0],['Text','lesson 10',0],['Passages','lesson 11',0],['Index','lessons 1, 3 to 6',1]].forEach(([a,b,st],k)=>{s+=box(0,k,a,b,st)+(k<3?down(0,k):'')});
  const Q=[['Question','reworded: lesson 12',2],['Search','lessons 1, 3, 5, 6, 9',3],['Lists joined','lesson 7',4],['Best on top','lesson 8',4],['Prompt and answer','lesson 13',5]];Q.forEach(([a,b,st],k)=>{s+=box(R,k,a,b,st)+(k<4?down(R,k):'')});
  s+=t(lw/2,Y(4)+14,'above: finding',{a:'middle',fs:12.5,w:600,fill:MU})+t(lw/2,Y(4)+33,'this row: answering →',{a:'middle',fs:12.5,w:600,fill:MU});
  s+=line(lw+2,Y(3)+10,R-2,Y(1)+bh-8);
  const ay=Y(4)+bh+14,A=[['Judging a search','2'],['The model searches','14, 15'],['Read it all','16'],['Graphs, tables','17, 18'],['Kept right','19'],['Fast, affordable','20']],n=small?2:3,cw=(w-8*(n-1))/n,ch=40,on=i===6;
  s+='<g opacity="'+(on?1:.3)+'">'+t(0,ay+12,'Around the path',{fs:13,w:700,fill:INK});A.forEach(([a,b],k)=>{const x=(k%n)*(cw+8),y=ay+22+Math.floor(k/n)*(ch+8);s+=rect(x+1,y,cw-2,ch,on?'var(--acc2)':'var(--card)',{r:8,a:' stroke="'+(on?'var(--acc)':'var(--line)')+'"'})+t(x+cw/2,y+17,a,{a:'middle',fs:small?12:13,w:600,fill:INK})+t(x+cw/2,y+33,(b.includes(',')?'lessons ':'lesson ')+b,{a:'middle',fs:11.5,fill:MU})});s+='</g>';
  const h=ay+22+Math.ceil(6/n)*(ch+8);e.innerHTML=RD.svg(w,h,s,'The path from documents to a cited answer, each part with its lesson')}

const still=()=>{unable();waffle()};still();RD.onRender(still);
const b=RD.anim({card:'l0-bc',ctl:'l0-bk',n:4,ms:5600,label:'Step of the count',list:'sx-l0-b',draw:bars}),p=RD.anim({card:'l0-pc',ctl:'l0-pk',n:7,ms:5000,label:'Step of the path',list:'sx-l0-p',draw:path});
RD.onResize(()=>{still();b.redraw();p.redraw()});
})();
