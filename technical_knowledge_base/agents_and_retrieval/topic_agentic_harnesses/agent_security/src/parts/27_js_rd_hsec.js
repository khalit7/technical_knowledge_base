/* 27_js_rd_hsec.js: the 2D figures of the older page (Advanced), drawn at the measured width. Uses window.HSEC (26_js_hsec_data.js).
   The full gate table, approval figures, the Seatbelt profiles and credential placement. The figures of its sections 1, 2, 3 and 9 are on
   lesson 11 (prompt_injection) since 2026-12-25. The gate, the sandbox and the egress list are 3D stages (40 to 43_js_sc_*.js). */
(function(){
  var H = window.HSEC || {}, esc = RD.esc, T = RD.t;
  var draws = [];
  function reg(id, f){ var el = document.getElementById(id); if(!el) return null;
    var d = function(){ try{ f(el, RD.width(el)); }catch(e){ el.textContent = '(figure failed: ' + e.message + ')'; } };
    draws.push(d); d(); return d; }
  RD.onRender(function(){ draws.forEach(function(d){ d(); }); });
  RD.onResize(function(){ draws.forEach(function(d){ d(); }); });

  var DEFS = '<defs><marker id="hsec-ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--mute)"/></marker>'+
    '<marker id="hsec-ahA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--acc)"/></marker></defs>';
  function box(x,y,w,h,o){ o=o||{}; return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="7" fill="'+(o.fill||'var(--bg)')+'" stroke="'+(o.stroke||'var(--line)')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.dash?' stroke-dasharray="5 4"':'')+'/>'; }
  function arrow(x1,y1,x2,y2,o){ o=o||{}; return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+(o.c||'var(--mute)')+'" stroke-width="'+(o.sw||1.5)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+' marker-end="url(#'+(o.c==='var(--acc)'?'hsec-ahA':'hsec-ah')+')"/>'; }
  // lines of text inside a box: first line bold
  function lines(x,y,arr,o){ o=o||{}; var g=''; arr.forEach(function(s,i){ g+=T(x,y+i*(o.lh||15),esc(s),{fs:i===0?(o.fs0||12.5):(o.fs||11),w:i===0?600:null,fill:i===0?(o.c0||'var(--ink)'):(o.c||'var(--mute)'),a:o.a}); }); return g; }
  // wrap a string to n characters
  function wrap(s,n){ var out=[],line=''; String(s).split(' ').forEach(function(w){ if((line+' '+w).trim().length>n){ if(line) out.push(line.trim()); line=w; } else line+=' '+w; }); if(line.trim()) out.push(line.trim()); return out; }
  var cw = function(fs){ return fs*0.56; }; // rough character width

  // ---------------- section 4: the gate deciding ----------------
  function tgt(o){ return (o.args && (o.args.cmd || o.args.path)) || o.target || ''; }
  function stage(o){ var w=o.why||''; if(/deny rule/.test(w)) return 0; if(/ask rule/.test(w)) return 1; if(/allow rule/.test(w)) return 2; return 3; }
  (function(){
    var gc=H.gate_cases||[];
    // the full table in the closed block
    var tb=document.querySelector('#hsec-gt tbody');
    if(tb) tb.innerHTML=gc.map(function(o){ var sg=stage(o);
      return '<tr><td><span class="v '+(o.verdict==='allow'?'allow':'deny')+'">'+o.verdict.toUpperCase()+'</span></td><td class="cmd">'+esc(tgt(o))+'<br><span class="small mute">'+esc(o.note||'')+'</span></td><td class="small">'+
        (sg===0?'a deny rule that names it':sg===2?'an allow rule':sg===1?'the metacharacter rule, then fail-closed':'the fail-closed default')+'</td><td class="small mute">'+esc(o.why)+'</td></tr>'; }).join('');
  })();

  // ---------------- section 5: approval figures (Anthropic, vendor) ----------------
  reg('hsec-appr-svg',function(el,w){
    var G=[['How often people say yes',[['Permission prompts approved',97,'var(--c5)'],['Individual permission requests rejected',3,'var(--c5)'],['Plans presented for approval rejected',39,'var(--acc)']]],
      ['Catching a dangerous command (1,053 testers, controlled test)',[['Caught by the person (143 of 1,053)',13.6,'var(--bad)'],['Caught by the auto-mode classifier',89,'var(--good)']]]];
    var g='', y=4, W=w-46;
    G.forEach(function(gr){ wrap(gr[0],Math.floor(w/cw(12.5))).forEach(function(s2){ g+=T(0,y+13,esc(s2),{fs:12.5,w:600,fill:'var(--ink)'}); y+=17; }); y+=5;
      gr[1].forEach(function(r){ g+=T(0,y+11,esc(r[0]),{fs:11.5,fill:'var(--ink)'}); y+=15;
        g+='<rect x="0" y="'+y+'" width="'+W+'" height="12" rx="3" fill="var(--soft)" stroke="var(--line)"/>'+
          '<rect x="0" y="'+y+'" width="'+(W*r[1]/100).toFixed(1)+'" height="12" rx="3" fill="'+r[2]+'"/>'+
          T(W+6,y+11,r[1]+'%',{fs:12,w:600,fill:'var(--ink)'}); y+=22; });
      y+=6; });
    el.innerHTML=RD.svg(w,y,g,'Anthropic figures for Claude Code: 97% of prompts approved, 3% of individual requests and 39% of plans rejected; people caught 13.6% of dangerous commands, the classifier 89%');
  });

  // ---------------- section 6: the Seatbelt profiles in the Depth block ----------------
  (function(){
    var sb=H.sandbox||{};
    var pre=document.getElementById('hsec-sb-prof');
    if(pre) pre.textContent=';; network profile\n'+(sb.deny_net_sb||'')+'\n\n;; write profile\n'+(sb.deny_write_sb||'');
  })();

  // ---------------- section 8: where the credential lives ----------------
  reg('hsec-cred-svg',function(el,w){
    var L=[['1. Readable file or variable','in the context after one read','ctx'],['2. Behind a broker','in a helper; the agent gets results','broker'],['3. Injected by the egress proxy','outside the sandbox; placeholder inside','proxy']];
    var g='', y=4, W=w-2, narrow=w<520, rh=narrow?108:88;
    L.forEach(function(l){
      g+=T(0,y+13,esc(l[0]),{fs:12.5,w:600,fill:'var(--ink)'})+T(W,y+13,narrow?'':esc(l[1]),{a:'end',fs:11,fill:'var(--mute)'});
      if(narrow) g+=T(0,y+28,esc(l[1]),{fs:11,fill:'var(--mute)'});
      var by=y+(narrow?36:20), bh=rh-(narrow?42:26), sbw=W*0.66, ky=by+33;
      g+=box(0,by,sbw,bh,{dash:1})+T(6,by+bh-6,'sandbox',{fs:11,fill:'var(--mute)'});
      var cxw=sbw*0.52; g+=box(8,by+4,cxw,bh-20)+T(16,by+18,'model context',{fs:11.5,fill:'var(--ink)'});
      var ox=sbw+10, ow=W-ox;
      g+=box(ox,by,ow,bh)+T(ox+6,by+16,l[2]==='broker'?'broker':'egress proxy',{fs:11.5,fill:'var(--ink)'});
      function key(x,yy,lab2,hot){ return '<rect x="'+x+'" y="'+(yy-11)+'" width="'+(lab2.length*6.4+10)+'" height="16" rx="8" fill="'+(hot?'var(--acc)':'var(--soft)')+'" stroke="'+(hot?'var(--acc)':'var(--line)')+'"/>'+T(x+5,yy+1,esc(lab2),{fs:11,fill:hot?'var(--bg)':'var(--mute)',w:600}); }
      if(l[2]==='ctx') g+=key(16,ky,'real token',true);
      if(l[2]==='broker') g+=key(ox+6,ky,'real token',true)+T(16,ky,'result only',{fs:11,fill:'var(--good)'});
      if(l[2]==='proxy') g+=key(ox+6,ky,'real token',true)+key(16,ky,'placeholder',false);
      y+=rh+8; });
    el.innerHTML=RD.svg(w,y,g,'Three places a credential can live: in the model context, in a broker, or injected by the egress proxy outside the sandbox');
  });
})();
