// ---- Syscall tracer (t-trace): the start methods, replayed from the traces ----

// fork, spawn, forkserver, from iter(dl) to the first batch, to scale in system calls
(function(){
  const {D,$,esc,fmt,sec,color,seg,anim,onResize,width}=TR;
  const LBL={fork:'fork',spawn:'spawn',forkserver:'forkserver'};
  function build(mode){
    const r=D.runs[mode],ph=r.phase_counts,a=ph.find(p=>p.phase==='loader_start'),b=ph.find(p=>p.phase==='first_batch');
    const t0=a.t0,t1=b.t0,lanes=r.lanes.map((l,i)=>Object.assign({i},l)).filter(l=>!l.threads);
    const ev=[];r.events.split('\n').forEach(line=>{if(!line)return;const x=line.split('|');const t=+x[1]/10000;if(t<t0||t>t1)return;
      const lane=+x[0];if(r.lanes[lane].threads)return;const name=r.names[+x[2]],txt=x.slice(5).join('|');ev.push({lane,t,name,n:+x[3],txt})});
    // segments per lane: detail calls between storms, and storms
    const segs=[];
    lanes.forEach(l=>{
      const st=r.storms.filter(s=>s.lane===l.i&&s.t1>=t0&&s.t0<=t1).sort((x,y)=>x.t0-y.t0);
      const mine=ev.filter(e=>e.lane===l.i);let cut=[t0].concat(st.flatMap(s=>[s.t0,s.t1])).concat([t1]);
      for(let k=0;k<cut.length-1;k+=2){const lo=cut[k],hi=cut[k+1];const part=mine.filter(e=>e.t>=lo&&e.t<=hi);
        if(part.length){const n=part.reduce((s,e)=>s+e.n,0),names={};part.forEach(e=>names[e.name]=(names[e.name]||0)+e.n);
          const top=Object.entries(names).sort((p,q)=>q[1]-p[1]).slice(0,4);
          const forks=part.filter(e=>(e.name==='clone'||e.name==='clone3')&&!/CLONE_THREAD/.test(e.txt)).length,execs=part.filter(e=>e.name==='execve').length;
          segs.push({lane:l.i,t:part[0].t,n,kind:'calls',top,forks,execs,label:l.label})}
        const s=st[k/2];if(s)segs.push({lane:l.i,t:s.t0,n:s.n,kind:'storm',label:l.label,storm:s})}
    });
    segs.sort((x,y)=>x.t-y.t);
    return {r,lanes,segs,t0,t1};
  }
  const M={fork:build('fork'),spawn:build('spawn'),forkserver:build('forkserver')};
  const scaleMax=Math.max(...Object.values(M).flatMap(m=>m.lanes.map(l=>m.segs.filter(s=>s.lane===l.i).reduce((a,s)=>a+s.n,0))));
  let mode='fork';
  function caption(s){
    if(s.kind==='storm'){const lab=s.storm.label;
      return '<b>'+esc(s.label)+':</b> '+esc(lab)+', '+fmt(s.n)+' system calls ('+fmt(s.storm.opened)+' files opened, '+fmt(s.storm.enoent)+' missing-path checks, '+s.storm.code_mb+' MB of code mapped). '+
        (/import numpy, torch/.test(lab)?'A fresh process has to import torch again before it can produce a batch.':/start-up/.test(lab)?'A new Python interpreter starting: the loader maps libpython and libc, Python reads its standard library.':'')}
    let t='<b>'+esc(s.label)+':</b> '+fmt(s.n)+' system calls, mostly '+s.top.map(x=>esc(x[0])+' '+fmt(x[1])).join(', ')+'.';
    if(s.forks)t+=' It creates '+s.forks+' process'+(s.forks>1?'es':'')+' with clone (fork: a copy-on-write copy of itself).';
    if(s.execs)t+=' It runs execve: a new program replaces the copy.';
    return t}
  function draw(i){
    const m=M[mode],el=$('tr-sm-svg'),W=Math.min(width(el),900),narrow=W<560,lw=narrow?0:110,rowH=narrow?40:30,top=8,H=top+m.lanes.length*rowH+6;
    const x0=lw+4,bw=W-x0-8,sc=bw/scaleMax;let s='';const shown=m.segs.slice(0,i);const off={};
    m.lanes.forEach((l,k)=>{const y=top+k*rowH+(narrow?14:0);
      s+=narrow?'<text x="0" y="'+(y-3)+'" font-size="11" fill="var(--ink)">'+esc(l.label)+'</text>':'<text x="'+lw+'" y="'+(y+13)+'" font-size="11.5" text-anchor="end" fill="var(--ink)">'+esc(l.label)+'</text>';
      s+='<rect x="'+x0+'" y="'+y+'" width="'+bw+'" height="18" fill="var(--soft)" stroke="var(--line)"/>'});
    shown.forEach((g,j)=>{const k=m.lanes.findIndex(l=>l.i===g.lane),y=top+k*rowH+(narrow?14:0),x=x0+(off[g.lane]||0),w=Math.max(1.5,g.n*sc);off[g.lane]=(off[g.lane]||0)+w;
      const col=g.kind==='storm'?color('file'):color('proc'),last=j===shown.length-1;
      s+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+w.toFixed(1)+'" height="18" fill="'+col+'" opacity="'+(g.kind==='storm'?.75:1)+'"'+(last?' stroke="var(--ink)" stroke-width="1.5"':'')+'><title>'+esc(g.label)+': '+fmt(g.n)+'</title></rect>'});
    el.innerHTML='<svg viewBox="0 0 '+W+' '+H+'" width="'+W+'" height="'+H+'" role="img" aria-label="Worker start-up with '+mode+', to scale in system calls">'+s+'</svg><div class="tr-cap">Bar length: system calls, same scale for all three methods (full width = '+fmt(scaleMax)+'). Orange: import storms; blue: other calls.</div>';
    const tot=shown.reduce((a,g)=>a+g.n,0),all=m.segs.reduce((a,g)=>a+g.n,0);
    const fb=D.first_batch[mode],ep=D.epochs[mode];
    $('tr-sm-stats').innerHTML=stat('System calls so far',fmt(tot),'of '+fmt(all)+' until the first batch (processes only)')+
      stat('Processes created',String(m.lanes.length-1),m.lanes.filter(l=>l.role!=='main').map(l=>l.label).join(', '))+
      stat('Time to first batch, untraced',sec(fb.median_s),'median of '+fb.runs_s.length+' runs ('+sec(fb.min_s)+' to '+sec(fb.max_s)+')')+
      stat('Under strace',sec(m.t1-m.t0),'same window, traced: inflated');
  }
  function stat(k,v,d){return '<div class="tr-stat"><div class="k">'+k+'</div><div class="v">'+v+'</div><div class="d">'+d+'</div></div>'}
  // the step list: one item per step, written from the same segments the drawing uses (it replaces the old per-step caption)
  function list(){const m=M[mode],n=m.segs.length;
    $('tr-sm-sx').innerHTML='<li><b>'+LBL[mode]+': <code>iter(dl)</code>.</b> The main process asks for the first batch; the bars on the right fill with the system calls each process makes until it arrives.</li>'+
      m.segs.map((g,j)=>'<li><b>'+esc(g.label)+(g.kind==='storm'?': an import storm.':': '+fmt(g.n)+' calls.')+'</b> '+caption(g).replace(/^<b>[^<]*<\/b> /,'')+(j===n-1?' <b>The first batch reaches the main process.</b>':'')+'</li>').join('')}
  list();
  const A=anim({card:'tr-sm-card',ctl:'tr-sm-ctl',list:'tr-sm-sx',n:M.fork.segs.length+1,draw,ms:4200,label:'Start-up step'});
  seg($('tr-sm-mode'),v=>{mode=v;list();A.reset(M[mode].segs.length+1)});
  onResize(()=>A.redraw());
  // epochs table
  const E=D.epochs,rows=[['fork','fork'],['spawn','spawn'],['forkserver','forkserver'],['forkserver --preload torch,numpy','forkserver + set_forkserver_preload(["torch", "numpy"])']];
  $('tr-sm-epochs').innerHTML='<h3>Every epoch pays again, unless...</h3><p>A DataLoader re-creates its workers for every new iterator (every epoch) unless <code>persistent_workers=True</code> (<a href="https://docs.pytorch.org/docs/stable/data.html#torch.utils.data.DataLoader" target="_blank" rel="noopener noreferrer">DataLoader docs</a>). Measured without strace, 5 runs each: the first batch of the first iterator, and of a second one.</p>'+
    '<div class="tr-tw"><table class="tr-t"><thead><tr><th>Start method</th><th class="num">First iterator</th><th class="num">Second iterator</th></tr></thead><tbody>'+
    rows.map(([k,lab])=>{const e=E[k];return '<tr><td>'+esc(lab)+'</td><td class="num">'+sec(e.first_median_s)+'</td><td class="num">'+sec(e.second_median_s)+'</td></tr>'}).join('')+'</tbody></table></div>'+
    '<p class="tr-cap">Medians; raw runs in <code>src/trace/raw/timing_epochs.txt</code>. Why plain forkserver does not help here: the forkserver is meant to preload <code>__main__</code> by default, but in CPython\'s source the forkserver asks for the key <code>main_path</code> (<a href="https://github.com/python/cpython/blob/v3.11.2/Lib/multiprocessing/forkserver.py#L129-L132" target="_blank" rel="noopener noreferrer">forkserver.py lines 129 to 132</a>) while <code>spawn.get_preparation_data</code> names it <code>init_main_from_path</code> (<a href="https://github.com/python/cpython/blob/v3.11.2/Lib/multiprocessing/spawn.py#L191-L196" target="_blank" rel="noopener noreferrer">spawn.py lines 191 to 196</a>), so the preload is skipped (corrected in 3.13.8 and 3.14.1). The trace agrees: the forkserver made only '+fmt((D.runs.forkserver.storms.find(s=>s.label.indexOf('python start-up')===0)||{n:0}).n)+' calls at start-up and each worker imported torch itself. Naming the modules explicitly works.</p>';
})();
