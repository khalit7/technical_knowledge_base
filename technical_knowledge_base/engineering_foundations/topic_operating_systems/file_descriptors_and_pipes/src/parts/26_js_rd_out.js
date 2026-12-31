// ---- Advanced: the recorded outputs of 22_js_data.js, put into their boxes (from the old page's 25_js_rd_proc.js) ----
(function(){
  if(!window.PD)return;
  const T=PD.proc;
  const part=(a,b)=>{const i=T.indexOf(a);if(i<0)return '';const j=b?T.indexOf(b,i+a.length):-1;return T.slice(i+a.length,j<0?undefined:j).replace(/^\n+|\n+$/g,'')};
  const set=(id,s)=>{const e=document.getElementById(id);if(e)e.textContent=s};
  const main=part('== MAIN /proc/<main>/status (selected)\n','== WORKER'),wk=part('== WORKER /proc/<worker>/status (selected)\n','== limits');
  const fds=s=>{const f=s.split('-- fds (ls -l /proc/<pid>/fd, targets)\n')[1]||'';
    return f.split('\n').filter(l=>l.trim()&&!/^ls: cannot access/.test(l)).sort((a,b)=>parseInt(a)-parseInt(b)).join('\n')};
  set('rd-fd-main','$ ls -l /proc/<main>/fd\n'+fds(main));set('rd-fd-worker','$ ls -l /proc/<worker>/fd\n'+fds(wk));
  set('rd-shm','$ ls -la /dev/shm\n'+part('== /dev/shm\n','main exited'));
  set('rd-fdshare-out',PD.fdshare.split('--- stdout redirected')[0].trim());
  set('rd-cloexec-out',PD.cloexec.raw);
  set('rd-pipe-out','$ ./pipes\n'+PD.pipe.raw);
})();
