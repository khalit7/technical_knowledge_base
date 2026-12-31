// ---- Reading tab figures added in the 2026-10-24 rebuild: hero, blk-mq and NVMe queues, FTL stepper, VFS objects,
// fsync error before/after, jbd2 commit stepper, data paths, NFS close-to-open. Static figures are drawn at the measured
// width; the steppers use RD.anim (play once in view, step lists on the left). The hero is now a 3D stage (31_js_sc_hero.js). ----
(function(){
const D=window.ST_DATA,$=id=>document.getElementById(id),esc=RD.esc,T=RD.t;
const med=(sh,m)=>D.sync.find(r=>r.fs==='ext4'&&r.shape===sh&&r.mode===m).med;
const f0=x=>Math.round(x).toLocaleString('en-US'),f1=x=>(Math.round(x*10)/10).toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1});
const us=x=>(x<10?f1(x):f0(x))+' us';
const marker=id=>'<defs><marker id="'+id+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--mute)"/></marker></defs>';
const box=(x,y,w,h,cls,dash)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h+'" rx="6" class="'+(cls||'vbox')+'"'+(dash?' stroke-dasharray="4 3" fill="none"':'')+'/>';
const line=(x1,y1,x2,y2,id,o)=>{o=o||{};return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" stroke="'+(o.c||'var(--mute)')+'" stroke-width="'+(o.w||1.5)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(id?' marker-end="url(#'+id+')"':'')+'/>'};
const draws=[];const reg=f=>{draws.push(f);f()};
RD.onRender(()=>draws.forEach(f=>f()),'t-adv');RD.onResize(()=>draws.forEach(f=>f()),'t-adv');

// ---- section 5: fsync error reporting, before and after errseq_t ----
if($('rd-fe-card')){
  const S={old:[
    ['write() on A returns','dirty: the new checkpoint bytes','none','',''],
    ['writeback fails: the device returns EIO','marked clean, but the bytes never reached the disk; may be dropped','an error flag (AS_EIO) on the file\'s mapping','',''],
    ['B calls fsync first','unchanged','flag reported and cleared','','<span class="pill bad">EIO</span>'],
    ['A calls fsync','unchanged','none left','<span class="pill ok">0: success</span> A believes the checkpoint is durable','<span class="pill bad">EIO</span>'],
    ['A calls fsync again','unchanged','none','<span class="pill ok">0</span> the loss is silent','<span class="pill bad">EIO</span>']],
   new:[
    ['write() on A returns','dirty: the new checkpoint bytes','errseq_t: counter 0','A sampled 0 at open','B sampled 0 at open'],
    ['writeback fails: the device returns EIO','write failed; the page may be dropped','errseq_t: counter 1, EIO','',''],
    ['B calls fsync first','unchanged','B\'s sample moves to 1','','<span class="pill bad">EIO</span>'],
    ['A calls fsync','unchanged','A\'s sample moves to 1','<span class="pill bad">EIO</span> A knows: rewrite from memory','<span class="pill bad">EIO</span>'],
    ['A calls fsync again','unchanged','nothing new since A\'s sample','<span class="pill ok">0</span> a retry looks like success; the data is still gone','<span class="pill bad">EIO</span>']]};
  let mode='old';
  const draw=i=>{const s=S[mode][i];let a='',b='';for(let k=0;k<=i;k++){if(S[mode][k][3])a=S[mode][k][3];if(S[mode][k][4])b=S[mode][k][4]}
    $('rd-fe').innerHTML='<p class="small" style="margin:4px 0"><b>'+esc(s[0])+'</b></p><div class="tw"><table class="tbl-sm nar"><tbody><tr><td><b>page in the cache</b></td><td>'+s[1]+'</td></tr><tr><td><b>error record</b></td><td>'+s[2]+'</td></tr><tr><td><b>fsync on A</b></td><td>'+(a||'not called yet')+'</td></tr><tr><td><b>fsync on B</b></td><td>'+(b||'not called yet')+'</td></tr></tbody></table></div>';
};
  const an=RD.anim({card:'rd-fe-card',ctl:'rd-fe-ctl',n:5,draw,ms:4200,label:'Step',list:'sx-fe-old'});
  RD.seg($('rd-fe-mode'),m=>{mode=m;['old','new'].forEach(x=>$('sx-fe-'+x).hidden=x!==m);an.reset(5,'sx-fe-'+m)});
}

// ---- section 9: NFS close-to-open between ranks and a restarted node ----
function nfs(){const el=$('rd-nfs');if(!el)return;const W=Math.min(760,RD.width(el)),nar=W<520;
  const P=['rank 7 (node A)','rank 0','NFS server','restart (node B)'],PS=['rank 7','rank 0','server','node B'];
  const m=nar?34:60,x=i=>m+i*(W-2*m)/3,top=34,dy=nar?38:34;
  const M=[[0,0,'write(): only in A\'s page cache'],[0,2,'close(): WRITE + COMMIT'],[0,1,'barrier: shard closed'],[1,2,'marker: write, close'],[3,2,'open(marker): GETATTR'],[3,2,'open(shard): GETATTR, READ'],[3,3,'sees the new shard']];
  let g=marker('rdNa');const H=top+dy*(M.length+0.6);
  P.forEach((p,i)=>{g+=T(x(i),14,nar?PS[i]:p,{a:'middle',w:600})+line(x(i),20,x(i),H-4,null,{c:'var(--line)',w:1.5,d:i===2?'':'3 3'})});
  M.forEach((mm,k)=>{const y=top+dy*(k+0.5);
    if(mm[0]===mm[1]){const left=mm[0]===3;const tx=left?x(3)-6:x(0)+6;
      g+='<circle cx="'+x(mm[0])+'" cy="'+y+'" r="4" fill="'+(k===6?'var(--good)':'var(--c5)')+'"/>'+T(tx,y+4,mm[2],{a:left?'end':'start',fill:k===6?'var(--good)':'var(--mute)'});return}
    const x1=x(mm[0]),x2=x(mm[1]);g+=line(x1,y+6,x2+(x2>x1?-3:3),y+6,'rdNa',{c:'var(--acc)',w:1.6});
    g+=(nar&&mm[2].length>22?T(Math.max(x1,x2)-4,y,mm[2],{a:'end'}):T((x1+x2)/2,y,mm[2],{a:'middle'}))});
  el.innerHTML=RD.svg(W,H,g,'Sequence: rank 7 closes its shard to the server, rank 0 writes the marker after a barrier, node B opens marker then shard')}
reg(nfs);
})();
