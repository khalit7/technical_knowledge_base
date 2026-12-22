// ---- Lesson 0 (Reading tab): the figures. Drawings by MLW (world/world_draw.js); the eight and the five messages are MLW.DATA; the trained numbers
// come from L0D (22_js_l0_data.js, written by src/lesson0/l0_numbers.py).
(function(){
const D=window.MLW,G=window.L0D;if(!D||!G||!document.getElementById('l0-mf'))return;
D.style();
const el=id=>document.getElementById(id),W=e=>Math.max(250,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e)))),old=D.DATA.messages,neu=D.DATA.newMessages;
const plane=(id,o)=>{const e=el(id);e.innerHTML=D.plane(Object.assign({width:W(e)},o))};
const sc=w=>(h,m)=>w[0]*h+w[1]*m+w[2];

// 2. one adjustable number
const list=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a[a.length-1];
function cut(){const c=+el('l0-mr').value,bad=old.filter(m=>(m.hours>=c)!==!!m.urgent),miss=bad.filter(m=>m.urgent).map(m=>m.who),fa=bad.filter(m=>!m.urgent).map(m=>m.who);
  el('l0-mv').textContent=c;plane('l0-mf',{boundary:h=>h-c+.5,mistakes:true,label:'The eight messages and the rule: urgent from '+c+' hours'});
  el('l0-mn').innerHTML='<b>'+bad.length+(bad.length===1?' mistake.':' mistakes.')+'</b> '+(fa.length?'Called urgent but was not: '+list(fa)+'. ':'')+(miss.length?'Urgent but missed: '+list(miss)+'.':'')}
el('l0-mr').addEventListener('input',cut);

// 2b. the first guess as a line, with the two places of the text; dashed: 1 point an hour
function geo(e,xr,yr){const w=W(e),pw=w-54,ph=Math.min(330,Math.max(210,w*.5));return{X:v=>44+(v-xr[0])/(xr[1]-xr[0])*pw,Y:v=>32+ph-(v-yr[0])/(yr[1]-yr[0])*ph}}   // the plane's own scales (world_draw.js, plane)
const over=(id,g)=>{const s=el(id).querySelector('svg');s.insertAdjacentHTML('beforeend',g)};
function guess(){const xr=[0,18],yr=[-.5,3.9];plane('l0-gf',{xr,yr,boundary:sc(G.w[0]),mistakes:true,boundary2:sc([1,1,-7]),label:'The first guess as a line: score 0 at 14 hours with 0 marks and at 10 hours with 2 marks'});
  const q=geo(el('l0-gf'),xr,yr);over('l0-gf',[[14,0],[10,2]].map(p=>{const x=q.X(p[0]),y=q.Y(p[1]);return'<g class="l0-x"><path d="M'+(x-6)+' '+(y-6)+'l12 12m0 -12l-12 12" stroke="var(--ink)" stroke-width="2.6" fill="none"/>'+D.text(x+12,y-1,p[0]+' h, '+p[1]+(W(el('l0-gf'))>480?' marks':''),{fs:12,w:600})+'</g>'}).join(''))}

// 3. what each message costs the first guess
function loss(){const e=el('l0-lf');e.innerHTML=D.bars({width:W(e),names:old.map(m=>m.who),series:[{name:'',values:G.losses,color:'var(--bad)'}],label:'Loss of each message under the first guess'})}

// 4. training: the first guess, one update, 20,000 updates
const T=[[G.w[0],'Loss 0.678, three mistakes.'],[G.w[1],'Loss 0.319, one mistake.'],[G.w[20000],'Loss 0.258, two mistakes.'],[G.w[20000],'Not urgent, urgent, not urgent: no line gets all three.']];
const an=RD.anim({card:'l0-tc',ctl:'l0-tk',n:4,ms:6000,label:'Stage of training',list:'sx-l0-t',draw(i){const s=T[i],w=s[0];
  plane('l0-tf',Object.assign({boundary:sc(w),mistakes:true,label:'The trained line, stage '+(i+1)},i===1||i===2?{boundary2:sc(T[i-1][0]),boundary2Label:'before'}:{}));
  el('l0-tn').innerHTML='<b>'+s[1]+'</b>'+(i===1||i===2?' The dashed line is the one before.':'');
  if(i===3){const q=geo(el('l0-tf'),[0,10.5],[-.5,3.9]);over('l0-tf','<rect class="l0-row" x="'+(q.X(3)-18)+'" y="'+(q.Y(1)-30)+'" width="'+(Math.min(q.X(10.4),q.X(8)+64)-q.X(3)+18)+'" height="62" rx="10" fill="none" stroke="var(--c4)" stroke-width="2.2"/>')}}});

// 6. the lookup table's points, and the trained line on the new messages
const pt=(m,o)=>Object.assign({x:m.hours,y:m.marks,urgent:m.urgent,label:m.who},o);
function mem(){plane('l0-kf',{points:old.map(m=>pt(m)).concat(neu.map(m=>pt(m,{faded:true,label:m.who+'?'}))),label:'Eight stored messages and five new ones between them'});
  plane('l0-nf',{points:neu.map(m=>pt(m)),boundary:sc(G.w[20000]),mistakes:true,label:'The five new messages and the trained line'})}

// 7. who sees which messages
function held(){const e=el('l0-hf'),w=Math.min(560,W(e)),x=(w-W(e))/2,L=w*.27,R=w*.75,bw=Math.min(210,w*.42),t=D.text,A=D.arrow;
  const box=(cx,y,h,c,a,b,b2)=>'<rect x="'+(cx-bw/2)+'" y="'+y+'" width="'+bw+'" height="'+h+'" rx="9" fill="'+c+'" fill-opacity=".13" stroke="'+c+'" stroke-width="1.6"/>'+t(cx,y+20,a,{a:'middle',fs:13,w:600})+(b?t(cx,y+37,b,{a:'middle',fs:12}):'')+(b2?t(cx,y+53,b2,{a:'middle',fs:12}):'');
  const top=w-20,s=.7;let g='<rect x="10" y="22" width="'+(top*s-2)+'" height="30" rx="6" fill="var(--c1)" fill-opacity=".3" stroke="var(--c1)"/><rect x="'+(10+top*s+2)+'" y="22" width="'+(top*(1-s)-2)+'" height="30" rx="6" fill="var(--c3)" fill-opacity=".3" stroke="var(--c3)"/>'+
    t(w/2,14,'6,000 marked messages',{a:'middle',fs:13,w:600})+t(10+top*s/2,42,'about 4,220',{a:'middle',fs:12.5})+t(10+top*(s+(1-s)/2),42,'about 1,780',{a:'middle',fs:12.5})+
    A(L,54,L,82,'var(--mute)',1.6)+A(R+w*.06,54,R,82,'var(--mute)',1.6)+
    box(L,84,60,'var(--c1)','Training messages','clues and labels','are both shown')+box(R,84,60,'var(--c3)','Hidden messages','only the clues','are shown')+
    A(L,146,L,176,'var(--mute)',1.6)+box(L,178,46,'var(--c1)','The model','its numbers are set')+
    A(L+bw/2+2,201,R-bw/2-3,201,'var(--mute)',1.6)+A(R,146,R,176,'var(--mute)',1.6)+box(R,178,46,'var(--c3)','Its predictions','for hidden messages')+
    A(R,226,R,254,'var(--mute)',1.6)+box(R,256,46,'var(--good)','Compare with labels','and count: share right');
  e.innerHTML=D.svg(w,308,g,'Marked messages are split: training messages set the model, hidden ones judge it')}

// 9. points won over the cheapest answer
function won(){const e=el('l0-pf');e.innerHTML=D.bars({width:W(e),digits:1,names:['the line','small network','boosted trees','best possible'],series:[{name:'',values:G.won,color:'var(--c1)'}],label:'Percentage points over always not urgent'})}

const all=()=>{cut();guess();loss();mem();held();won()};
RD.onRender(all);RD.onResize(()=>{all();an.redraw()});all();
// a part in the strip opens its card on the course map, from any tab
el('l0-strip').addEventListener('click',e=>{const a=e.target.closest('a');if(!a)return;e.preventDefault();
  const t=el(a.getAttribute('href').slice(1)),b=document.querySelector('#tabs button[data-t="t-read"]');if(b.getAttribute('aria-selected')!=='true')b.click();t.scrollIntoView({block:'start'})});
})();
