// The rule of the lesson, without any page: the careful start, then the smaller of window / trip and bandwidth. The same as src/lesson3/rule.py (check_rule.mjs compares them).
(function(root){
  function rule(size,trip,bw,win){let may=14480,at=trip,left=size,n=1,held=false;const fill=bw*trip;
    for(;;){const b=Math.min(may,win);if(may>=win&&left>win)held=true;
      if(b>=fill||b>=left)return {s:at+left/bw,trips:n,fill,by:b>=fill&&size>fill?'line':held?'window':'trips'};left-=b;at+=trip;may*=2;n++}}
  root.FLR={rule};if(typeof module!=='undefined')module.exports=root.FLR;
})(typeof window!=='undefined'?window:globalThis);
