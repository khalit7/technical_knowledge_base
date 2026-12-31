// ---- Reading tab: numbers filled from the recorded data, the stack diagram, bar charts and the writeback timeline ----
(function(){
const D=window.ST_DATA,$=id=>document.getElementById(id),esc=RD.esc;
const f0=x=>Math.round(x).toLocaleString('en-US'),f1=x=>(Math.round(x*10)/10).toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1});
const set=(id,v)=>{const e=$(id);if(e)e.textContent=v};
const sync=(fs,shape,mode)=>D.sync.find(r=>r.fs===fs&&r.shape===shape&&r.mode===mode);
const ck=l=>D.ckpt.find(r=>r.label.indexOf(l)===0);
// ---- horizontal bars in HTML (labels never clip at phone width) ----
// rows: [{l,v,txt,c,sub,ghost}] ; opts {max, log}
function bars(el,rows,o){o=o||{};const mx=o.max||Math.max(...rows.map(r=>r.v));
  const sc=v=>o.log?Math.max(0,Math.log10(Math.max(v,o.lmin||1))-Math.log10(o.lmin||1))/(Math.log10(mx)-Math.log10(o.lmin||1)):v/mx;
  el.innerHTML='<div class="hb">'+rows.map(r=>'<div class="l">'+r.l+'</div><div class="r"><span class="bar'+(r.ghost?' ghost':'')+'" style="width:calc('+(Math.max(0.004,sc(r.v))*78).toFixed(2)+'% );--bc:'+(r.c||'var(--acc)')+'"></span><span class="v">'+r.txt+'</span></div>'+(r.sub?'<div class="sub">'+r.sub+'</div>':'')).join('')+'</div>'}
RD.bars=bars;
// ---- the numbers below the one-screen table and the checkpoint caption are static text since 2026-10-24; check_embed.py checks them ----
const safe=ck('tmp + fsync'),naive=ck('torch.save straight'),dirm=/directory fsync ([\d.]+) ms/.exec(safe.note);
// ---- section 5: durability costs ----
const ML={none:'write only',fsync:'+ fsync',fdatasync:'+ fdatasync',odsync:'O_DSYNC',sfr:'+ sync_file_range'};
function drawSC(fs){const rows=[];['overwrite','append'].forEach(sh=>['none','sfr','fdatasync','odsync','fsync'].forEach(m=>{const r=sync(fs,sh,m);rows.push({l:sh+', '+ML[m],v:r.med,txt:f1(r.med)+' us (p99 '+f0(r.p99)+')',c:m==='none'?'var(--c3)':m==='sfr'?'var(--c5)':m==='fsync'?'var(--c2)':'var(--c1)'})}));
  bars($('rd-sc'),rows,{log:true,lmin:0.5,max:Math.max(...D.sync.map(r=>r.med))})}
RD.seg($('rd-sc-mode'),drawSC);drawSC('ext4');
// ---- sections 6 and 10: traces ----
$('rd-tr-naive').textContent=D.trace.naive;$('rd-tr-safe').textContent=D.trace.safe;$('rd-tr-dcp').textContent=D.trace.dcp;
// ---- section 7 ----
$('rd-jbd2').textContent='$ cat /proc/fs/jbd2/vda1-8/info\n'+D.jbd2;
// ---- section 10: checkpoints ----
set('rd-ck-state',D.ckpt_state);
const CK=[['torch.save straight','torch.save(state, path)','var(--c2)'],['torch.save + flush + fsync','torch.save + fsync','var(--c1)'],['tmp + fsync','tmp, fsync, rename, fsync(dir)','var(--c3)'],
 ['dcp.save FileSystemWriter(sync_files=True, thread_count=1)','dcp.save, sync_files=True','var(--c4)'],['dcp.save FileSystemWriter(sync_files=False','dcp.save, sync_files=False','var(--c5)'],['dcp.save FileSystemWriter(sync_files=True, thread_count=4)','dcp.save, 4 writer threads','var(--c4)'],['dcp.async_save','dcp.async_save (total)','var(--c6)']];
bars($('rd-ck'),CK.map(c=>{const r=ck(c[0]);return {l:c[1],v:r.med,txt:f0(r.med)+' ms, '+f1(r.dirty)+' MiB dirty after',c:c[2],sub:r.note&&r.note.indexOf('files:')<0?esc(r.note.replace(/[()]/g,'')):(r.note?esc(r.note):'')}}));
})();
