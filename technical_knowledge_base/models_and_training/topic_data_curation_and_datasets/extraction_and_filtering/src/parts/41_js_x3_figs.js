// ---- Lesson 3 figures (Reading tab): the page's WET lines, its tree as boxes, the evidence table, trafilatura's steps,
// the three texts line by line, the recipes' overlap, structure survival, and the runs. Data: window.X3D (22_js_x3_data.js).
(function(){
  const D=window.X3D;if(!D||!document.getElementById('x3-f0'))return;
  const $=id=>document.getElementById(id),esc=RD.esc,W=el=>RD.width(el);
  const n0=x=>Number(x).toLocaleString('en-GB');
  const PAGEK='page text';
  const KN={'title':'title','cookie notice':'cookie notice','menu':'menu (twice)','site banner':'banner','headings':'breadcrumbs','page text':'page text','links to other pages':'links to other pages','footer':'footer'};
  const txt=(x,y,s,o)=>'<text x="'+x+'" y="'+y+'"'+(o||'')+'>'+esc(s)+'</text>';
  const lines=D.page.wet;  // [kind, line]
  // runs of the same kind (for band labels)
  function bands(){const b=[];lines.forEach((l,i)=>{const k=l[0];if(b.length&&b[b.length-1].k===k)b[b.length-1].n++;else b.push({k,i,n:1})});return b}
  // F0: the 93 lines as bars
  function f0(){const el=$('x3-f0');const w=W(el),nar=w<520,lab=nar?150:170,rh=nar?4.2:4.6,top=4,h=top+lines.length*rh+6,bw=w-lab-8;
    const mx=Math.max(...lines.map(l=>l[1].length));let s='';
    lines.forEach((l,i)=>{const len=Math.max(2,Math.min(bw,bw*Math.sqrt(l[1].length/mx)));const pg=l[0]===PAGEK;
      s+='<rect x="'+lab+'" y="'+(top+i*rh)+'" width="'+len.toFixed(1)+'" height="'+(rh-1.1)+'" rx="1" fill="'+(pg?'var(--acc)':'var(--dim)')+'"><title>'+(i+1)+': '+esc(l[1].slice(0,90))+'</title></rect>'});
    let lastY=-99;bands().forEach(b=>{const y=top+b.i*rh,hh=b.n*rh;if(hh<9&&b.n<2&&b.k!=='title')return;
      const ly=Math.max(y+Math.min(hh,24)/2+4,lastY+14);lastY=ly;
      s+='<line x1="'+(lab-6)+'" x2="'+(lab-6)+'" y1="'+(y+1)+'" y2="'+(y+hh-1)+'" stroke="'+(b.k===PAGEK?'var(--acc)':'var(--mute)')+'" stroke-width="2"/>';
      s+=txt(lab-10,ly,(KN[b.k]||b.k)+' ('+b.n+')',' text-anchor="end" font-size="12" fill="'+(b.k===PAGEK?'var(--acc)':'var(--mute)')+'"'+(b.k===PAGEK?' font-weight="600"':''))});
    el.innerHTML=RD.svg(w,h,s,'The page\'s 93 WET lines by kind')}
  // the tree as nested boxes (F1, F3)
  const B={};D.page.blocks.forEach(b=>B[b.name]=b);
  const TREE=[['div.storage (cookie bar)',['cookie notice','cookie button']],['header (two menus)',['phone menu','wide-screen menu']],
    ['div.previous (the middle of the screen)',['site banner','title','breadcrumbs','introduction','step headings','figures and captions','step paragraphs','next-page teaser','side menu','downloads']],['footer.ftr',['footer']]];
  const ISPAGE=n=>['introduction','step headings','figures and captions','step paragraphs'].includes(n);
  function boxes(el,state,opt){opt=opt||{};const w=W(el),nar=w<520,rh=nar?27:25,pad=8,gh=22;let y=4,s='';
    TREE.forEach(([g,kids])=>{const gy=y,hh=gh+kids.length*rh+pad;const gs=state&&state.group?state.group(g):null;
      s+='<rect x="1" y="'+gy+'" width="'+(w-2)+'" height="'+hh+'" rx="8" fill="'+(gs==='del'?'color-mix(in srgb,var(--bad) 10%,transparent)':'none')+'" stroke="'+(gs==='del'?'var(--bad)':'var(--line)')+'" stroke-width="'+(gs==='del'?1.6:1)+'"/>';
      s+=txt(10,gy+15,(gs==='del'?'✗ ':'')+g,' font-size="12" font-weight="600" fill="'+(gs==='del'?'var(--bad)':'var(--mute)')+'"');
      kids.forEach((k,j)=>{const b=B[k],by=gy+gh+j*rh,st=state?state.block(k):null;const pg=ISPAGE(k);
        let fill=pg?'color-mix(in srgb,var(--acc) 16%,transparent)':'var(--soft)',stroke=pg?'var(--acc)':'var(--line)',mark='',col='var(--ink)',dash='';
        if(st==='del'||st==='drop'){fill='color-mix(in srgb,var(--bad) 13%,transparent)';stroke='var(--bad)';mark='✗ ';col='color-mix(in srgb,var(--bad) 75%,var(--ink))';if(st==='drop')dash=' stroke-dasharray="4 3"'}
        else if(st==='kept'){fill='color-mix(in srgb,var(--good) 18%,transparent)';stroke='var(--good)';mark='✓ '}
        else if(st==='part'){fill='color-mix(in srgb,var(--good) 9%,transparent)';stroke='var(--good)';mark='◐ ';dash=' stroke-dasharray="4 3"'}
        else if(st==='dim'){fill='none';stroke='var(--line)';col='var(--mute)'}
        s+='<rect class="'+(opt.fwd&&st&&st!=='dim'?'rd-new':'')+'" x="12" y="'+by+'" width="'+(w-24)+'" height="'+(rh-4)+'" rx="5" fill="'+fill+'" stroke="'+stroke+'"'+dash+'/>';
        const right=(b.elements>1?b.elements+' × ':'')+n0(b.chars)+' ch';
        const tag=nar?'':'  '+b.tag;
        s+=txt(20,by+(rh-4)/2+4.5,mark+k+tag,' font-size="12" fill="'+col+'"'+(pg?' font-weight="600"':''));
        s+=txt(w-20,by+(rh-4)/2+4.5,right,' font-size="12" text-anchor="end" fill="var(--mute)"')});
      y+=hh+6});
    el.innerHTML=RD.svg(w,y,s,opt.label||'The page as its tree')}
  function f1(){boxes($('x3-f1'),null,{label:'The page as its tree of text-holding branches'})}
  // F2: evidence table
  function f2(){const r=D.page.blocks.map(b=>'<tr><td>'+esc(b.name)+'</td><td><code>'+esc(b.tag)+'</code></td><td class="n">'+n0(b.chars)+'</td><td class="n">'+b.link_density.toFixed(2)+'</td><td class="'+(ISPAGE(b.name)?'ok':'ct')+'">'+(ISPAGE(b.name)?'page':'site')+'</td></tr>').join('');
    $('x3-f2').innerHTML='<div class="tw"><table class="x3-t x3-tbl-mini"><tr><th>Branch</th><th>tag.class</th><th class="n">chars</th><th class="n">link density</th><th>lesson 1</th></tr>'+r+'</table></div>'}
  // F3: trafilatura step by step
  const DEL2=['cookie button','phone menu','wide-screen menu','figures and captions','footer'];
  const KEEP5=['cookie notice','introduction','step paragraphs'],PART5=['next-page teaser'],DROP5=['site banner','title','breadcrumbs','step headings','side menu','downloads'];
  const ST=D.page.steps,sb=n=>ST.find(x=>x.step===n);
  const CAP=[()=>'Step 1. Parsed: '+n0(sb('parse').elements)+' elements, '+n0(sb('parse').chars)+' characters. Blue boxes are the page\'s own text (lesson 1\'s marks).',
    ()=>'Step 2. Deleted by tag name (red, ✗): the two menus, the footer, the '+sb('clean').deleted.figure+' figures and the cookie button. '+n0(sb('clean').elements)+' elements, '+n0(sb('clean').chars)+' characters left.',
    ()=>'Step 3. Tags renamed to trafilatura\'s own short list: '+n0(sb('convert').elements)+' elements. Nothing removed that holds text.',
    ()=>'Step 4. No box matches any of the '+sb('main block').n_patterns+' lists of name patterns: "previous" is not one of them. Nothing found.',
    ()=>'Step 5. Fallback: paragraphs collected anywhere (green, ✓): '+n0(sb('wild text').chars)+' characters. Headings, lists and the banner (dashed red) are not kept; two of the teaser\'s four lines are (◐).',
    ()=>'Step 6. readability, the second opinion, finds '+n0(sb('second opinion').readability_chars)+' characters against '+n0(sb('second opinion').own_chars)+': not more than twice as much, so trafilatura keeps its own.',
    ()=>'Step 7. Written one line per element: '+sb('output').lines+' lines, '+n0(sb('output').chars)+' characters.'];
  function stateAt(i){return {group:g=>(i>=1&&(g.startsWith('header')||g.startsWith('footer')))?'del':null,
    block:k=>{if(i>=1&&DEL2.includes(k))return 'del';if(i<4)return null;if(KEEP5.includes(k))return 'kept';if(PART5.includes(k))return 'part';if(DROP5.includes(k))return 'drop';return null}}}
  let A3=null;
  function f3draw(i){boxes($('x3-f3'),stateAt(i),{fwd:$('x3-f3-card').classList.contains('rd-fwd'),label:'trafilatura step '+(i+1)});$('x3-f3-cap').textContent=CAP[i]();$('x3-f3-cap').classList.add('an-cap')}
  if($('x3-f3-card'))A3=RD.anim({card:'x3-f3-card',ctl:'x3-f3-ctl',n:7,draw:f3draw,ms:4800,label:'trafilatura step',list:'sx-traf'});
  // F4: the 93 lines three ways
  function f4(){const el=$('x3-f4');const w=W(el),nar=w<520,lab=nar?140:160,rh=nar?4.4:4.8,top=26,cw=Math.min(90,(w-lab-10)/3),h=top+lines.length*rh+8;
    const cols=[['WET',lines.map(()=>true)],['trafilatura',D.page.traf_kept],['resiliparse',D.page.resi_kept]];let s='';
    cols.forEach((c,j)=>{const x=lab+j*(cw+4);s+=txt(x+cw/2,16,c[0],' font-size="12" text-anchor="middle" font-weight="600"');
      const kept=c[1].filter(Boolean).length;
      lines.forEach((l,i)=>{const on=c[1][i],pg=l[0]===PAGEK;s+='<rect x="'+x+'" y="'+(top+i*rh)+'" width="'+cw+'" height="'+(rh-1.1)+'" fill="'+(on?(pg?'var(--acc)':'var(--mute)'):'none')+'" stroke="'+(on?'none':'var(--line)')+'" stroke-width=".6"><title>'+(i+1)+': '+esc(l[1].slice(0,80))+(on?' (kept)':' (not kept)')+'</title></rect>'});
      s+=txt(x+cw/2,h-1,'',' font-size="11"')});
    let lastY=-99;bands().forEach(b=>{const y=top+b.i*rh,hh=b.n*rh;if(hh<9&&b.k!=='title')return;
      const ly=Math.max(y+Math.min(hh,24)/2+4,lastY+14);lastY=ly;
      s+=txt(lab-8,ly,(KN[b.k]||b.k),' text-anchor="end" font-size="12" fill="'+(b.k===PAGEK?'var(--acc)':'var(--mute)')+'"')});
    el.innerHTML=RD.svg(w,h,s,'The 93 WET lines, kept by each extractor')}
  // horizontal bars helper
  function hbars(el,rows,o){o=o||{};const w=W(el),nar=w<520,lab=nar?118:o.lab||190,rh=26,vw=nar?62:78,bw=w-lab-vw-8,mx=o.max||Math.max(...rows.map(r=>r.v));let s='',y=4;
    rows.forEach(r=>{if(r.head){s+=txt(0,y+15,r.head,' font-size="12" font-weight="600"');y+=22;return}
      const len=mx?bw*r.v/mx:0;s+=txt(lab-8,y+rh/2+4,r.name,' font-size="12" text-anchor="end"');
      s+='<rect x="'+lab+'" y="'+(y+4)+'" width="'+Math.max(1,len).toFixed(1)+'" height="'+(rh-8)+'" rx="3" fill="'+(r.color||'var(--acc)')+'"/>';
      s+=txt(lab+len+6,y+rh/2+4,r.label,' font-size="12" fill="var(--mute)"');y+=rh});
    el.innerHTML=RD.svg(w,y+4,s,o.title||'')}
  function f5(){if(!D.pool||!$('x3-f5'))return;const o=D.pool.overlap;
    const R=[['all three','all3','var(--good)'],['trafilatura and resiliparse','traf_resi','var(--c1)'],['WET and trafilatura','wet_traf','var(--c6)'],['WET and resiliparse','wet_resi','var(--c6)'],['only trafilatura','only_traf','var(--c1)'],['only resiliparse','only_resi','var(--c4)'],['only WET','only_wet','var(--mute)']];
    hbars($('x3-f5'),R.map(r=>({name:r[0],v:o[r[1]],label:n0(o[r[1]]),color:r[2]})),{title:'Kept pages by which recipes keep them'})}
  function f6(){if(!D.struct||!$('x3-f6'))return;const s=D.struct,p=(a,b)=>b?100*a/b:0;const C={wet:'var(--mute)',traf:'var(--c1)',resi:'var(--c4)'},N={wet:'WET',traf:'trafilatura',resi:'resiliparse'};const rows=[];
    [['Code lines with indentation ('+n0(s.code_lines)+')',k=>p(s['code_verbatim_'+k],s.code_lines)],['MathML formulas ('+n0(s.math_formulas)+')',k=>p(s['math_kept_'+k],s.math_formulas)],['Table rows as rows ('+n0(s.table_rows)+')',k=>p(s['rows_as_rows_'+k],s.table_rows)]].forEach(([h,f])=>{rows.push({head:h});['wet','traf','resi'].forEach(k=>{const v=f(k);rows.push({name:N[k],v,label:v.toFixed(v<1&&v>0?1:0)+'%',color:C[k]})})});
    hbars($('x3-f6'),rows,{max:100,lab:110,title:'Structure kept by each text'})}
  function f7(){if(!D.runs||!$('x3-f7'))return;const R=D.runs.runs,el=$('x3-f7'),w=W(el),nar=w<520,lab=nar?92:120,h=188,top=10;
    const recs=[['l3_wet','WET','var(--mute)'],['l3_traf','trafilatura','var(--c1)'],['l3_resi','resiliparse','var(--c4)'],['l3_traf_cut',nar?'traf. cut':'trafilatura cut','var(--c6)']];
    const vals=recs.flatMap(r=>(R[r[0]]||[]).map(x=>x.c4));if(!vals.length){el.innerHTML='';return}
    const lo=Math.min(...vals),hi=Math.max(...vals),pad=(hi-lo)*.15+.005,a=lo-pad,b=hi+pad,X=v=>lab+(w-lab-16)*(v-a)/(b-a);let s='';
    const ticks=5;for(let t=0;t<=ticks;t++){const v=a+(b-a)*t/ticks,x=X(v);s+='<line x1="'+x+'" x2="'+x+'" y1="'+top+'" y2="'+(h-22)+'" stroke="var(--line)"/>'+txt(x,h-6,v.toFixed(3),' font-size="11" text-anchor="middle" fill="var(--mute)"')}
    recs.forEach((r,j)=>{const y=top+18+j*38,xs=(R[r[0]]||[]).map(x=>x.c4);s+=txt(lab-10,y+4,r[1],' font-size="12" text-anchor="end"');
      if(xs.length){const m=xs.reduce((p,q)=>p+q,0)/xs.length;s+='<line x1="'+X(m)+'" x2="'+X(m)+'" y1="'+(y-10)+'" y2="'+(y+10)+'" stroke="'+r[2]+'" stroke-width="3"/>'}
      xs.forEach((v,k)=>{s+='<circle cx="'+X(v)+'" cy="'+(y+(k?5:-5))+'" r="5" fill="'+r[2]+'" stroke="var(--card)"><title>'+r[1]+' seed '+k+': '+v.toFixed(4)+'</title></circle>'})});
    el.innerHTML=RD.svg(w,h,s,'C4 bits per byte per run')}
  function all(){f0();f1();f2();f4();f5();f6();f7();if(A3)A3.redraw()}
  all();RD.onRender(all);RD.onResize(all);
})();
