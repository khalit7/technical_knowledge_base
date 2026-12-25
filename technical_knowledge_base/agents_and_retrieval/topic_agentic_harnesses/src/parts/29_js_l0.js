// ---- Lesson 0: the loop, step by step on the recorded tiny task, and the window at each reply. Drawings: src/world/world_draw.js ----
(function(){
  const $=id=>document.getElementById(id),D=window.FNW_DATA;
  const S=[['list',0,2],['model',1,3],['tool',1,4],['model',2,5],['tool',2,6],['model',3,7],['tool',3,8],['end',4,9]];   // [lit part, reply, messages so far]
  const draw=i=>{const s=S[i];FNW.draw($('l0-lf'),'loop',{at:s[0],reply:s[1]||undefined});FNW.draw($('l0-lm'),'messages',{upto:s[2],from:i?s[2]-1:0,cut:260,fresh:i>0})};
  const a=RD.anim({card:'l0-lc',ctl:'l0-lk',n:S.length,list:'sx-l0-l',ms:5200,label:'Step of the task',draw});
  const win=()=>FNW.draw($('l0-wf'),'window',{});
  RD.onRender(win);RD.onResize(()=>{a.redraw();win()});win();
})();
