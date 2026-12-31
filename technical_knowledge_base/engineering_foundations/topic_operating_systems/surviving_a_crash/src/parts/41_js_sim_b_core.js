// ---- the crash simulator's rules (checked against sim/ref_crash.py; from the root page's simulators) ----
(function(root){const SC={};
// ---------- crash consistency (ref_crash.py) ----------
SC.MODES={none:[['I','B','D']],data:[['TxB','jI','jB','jD'],['TxE'],['I','B','D']],data_onebatch:[['TxB','jI','jB','jD','TxE'],['I','B','D']],
  ordered:[['D','TxB','jI','jB'],['TxE'],['I','B']],meta_data_late:[['TxB','jI','jB'],['TxE'],['I','B','D']]};
function combos(arr,k){const o=[];(function rec(st,acc){if(acc.length===k){o.push(acc.slice());return}for(let i=st;i<arr.length;i++){acc.push(arr[i]);rec(i+1,acc);acc.pop()}})(0,[]);return o}
SC.crashStates=function(mode){const g=SC.MODES[mode],o=[];g.forEach((blocks,gi)=>{for(let k=0;k<blocks.length;k++)for(const sub of combos(blocks,k)){if(gi>0&&k===0)continue;o.push([gi,sub])}});o.push([g.length,[]]);return o};
SC.diskAfter=function(mode,g,sub){const done=new Set(sub);SC.MODES[mode].slice(0,g).forEach(gr=>gr.forEach(b=>done.add(b)));
  const disk={I:done.has('I')?'v2':'v1',B:done.has('B')?'v2':'v1',D:done.has('D')?'Db':'garbage'};const jr={};['TxB','jI','jB','jD','TxE'].forEach(k=>jr[k]=done.has(k));return{disk,jr}};
SC.recover=function(mode,disk,jr){const d=Object.assign({},disk);let action='';
  if(mode==='none'){if(d.I==='v2'&&d.B==='v1'){d.B='v2';action='fsck: the inode points at block 5 but the bitmap says free; fsck trusts the inode and marks it used'}
    else if(d.I==='v1'&&d.B==='v2'){d.B='v1';action='fsck: block 5 is marked used but no inode points at it; fsck frees it (no leak)'}
    else action='fsck: inode and bitmap agree; nothing to fix (fsck cannot check what is inside a data block)'}
  else if(jr.TxE){d.I='v2';d.B='v2';const all=[].concat(...SC.MODES[mode]);
    if(all.indexOf('jD')>=0){d.D=jr.jD?'Db':'garbage';action="replay: TxE is on disk, so the transaction is committed; copy I, B and the journal's copy of block 5 into place"}
    else action='replay: TxE is on disk, so the transaction is committed; copy I and B into place (data is not in the journal)'}
  else action='no TxE on disk: the transaction never committed; recovery skips it';
  return{final:d,action}};
SC.classify=d=>(d.I==='v1'&&d.B==='v1')?'old':(d.I==='v2'&&d.B==='v2')?(d.D==='Db'?'new':'garbage'):'inconsistent';
SC.crashTable=function(mode){return SC.crashStates(mode).map(([g,sub])=>{const da=SC.diskAfter(mode,g,sub),rc=SC.recover(mode,da.disk,da.jr);
  return{group:g,persisted:sub,disk:da.disk,before:SC.classify(da.disk),after:SC.classify(rc.final),final:rc.final,action:rc.action}})};
root.SIMCORE=SC;if(typeof module!=='undefined'&&module.exports)module.exports=SC;
})(typeof window!=='undefined'?window:globalThis);
