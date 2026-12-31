// ---- Advanced tab: the choosing tree ----
(function(){
  const T=RD.t;
  const rect=(x,y,w,h,f,s,r)=>'<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" rx="'+(r==null?6:r)+'" fill="'+f+'" stroke="'+s+'"/>';
  // ---- section 9: choosing, as a tree ----
  (function(){const el=document.getElementById('rd-ch-svg');if(!el)return;
    const R=[[0,'What does the work wait on?','q'],[1,'I/O: thousands of connections, async libraries?','q'],[2,'yes: one event loop (asyncio, uvloop, tokio)','a'],[2,'no: a thread pool (blocking libraries)','a'],
      [1,'CPU: is the hot loop Python?','q'],[2,'yes: processes, or free-threaded threads','a'],[2,'no (NumPy, PyTorch drop the GIL): threads','a']];
    function draw(){const W=Math.min(760,RD.width(el)),rh=26,ind=W<460?16:26,H=R.length*rh+6;let s='';
      R.forEach(([d,t,k],i)=>{const y=4+i*rh,x=6+d*ind;
        if(d>0){let p=i-1;while(p>=0&&R[p][0]>=d)p--;const px=6+(d-1)*ind+6,py=4+p*rh+rh-6;
          s+='<path d="M'+px+' '+py+' V'+(y+rh/2-2)+' H'+(x-2)+'" fill="none" stroke="var(--mute)"/>';}
        if(k==='a')s+=rect(x,y+2,Math.min(W-x-4,t.length*6.6+16),rh-6,'var(--acc2)','var(--acc)',5);
        s+=T(x+(k==='a'?8:0),y+17,t,{fs:k==='q'?12:11.5,w:k==='q'?600:400});});
      el.innerHTML=RD.svg(W,H,s,'Decision tree: threads, processes or an event loop');}
    RD.onRender(draw,'t-adv');RD.onResize(draw,'t-adv');draw();})();
})();
