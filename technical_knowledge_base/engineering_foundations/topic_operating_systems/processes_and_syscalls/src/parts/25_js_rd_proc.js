// ---- Reading: the recorded /proc snapshot of the running job, split into the panes that use it ----
(function(){
  if(!window.PD)return;
  const T=PD.proc;
  const part=(a,b)=>{const i=T.indexOf(a);if(i<0)return '';const j=b?T.indexOf(b,i+a.length):-1;return T.slice(i+a.length,j<0?undefined:j).replace(/^\n+|\n+$/g,'')};
  const set=(id,s)=>{const e=document.getElementById(id);if(e)e.textContent=s};
  set('rd-proc-ps','$ ps -eo pid,ppid,pgid,sid,tty,stat,nlwp,comm\n'+part('== ps (pid ppid pgid sid tty stat nlwp comm)\n','== MAIN'));
  const main=part('== MAIN /proc/<main>/status (selected)\n','== WORKER'),wk=part('== WORKER /proc/<worker>/status (selected)\n','== limits');
  const status=s=>s.split('-- threads')[0].trim();
  set('rd-proc-main',status(main));set('rd-proc-worker',status(wk));
  set('rd-limits','$ cat /proc/<main>/limits\n'+part('== limits of MAIN (/proc/<main>/limits)\n','== /dev/shm'));
})();
// raw outputs of the small C experiments
(function(){
  if(!window.PD)return;
  const set=(id,s)=>{const e=document.getElementById(id);if(e)e.textContent=s};
  set('rd-exec-out','$ ./exec_keep ./showself\n'+PD.execkeep);
  const so=PD.fdshare.split('--- stdout redirected to a file:\n')[1]||'';
  set('rd-stdio-out','$ ./fdshare > out.txt; cat out.txt\n'+so.trim());
  set('rd-life-out','$ ./lifecycle 0; ./lifecycle 1\n'+PD.lifecycle);
  set('rd-reparent-out','$ ./reparent\n'+PD.reparent);
})();
