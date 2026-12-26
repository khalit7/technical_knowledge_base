// ---- lesson 6, the toy agreement: p = 19, g = 10. Pure functions, checked for all pairs of secrets by lesson6/check_lesson.mjs
window.L6T=(function(){const p=19,g=10;
  function steps(base,times){let x=base%p;const out=[{left:x}];for(let i=1;i<times;i++){const full=x*base,left=full%p;out.push({from:x,full,times:(full-left)/p,left});x=left}return out}   // base taken `times` times, the remainder of 19 after each multiplication
  const last=a=>a[a.length-1].left;
  function agree(a,b){const up=steps(g,a),down=steps(g,b),A=last(up),B=last(down),lap=steps(B,a),srv=steps(A,b),tries=[];for(let x=1;x<p;x++){const v=last(steps(g,x));tries.push(v);if(v===A)break}
    return {A,B,up,down,lap,srv,laptop:last(lap),server:last(srv),tries,found:tries.length,listener:last(steps(B,tries.length))}}
  return {p,g,steps,agree}})();
