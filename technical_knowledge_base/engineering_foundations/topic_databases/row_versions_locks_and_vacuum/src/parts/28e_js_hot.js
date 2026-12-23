// ---- A4: the same update on a full page and on a page with room (data from SE.m1, printed by pageinspect; copied from the storage page) ----
(function(){
  const $=id=>document.getElementById(id);if(!$('pg-upd'))return;const M=SE.m1,esc=RD.esc;
  // t_infomask and t_infomask2 bits (src/include/access/htup_details.h)
  const IM=[[0x0001,'has nulls'],[0x0002,'has variable-width columns'],[0x0004,'has TOASTed values'],[0x0100,'xmin committed'],[0x0200,'xmin invalid (aborted)'],[0x0400,'xmax committed'],[0x0800,'xmax invalid (no deleter)'],[0x2000,'this is an updated version']];
  const im=v=>IM.filter(([b])=>v&b).map(x=>x[1]).join(', ')||'none';
  const im2=v=>(v&0x7ff)+' columns'+(v&0x4000?', HOT updated (a newer version follows on this page)':'')+(v&0x8000?', heap-only tuple (no index entry points here)':'');
  // update
  function upd(m){let h;
    if(m==='full'){const o=M.after_update_page.find(x=>x.t_xmax!=='0');
      h='<p>Message 60 sits in slot '+o.lp+' of page 1, which is full. <code>UPDATE messages SET tokens = tokens + 1 WHERE id = 60</code>:</p><dl class="kv"><dt>Old version</dt><dd>ctid (1,'+o.lp+'), xmax set to '+esc(o.t_xmax)+' (the updating transaction), t_ctid now points to '+esc(o.t_ctid)+'</dd><dt>New version</dt><dd>'+esc(M.update_new_ctid)+': the last page of the table, because page 1 had no room</dd><dt>Indexes</dt><dd>Every index (primary key and chat_id) gets a new entry pointing to '+esc(M.update_new_ctid)+'. Statistics: n_tup_hot_upd = '+M.hot_stats.find(x=>x.relname==='messages').n_tup_hot_upd+'</dd></dl>'}
    else{const o=M.hot_page.find(x=>x.hot_updated),n=M.hot_page.find(x=>x.heap_only);
      h='<p>A copy of the first 2,000 messages, created <code>WITH (fillfactor = 90)</code>, so every page keeps about 800 bytes free. The same kind of update on message 10:</p><dl class="kv"><dt>Old version</dt><dd>ctid (0,'+o.lp+'), xmax '+esc(o.t_xmax)+', t_ctid '+esc(o.t_ctid)+', infomask2 '+o.t_infomask2+': '+im2(o.t_infomask2)+'</dd><dt>New version</dt><dd>ctid (0,'+n.lp+') on the same page, infomask2 '+n.t_infomask2+': '+im2(n.t_infomask2)+'</dd><dt>Indexes</dt><dd>Untouched: an index lookup still finds (0,'+o.lp+') and follows the chain inside the page. Statistics: n_tup_hot_upd = '+M.hot_stats.find(x=>x.relname==='m_ff').n_tup_hot_upd+'</dd></dl>'}
    $('pg-upd-out').innerHTML=h}
  RD.seg($('pg-upd'),upd);
  upd('full');
})();
