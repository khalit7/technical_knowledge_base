// One resolver, one name, one move: which answer does each question get? Without any page: used by the live box and the timeline and, in node, by lesson4/check_model.mjs, which compares it with the recorded runs.
(function(root){
  // ttl and move in seconds, asks: the moments of asking. Returns {answers: [{t, isNew, left, fresh}], spans: [{from, to, isNew}], wrong: [from, to] or null, wrongAsks}
  function memory(o){const A=o.asks.slice().sort((a,b)=>a-b),answers=[],spans=[];let m=null;
    for(const t of A){let fresh=false;if(!m||t>=m.to){m={from:t,to:t+o.ttl,isNew:t>=o.move};spans.push(m);fresh=true}answers.push({t,isNew:m.isNew,left:m.to-t,fresh})}
    const w=spans.find(s=>!s.isNew&&s.to>o.move);return {answers,spans,wrong:w?[Math.max(o.move,w.from),w.to]:null,wrongAsks:answers.filter(a=>!a.isNew&&a.t>=o.move).length}}
  function parse(s){const P=String(s).split(/[\s,;]+/).filter(Boolean);if(!P.length)return {err:'Write at least one second, for example 0, 20, 45.'};if(P.some(p=>!/^\d{1,3}$/.test(p)||+p>200))return {err:'Write whole seconds from 0 to 200 with commas between them, for example 0, 20, 45.'};if(P.length>10)return {err:'Ten questions are the most that fit into the picture.'};return {asks:[...new Set(P.map(Number))].sort((a,b)=>a-b)}}
  const api={memory,parse};root.DNM=api;if(typeof module!=='undefined')module.exports=api;
})(typeof window!=='undefined'?window:globalThis);
