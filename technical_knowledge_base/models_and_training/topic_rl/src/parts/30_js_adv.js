// ---- Advanced tab: the weights gamma^k of a reward k steps ahead, 30 steps, computed from the formula (replaces the old 3D loop stage's steps 4 to 6) ----
(function(){
  const el=document.getElementById('ad-gf');if(!el||!window.RD)return;
  let gam=0.9;
  function draw(){if(el.offsetParent===null)return;const w=Math.max(260,Math.min(560,el.clientWidth||400)),h=190,L=34,R=8,T=14,B=30,n=30,bw=(w-L-R)/n;let s='',wk=1,sum=0,lastW=1;
    for(const v of [0,0.5,1]){const y=T+(h-T-B)*(1-v);s+='<line x1="'+L+'" x2="'+(w-R)+'" y1="'+y+'" y2="'+y+'" stroke="var(--line)"/>'+RD.t(L-5,y+4,String(v),{a:'end',fs:11,fill:'var(--mute)'})}
    for(let k=0;k<n;k++){const bh=(h-T-B)*wk;s+='<rect x="'+(L+k*bw+bw*.12).toFixed(1)+'" y="'+(T+(h-T-B)-bh).toFixed(1)+'" width="'+(bw*.76).toFixed(1)+'" height="'+bh.toFixed(1)+'" fill="var(--c1)" fill-opacity=".7" rx="1.5"/>';
      if(k%5===0||k===n-1)s+=RD.t(L+k*bw+bw/2,h-14,String(k),{a:'middle',fs:11,fill:'var(--mute)'});sum=sum+wk;lastW=wk;wk=wk*gam}
    s+=RD.t((L+w-R)/2,h-1,'k, steps ahead',{a:'middle',fs:11,fill:'var(--mute)'});
    el.innerHTML='<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="Discount weights">'+s+'</svg>';
    const fx=v=>String(+v.toFixed(2));
    document.getElementById('ad-gc').innerHTML='<b>γ = '+gam+'</b>: the bar at <i>k</i> is the weight γ<sup><i>k</i></sup>. The step 29 weight is '+fx(lastW)+'; the 30 weights drawn add up to '+fx(sum)+(gam<1?', and all of them, for ever, to 1/(1 − γ) = '+fx(1/(1-gam))+'.':': with γ = 1 the sum grows with every step, so a return stays finite only for walks that end. In the room every walk of the lesson\'s policies ends; a policy that never ends just has return −∞, the worst possible.')}
  RD.seg(document.getElementById('ad-gg'),m=>{gam=+m;draw()});
  (window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(()=>setTimeout(draw,0));
  addEventListener('resize',()=>draw());draw();
})();
