// ---- Call tracer (t-trace): section 4, buffered against unbuffered writes ----

// Section 4: buffered against unbuffered writes
(function(){
  const {D,$,esc,fmt,ms,color,seg,anim,onResize,width}=TR;
  const W5=D.writes,STEPS=[0,1,2,4,8,16,17,32,64,256,1024,4096,4097];
  let mode='buffered';
  function per(){return mode==='buffered'?(W5.buffered.write_sizes[0][0]/256):1}
  function draw(i){
    const k=STEPS[i],el=$('tr-wr-svg'),Wd=Math.min(width(el),440),cols=64,cell=Math.max(3,Math.floor((Wd-8)/cols)),gw=cols*cell,rowsN=64,H=rowsN*cell+8;
    const g=per(),done=Math.min(k,4096),sys=Math.floor(done/g)+(k>4096&&done%g?1:0),flushed=sys*g;
    let s='';
    for(let j=0;j<4096;j++){const x=4+(j%cols)*cell,y=4+Math.floor(j/cols)*cell;
      const st=j<flushed?2:j<done?1:0;
      s+='<rect x="'+x+'" y="'+y+'" width="'+(cell-1)+'" height="'+(cell-1)+'" fill="'+(st===2?color('file'):st===1?'var(--c5)':'var(--soft)')+'"/>'}
    if(g>1&&cell>=4)for(let j=0;j<4096;j+=g){const x=4+(j%cols)*cell,y=4+Math.floor(j/cols)*cell;s+='<rect x="'+(x-.5)+'" y="'+(y-.5)+'" width="'+(g*cell)+'" height="'+cell+'" fill="none" stroke="var(--line)"/>'}
    el.innerHTML='<svg viewBox="0 0 '+(gw+8)+' '+H+'" width="'+(gw+8)+'" height="'+H+'" role="img" aria-label="4096 Python writes and the write system calls they become, '+mode+'">'+s+'</svg><div class="tr-cap">One square = one f.write() of 256 bytes. Yellow: waiting in Python\'s buffer; orange: handed to the kernel by write(2).</div>';
  }
  // the caption of step i, now the step list's item (the old per-step caption under the grid is gone)
  function cap(i){const k=STEPS[i],w=W5[mode],g=per(),done=Math.min(k,4096),sys=Math.floor(done/g)+(k>4096&&done%g?1:0);
    return k===0?'The file is open: <code>'+esc(w.names.filter(n=>n[0]!=='write').map(n=>n[0]).join(', '))+'</code> (the trace\'s calls besides the writes). Now 4,096 calls to <code>f.write(256 bytes)</code>.':
      k>4096?'<code>close()</code> flushes what is left. Total: '+fmt(w.writes)+' <code>write(2)</code> calls of '+fmt(w.write_sizes[0][0])+' bytes each, from the trace.':
      fmt(done)+' Python writes so far; '+fmt(sys)+' <code>write(2)</code> system calls'+(g>1?(done%g?', '+fmt((done%g)*256)+' bytes waiting in the buffer':', the buffer just emptied into the kernel'):', one per Python write')+'.';
  }
  function stats(){const w=W5[mode];
    $('tr-wr-stats').innerHTML=st('write(2) calls',fmt(w.writes),mode+', counted in the trace')+st('Time, untraced',ms(w.untraced_best_ms/1000),'best of '+w.untraced_reps+' runs; the other mode: '+ms(W5[mode==='buffered'?'unbuffered':'buffered'].untraced_best_ms/1000))+
      st('Per extra system call',((W5.unbuffered.untraced_best_ms-W5.buffered.untraced_best_ms)*1000/(W5.unbuffered.writes-W5.buffered.writes)).toFixed(2)+' &micro;s','(unbuffered minus buffered time) / (extra calls)')+st('Under strace',ms(w.traced_ms/1000),'the same writes, traced');
  }
  function st(k,v,d){return '<div class="tr-stat"><div class="k">'+k+'</div><div class="v">'+v+'</div><div class="d">'+d+'</div></div>'}
  function list(){$('tr-wr-sx').innerHTML=STEPS.map((k,i)=>'<li><b>'+(k===0?'Open the file.':k>4096?'close().':k===1?'1 write.':fmt(k)+' writes.')+'</b> '+cap(i)+'</li>').join('');stats()}
  list();
  const A=anim({card:'tr-wr-card',ctl:'tr-wr-ctl',list:'tr-wr-sx',n:STEPS.length,draw,ms:3600,label:'Writes step'});
  seg($('tr-wr-mode'),v=>{mode=v;list();A.reset(STEPS.length)});
  onResize(()=>A.redraw());
})();

