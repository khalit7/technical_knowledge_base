// copied from data_mixing's 23_js_mx2_rd.js (its predict-then-reveal block only) by src/lesson/make_old.py
(function(){
  document.querySelectorAll('.mx2-pred').forEach(p=>{
    p.querySelectorAll('.opts button').forEach(b=>b.addEventListener('click',()=>{
      p.querySelectorAll('.opts button').forEach(x=>{x.classList.toggle('right',x.dataset.o===p.dataset.ans);x.classList.toggle('wrong',x===b&&x.dataset.o!==p.dataset.ans)});
      p.querySelector('.ans').hidden=false}))});
})();
