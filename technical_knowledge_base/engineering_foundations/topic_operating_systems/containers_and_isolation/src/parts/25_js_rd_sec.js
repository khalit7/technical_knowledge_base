// ---- Section A4: the runtime chain, filtered from the VM's process list ----
(function(){
  const D=window.CT_DATA,t=D.runtime_txt,i=t.indexOf('### docker run --pid host'),j=t.indexOf('\n### ',i+4);
  const lines=t.slice(t.indexOf('\n',i)+1,j).split('\n').filter((l,k)=>k===0||/containerd --config|dockerd --containerd|-namespace moby|sleep 60/.test(l));
  const rest=t.slice(j+1).split('\n').filter(l=>/^Pid /.test(l));
  document.getElementById('rd-rt').textContent=lines.map(l=>l.replace(/(-id [0-9a-f]{12})[0-9a-f]{52}/,'$1...')).join('\n')+'\n\n$ docker inspect (the sleep container)\n'+rest.join('\n');
})();
