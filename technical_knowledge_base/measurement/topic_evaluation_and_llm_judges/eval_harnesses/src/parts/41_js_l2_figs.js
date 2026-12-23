// ---- Lesson 2 (Reading tab): robin's figures. Data: window.EH2 (40_js_l2_data.js, written by src/lesson2/make_data.py). ----
// Static SVG and HTML figures sized from their card's measured width; redrawn when the Reading tab opens and on resize.
(function(){
const D=window.EH2;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="3" paint-order="stroke"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?2:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+'/>'};
const Ln=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="ev-figsvg" ')};
window.EH2F={T,R,Ln,put,W,r1};

// Hero: robin-dpo under four request formats and three reading rules, bars on a 0..1 axis
function hero(){const f=el('eh-hero');if(!f)return;const w=W(f),nw=w<470,lw=nw?118:150,x0=lw,x1=w-(nw?8:12),rowH=nw?40:30;let b='',y=6;
  const X=v=>x0+(x1-x0)*v;
  const group=(title,rows,col)=>{b+=T(0,y+12,title,{fs:12.5,w:600});y+=22;
    rows.forEach((r,i)=>{const bh=14;b+=T(0,y+11,r.label,{fs:12});b+=R(x0,y,x1-x0,bh,'var(--soft)',{rx:3})+R(x0,y,X(r.score)-x0,bh,col,{rx:3,op:i?0.75:1});
      const v=r.s||r.score.toFixed(3);
      const lab=v+(r.p?'  ('+(r.p.diff>0?'+':'')+r.p.diff+'; '+r.p.lo+' to '+r.p.hi+')':'');
      if(nw){b+=T(x0+3,y+bh+13,lab,{fs:11,fill:'var(--mute)'})}else{const inside=X(r.score)-x0>170;b+=T(inside?X(r.score)-5:X(r.score)+5,y+11,lab,{fs:11.5,a:inside?'end':'start',fill:inside?'var(--card)':'var(--ink)',w:inside?600:400})}
      y+=rowH});y+=8};
  group('How the request is written (answers drawn on the CPU)',D.hero.formats,'var(--c1)');
  group("How lesson 1's 800 answers are read",D.hero.rules,'var(--c4)');
  b+=Ln(x0,y-4,x1,y-4,'var(--mute)');[0,0.25,0.5,0.75,1].forEach(v=>{b+=Ln(X(v),y-4,X(v),y,'var(--mute)')+T(X(v),y+12,v.toFixed(2),{fs:11,a:v===0?'start':v===1?'end':'middle',fill:'var(--mute)'})});
  put(f,w,y+16,b,'robin-dpo: scores under four request formats and three reading rules')}

// Token strips for held-out request 0 in each template
function toks(){if(!window.LTWD)return;['chat','reversed','caps','nochat','chat2'].forEach(k=>{const f=el('eh-tok-'+k),t=D.tokens[k.replace('2','')];if(f&&t)f.innerHTML=LTWD.tokenStrip({tokens:t})})}

// Two answers read by three rules (per-word readings computed in Python on the full answer: src/lesson2/rules.py)
const RN={exact:'Exact word',world:"Course's rule",substring:'Anywhere'};
function rulecards(){const f=el('eh-rules');if(!f||!window.LTWD)return;let h='';
  D.rules_examples.forEach(e=>{h+=LTWD.sampleCard({model:'robin-dpo',prompt:'Words: '+e.words.join(', '),words:[],text:e.text,note:'request '+e.request+', answer '+e.answer})
    .replace(/<div class="tx">([\s\S]*?)<\/div>/,(m,body)=>{const fs=e.words.map(w=>LTWD.forms(w));
      return '<div class="tx">'+body.replace(/[A-Za-z']+/g,x=>{const l=x.toLowerCase();return fs.some(s=>s.has(l))?'<mark class="u">'+x+'</mark>':x})+'</div>'});
    h+='<div class="tw"><table class="ev-t ev-tight" style="margin:4px 0 14px"><thead><tr><th>Rule</th>'+e.words.map(w=>'<th>'+esc(w)+'</th>').join('')+'<th>Verdict</th></tr></thead><tbody>';
    // the per-word readings are computed on the full answer, as the rules read it
    ['exact','world','substring'].forEach(r=>{const v=e.verdict[r];
      h+='<tr><td>'+RN[r]+'</td>'+e.words.map((w,i)=>{const ok=e.per[r][i];return '<td class="'+(ok?'ok':'no')+'">'+(ok?'found':'not found')+'</td>'}).join('')+'<td class="'+(v?'ok':'no')+'">'+(v?'1':'0')+'</td></tr>'});
    h+='</tbody></table></div>'});
  f.innerHTML=h}

function all(){hero();toks();rulecards()}
RD.onRender(all);RD.onResize(all);
})();
