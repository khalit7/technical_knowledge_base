// ---- Reading figures of lesson 5. Data: window.IT5D (22_js_it5_data.js, written by src/l5/make_l5_data.py). ----
(function(){
  if(!window.RD||!window.IT5D)return;
  const D=IT5D,t=RD.t;
  const f2=x=>(x==null||isNaN(x))?'':(Math.abs(x)<0.005?'0':x.toFixed(2).replace(/^(-?)0\./,'$1.'));
  const wOf=el=>Math.max(290,Math.min(660,RD.width(el)-8));
  const draws=[];const reg=f=>{draws.push(f)};
  function frame(el,ttl,W,H,body,lab){el.querySelector('.it5-svgbox').innerHTML='<p class="it5-ttl">'+ttl+'</p>'+RD.svg(W,H,body,lab)}
  const ROWS=['before block 1','after block 1','after block 2','after block 3','after block 4','after block 5','after block 6'];
  const BROWS=['block 1','block 2','block 3','block 4','block 5','block 6'];
  // a heatmap: grid[row][col], row 0 drawn at the bottom; values are shares (1 = all of it); fixed: cells true by construction (dashed)
  function heat(grid,cols,opt){
    const W=opt.W,R=grid.length,C=cols.length,small=W<440,x0=small?58:100,top=26,cw=(W-x0-6)/C,ch=small?26:30,H=top+R*ch+84;
    const rl=opt.rows||ROWS;let s='';
    for(let r=0;r<R;r++){const y=top+(R-1-r)*ch;
      s+=t(x0-6,y+ch/2+4,small?rl[r].replace('after block ','b').replace('before block 1','in').replace('block ','b'):rl[r],{a:'end',fs:11,fill:'var(--mute)'});
      for(let c=0;c<C;c++){const v=grid[r][c],x=x0+c*cw;
        const a=v==null||isNaN(v)?0:Math.max(0,Math.min(1,Math.abs(v)));
        const col=v<0?'var(--c2)':'var(--acc)';
        const mark=(opt.fixed||[]).some(([rr,cc])=>rr===r&&cc===c);
        s+='<rect x="'+(x+1)+'" y="'+(y+1)+'" width="'+(cw-2)+'" height="'+(ch-2)+'" rx="3" fill="'+col+'" fill-opacity="'+(0.05+0.8*a)+'"'+(mark?' stroke="var(--ink)" stroke-width="1.2" stroke-dasharray="3 2"':'')+'/>';
        if(cw>22)s+=t(x+cw/2,y+ch/2+4,f2(v),{a:'middle',fs:small?9.5:11,fill:a>0.6?'#fff':'var(--ink)'});}}
    cols.forEach((c,i)=>{const x=x0+i*cw+cw/2,y=top+R*ch+14;s+='<text x="'+x+'" y="'+y+'" font-size="'+(small?10:11.5)+'" text-anchor="end" transform="rotate(-35 '+x+' '+y+')">'+RD.esc(c)+'</text>'});
    s+=t(6,14,opt.sub||'',{fs:11.5,fill:'var(--mute)'});
    return [s,H];
  }
  const segVal=(id,def)=>{const el=document.getElementById(id);if(!el)return def;const b=el.querySelector('button.on');return b?b.dataset.m:def};
  function bindSeg(id){const el=document.getElementById(id);if(el)RD.seg(el,()=>draws.forEach(f=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}}))}

  // 1. the patching maps (sections 2, 3 and 6): every card .it5-mapfig (data-dir, data-met) with its own view, seed, direction and metric buttons
  const sv=(el,cls,def)=>{const g=el.querySelector('.'+cls);if(!g)return def;const b=g.querySelector('button.on');return b?b.dataset.m:def};
  document.querySelectorAll('.it5-mapfig').forEach(mel=>{
    mel.querySelectorAll('.it5-seg').forEach(g=>RD.seg(g,()=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}}));
    function f(){const dir=sv(mel,'sg-dir',mel.dataset.dir||'denoise'),met=sv(mel,'sg-met',mel.dataset.met||'p'),view=sv(mel,'sg-view','mean'),sd=+sv(mel,'sg-seed','0'),S=D.seeds[sd];
      let grid,cols;
      if(view==='page'){grid=S.page['page_'+dir+'_'+met];cols=D.page_tokens}else{grid=S.mean[dir+'_resid_'+met];cols=D.cols}
      const C=cols.length,fixed=[0,1,2,3,4,5,6].map(r=>[r,0]).concat([C-5,C-4,C-3,C-2,C-1].map(c=>[0,c]));
      const W=wOf(mel),[s,H]=heat(grid,cols,{W,fixed,sub:(dir==='denoise'?'share restored':'share lost')+' of '+(met==='p'?'P(town)':'the logit difference')+(view==='page'?', Wade and Madge':', mean over '+S.n_pairs+' pairs')+', seed '+sd});
      frame(mel,dir==='denoise'?'Denoising: which single vectors are enough to bring the town back?':'Noising: which single vectors does the answer need?',W,H,s,'patching map')}
    reg(f);});

  // 2. causal tracing against another name (section 5): corruption x part x seed (means over pairs, probability)
  const cel=document.getElementById('it5-ctfig');
  if(cel){['it5-ct-cor','it5-ct-part','it5-ct-seed'].forEach(bindSeg);
    reg(()=>{const cor=segVal('it5-ct-cor','gn'),part=segVal('it5-ct-part','resid'),sd=+segVal('it5-ct-seed','0'),S=D.seeds[sd];
      const grid=S.mean[(cor==='gn'?'gn_':'denoise_')+part+'_p'];
      const W=wOf(cel),[s,H]=heat(grid,D.cols,{W,rows:part==='resid'?ROWS:BROWS,sub:'share of P(clean town) restored, mean over '+S.n_pairs+' pairs, seed '+sd});
      const nm={resid:'one stream vector',attn1:'one attention output',mlp1:'one feed-forward output',mlp3:'feed-forward outputs, 3 blocks'}[part];
      frame(cel,(cor==='gn'?'Noise on the name, ':'Another name, ')+'restoring '+nm,W,H,s,'causal tracing map');});}

  // 3. metric (section 6): the wired model's heads under both metrics, bars
  const wel=document.getElementById('it5-met');
  if(wel){bindSeg('it5-met-dir');
    reg(()=>{const dir=segVal('it5-met-dir','denoise'),W=wOf(wel),hs=[['0.0','1.1'],['0.1','1.2'],['1.0','2.1'],['1.1','2.2']],x0=W<440?40:56,y0=210,h=160,bw=(W-x0-10)/hs.length;
      let s='';[0,0.5,1].forEach(v=>{const y=y0-v*h;s+='<line x1="'+x0+'" x2="'+(W-8)+'" y1="'+y+'" y2="'+y+'" stroke="var(--line)"/>'+t(x0-5,y+4,v.toFixed(1),{a:'end',fs:11,fill:'var(--mute)'})});
      hs.forEach(([k,lab],i)=>{const w=D.wired.heads[k],cx=x0+bw*(i+.5);
        const vp=dir==='denoise'?w.denoise_share_p:1-w.noise_share_p,vl=dir==='denoise'?w.denoise_share_ld:1-w.noise_share_ld;
        [[vp,'var(--c4)',-1],[vl,'var(--acc)',1]].forEach(([v,c,sg])=>{const x=cx+sg*13-11,hh=Math.max(1,Math.max(0,v)*h);s+='<rect x="'+x+'" y="'+(y0-hh)+'" width="22" height="'+hh+'" fill="'+c+'"/>'+t(x+11,y0-hh-5,f2(v),{a:'middle',fs:11})});
        s+=t(cx,y0+17,'head '+lab,{a:'middle',fs:11.5})});
      s+='<rect x="'+x0+'" y="6" width="12" height="10" fill="var(--c4)"/>'+t(x0+16,15,'probability',{fs:11.5})+'<rect x="'+(x0+100)+'" y="6" width="12" height="10" fill="var(--acc)"/>'+t(x0+116,15,'logit difference',{fs:11.5});
      frame(wel,dir==='denoise'?'Denoising each head: share restored, by two metrics':'Noising each head: share lost, by two metrics',W,y0+30,s,'wired model heads under two metrics');});}

  // 4. path patching (section 7): bars per seed
  const pel=document.getElementById('it5-pathfig');
  if(pel){reg(()=>{const W=wOf(pel),labs=D.path_labels,small=W<440,x0=small?128:210,rowH=72,H=labs.length*rowH+58;
      let s='';const X=v=>x0+Math.max(0,Math.min(1.05,v))*(W-x0-44);
      [0,0.5,1].forEach(v=>{s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="40" y2="'+(H-16)+'" stroke="var(--line)"/>'+t(X(v),H-3,v.toFixed(1),{a:'middle',fs:11,fill:'var(--mute)'})});
      const M=[['w','log P(Wimden) back','var(--mute)'],['p','P(Wimden) back','var(--acc)']];
      M.forEach(([k,name,col],m)=>{const lx=(small?6:x0)+m*150;s+='<rect x="'+lx+'" y="24" width="10" height="10" fill="'+col+'"/>'+t(lx+14,33,name,{fs:11.5})});
      labs.forEach((lab,i)=>{const y=44+i*rowH;
        (small?lab.short:lab.long).split('|').forEach((ln,j)=>{s+=t(x0-8,y+20+j*13,ln,{a:'end',fs:11.5})});
        M.forEach(([k,name,col],m)=>{D.seeds.forEach((S,sd)=>{const v=S['path_'+k][i],yy=y+m*32+sd*10;
          s+='<rect x="'+x0+'" y="'+yy+'" width="'+Math.max(1,X(v)-x0)+'" height="8" fill="'+col+'" fill-opacity="'+(0.45+0.25*sd)+'"/>'+t(X(Math.max(0,v))+4,yy+8,f2(v),{fs:10})})})});
      s+=t(6,12,small?'share of the way back; bars: seeds 0, 1, 2':'share of the way from the corrupted run (0) to the clean run (1); bars: seeds 0, 1, 2',{fs:11.5,fill:'var(--mute)'});
      frame(pel,'The name after block 3, with blocks 4 to 6\'s feed-forward outputs held at the mean of other people\'s',W,H,s,'path patching bars');});}

  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
  draws.forEach(f=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}});
})();
