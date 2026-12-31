// Section 6: a checkpoint three ways, with "a crash here"
(function(){
  const {D,$,esc,fmt,ms,color,seg,anim,onResize,width}=TR;
  const C=D.ckpt;let mode='naive';
  // what is on the device if the machine crashed right after row i (reasoned from the call order)
  function states(rows){
    let s={old:'ok',neu:'none',tmp:'none',name:'old',dirsync:false},out=[];
    out.push({s:Object.assign({},s),why:'Before the first call: the previous checkpoint is safe on disk.'});
    rows.forEach(r=>{
      let why='';
      if(r.name==='openat'&&/O_TRUNC/.test(r.args)&&!/\.tmp/.test(r.args)){s.old='gone';s.neu='partial';why='O_TRUNC empties the existing ckpt.pt at once: if the process is killed now, the old checkpoint is gone before a byte of the new one exists. (On the disk itself the old file can remain for some seconds: a power cut right now may still leave it whole.)'}
      else if(r.name==='openat'&&/\.tmp/.test(r.args)){s.tmp='partial';why='A new file ckpt.pt.tmp is created; ckpt.pt is untouched.'}
      else if(r.name==='write'||r.name==='writev'){why=fmt(r.bytes||(/^\d+$/.test(r.ret)?+r.ret:0))+' bytes copied into the page cache (memory). The kernel writes them to the device later, in its own order.';if(s.tmp==='partial'||s.tmp==='cached')s.tmp='cached';else s.neu='cached'}
      else if(r.name==='fsync'&&/\.tmp/.test(r.args)){s.tmp='durable';why='fsync returns only when the device has the temporary file\'s data and size.'}
      else if(r.name==='fsync'&&/ck_\w+\.pt>/.test(r.args)){s.neu='durable';why='fsync: the new checkpoint\'s bytes are now on the device.'}
      else if(r.name==='renameat'){s.name='new?';why='The name ckpt.pt now points at the new file, atomically. The directory change itself may still be only in memory.'}
      else if(r.name==='fsync'){s.dirsync=true;if(s.name==='new?')s.name='new';why='fsync of the directory makes the rename durable.'}
      else if(r.name==='close'){why='close does not flush: "A successful close does not guarantee that the data has been successfully saved to disk" (close(2)).'}
      else if(r.name==='(Python import)'){why='torch.save\'s first call imports its serialization helpers.'}
      else why='Bookkeeping by Python\'s io module.';
      out.push({s:Object.assign({},s),why})});
    return out}
  function verdict(s){
    if(mode==='safe'){if(s.name==='new')return ['good','ckpt.pt is the new checkpoint, durable.'];
      if(s.name==='new?')return ['good','ckpt.pt is either the old or the new checkpoint, both complete (the rename may not have reached the device).'];
      return ['good','ckpt.pt is the old, complete checkpoint'+(s.tmp!=='none'?'; a leftover ckpt.pt.tmp may be partial: delete it on restart.':'.')]}
    if(s.old==='ok')return ['good','ckpt.pt is the old, complete checkpoint.'];
    if(s.neu==='durable')return ['good','ckpt.pt is the new checkpoint, durable.'];
    return ['bad','ckpt.pt may be empty, partial, complete or, if the power goes within the first seconds, still the old one: nothing forced it to the device. The training run cannot count on a checkpoint.']}
  function draw(i){
    const rows=C[mode].rows,S=states(rows),cur=S[i],el=$('tr-ck-svg');
    el.innerHTML=rows.map((r,j)=>'<div class="r'+(j===i-1?' sel':'')+'" style="cursor:default;opacity:'+(j<i?1:.45)+'"><span class="t">'+(j+1)+'</span><span class="n">'+esc(r.name)+(r.n>1?' x'+r.n:'')+'</span><span class="a">'+esc(r.args.replace(/AT_FDCWD<\/work>, /g,''))+(r.ret?' = '+esc(r.ret):'')+'</span></div>').join('');
    const T=C.timing;
    $('tr-ck-stats').innerHTML=st('System calls',fmt(C[mode].n_syscalls),'between the markers, traced')+st('Time on /work',ms(T.work[mode].median_ms/1000),'median of '+T.work[mode].reps+' untraced runs')+
      st('Time on /dev/shm',ms(T.shm[mode].median_ms/1000),'tmpfs: memory only, fsync has nothing to wait for')+st('Size',fmt(T.work[mode].size_b)+' B',mode==='naive'?'torch.save(path) uses its own C++ writer: few large writev calls':'torch.save(file object): Python writes');
  }
  function st(k,v,d){return '<div class="tr-stat"><div class="k">'+k+'</div><div class="v">'+v+'</div><div class="d">'+d+'</div></div>'}
  // the step list: what each call does and what a crash right after it would leave (it replaces the old per-step caption)
  function list(){const rows=C[mode].rows,S=states(rows);
    $('tr-ck-sx').innerHTML=S.map((x,i)=>{const v=verdict(x.s);return '<li><b>'+(i===0?'Before the save.':esc(rows[i-1].name)+(rows[i-1].n>1?' x'+rows[i-1].n:'')+'.')+'</b> '+esc(x.why)+' <b style="color:var('+(v[0]==='good'?'--good':'--bad')+')">A crash now:</b> '+esc(v[1])+'</li>'}).join('')}
  list();
  const A=anim({card:'tr-ck-card',ctl:'tr-ck-ctl',list:'tr-ck-sx',n:C.naive.rows.length+1,draw,ms:4200,label:'Checkpoint step'});
  seg($('tr-ck-mode'),v=>{mode=v;list();A.reset(C[mode].rows.length+1)});
  onResize(()=>A.redraw());
})();
