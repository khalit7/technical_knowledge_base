// The rule of the live box, without any page (lesson9/check_rule.mjs compares it with the runs). Round numbers of the lesson, in ms:
// 180 for a question on an open connection; +80 when later packets reveal a loss; +280 (TCP's timer) when nothing follows the lost packet.
(function(root){
  function rule(way,n,lose){const bad=lose==='none'?0:lose==='first'?1:Math.floor(n/2),A=[];
    if(way==='six'||way==='each'){const free=Array(way==='six'?Math.min(6,n):n).fill(0);
      for(let q=1;q<=n;q++){let c=0;free.forEach((t,i)=>{if(t<free[c])c=i});const from=free[c],to=from+180+(q===bad?280:0);free[c]=to;A.push({q,c,from,to,late:q===bad})}}
    else for(let q=1;q<=n;q++){const late=bad>0&&(way==='h2'?q>=bad:q===bad);A.push({q,c:0,from:0,to:180+(late?80:0),late})}
    return A}
  root.H9R={rule};if(typeof module!=='undefined')module.exports=root.H9R;
})(typeof window!=='undefined'?window:globalThis);
