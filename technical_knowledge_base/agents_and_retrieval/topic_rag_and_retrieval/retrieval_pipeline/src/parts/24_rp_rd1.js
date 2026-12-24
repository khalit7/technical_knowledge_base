// ---- Advanced tab, part 1: the question to predict, small-to-big bars
(function(){
  const $=id=>document.getElementById(id),D=RP.D,E=RP.esc,f3=RP.f3,pct=RP.pct;
  // predict-then-reveal
  document.querySelectorAll('#t-adv .prd').forEach(p=>{const ans=+p.dataset.ans;const bs=[...p.querySelectorAll('.opts button')];
    bs.forEach((b,i)=>b.addEventListener('click',()=>{bs.forEach((x,j)=>{x.classList.toggle('right',j===ans);x.classList.toggle('wrong',j===i&&i!==ans)});
      const a=p.querySelector('.ans');a.hidden=false;let v=a.querySelector('.verdict');if(!v){a.insertAdjacentHTML('afterbegin','<span class="verdict"></span>');v=a.querySelector('.verdict')}v.textContent=i===ans?'Right.':'Not quite.'}))});
  // 1.5 small to big
  function pcChart(){const el=$('rp-pc-chart');const S=(D.parent_child||{}).strategies;if(!S)return;
    el.innerHTML=Object.keys(S).map(n=>{const v=S[n].budget['1024'],a=S[n].answer['1024'];
      const lab=n.replace(' (retrieve = return)',': retrieve and return the same unit').replace('sentence window: ','sentence window, ');
      return '<div style="margin:6px 0 2px;font-size:12.5px">'+E(lab)+'</div>'+RP.bars([{name:'evidence covered',v:v,color:'var(--c1)'},{name:'answer string',v:a,color:'var(--c3)'}],1)}).join('')}
  RD.onRender(pcChart,'t-adv');RD.onResize(pcChart,'t-adv');
})();
