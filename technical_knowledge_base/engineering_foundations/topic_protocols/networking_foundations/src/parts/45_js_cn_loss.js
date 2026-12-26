// The live box of section 6 as a pure function (no page needed; lesson2/check_loss.mjs compares it with the eleven recorded cases).
// Five packets of 1,000 bytes leave at 0, 1, 2, 3, 4 ms; one way takes 40 ms. lose: {kind: 'data' | 'conf' | '', k: 1 to 5}
(function(root){
const ONE=40,TRIP=80,RESERVE=200,N=5;
function run(lose){lose=lose||{};const msgs=[],have=[0,0,0,0,0],conf=[];const upTo=()=>{let k=0;while(k<N&&have[k])k++;return k};
  for(let k=1;k<=N;k++){const at=k-1,lost=lose.kind==='data'&&lose.k===k;msgs.push({from:0,to:1,at,took:ONE,k,lost});if(!lost){have[k-1]=1;conf.push({at:at+ONE,n:upTo()*1000+1,k})}}
  let last=-1,news=0,known=0,repeats=0,again=null,why='';
  for(const c of conf){const lost=lose.kind==='conf'&&lose.k===c.k;msgs.push({from:1,to:0,at:c.at,took:ONE,n:c.n,lost});if(lost)continue;const t=c.at+ONE,k=(c.n-1)/1000;if(k>known){known=k;news=t;repeats=0}else{repeats++;if(repeats===3&&again===null){again=t;why='repeats'}}}
  if(known<N&&again===null){if(repeats>0){again=known+TRIP+TRIP/4;why='few'}else{again=news+TRIP+RESERVE;why='timer'}}   // packet known+1 left at `known` ms
  let done=known===N?news:null;
  if(again!==null){msgs.push({from:0,to:1,at:again,took:ONE,k:known+1,again:true});msgs.push({from:1,to:0,at:again+ONE,took:ONE,n:N*1000+1});done=again+TRIP}
  const reads=lose.kind==='data'?again+ONE:N-1+ONE;
  return {msgs,again,packet:again===null?null:known+1,repeats,why,done,reads}}
root.CNL={run};
})(typeof window!=='undefined'?window:globalThis);
