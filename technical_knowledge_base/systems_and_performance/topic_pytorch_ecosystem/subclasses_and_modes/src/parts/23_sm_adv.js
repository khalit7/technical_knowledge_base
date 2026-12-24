// ---- Advanced tab: data fills, quotes, tables (data: window.EXT from 22_sm_data.js; from the page Extending PyTorch) ----
window.EXTU=(function(){
  const E=window.EXT,esc=RD.esc;
  function get(path){let o=E;for(const k of path.split('/')){if(o==null)return undefined;o=o[/^\d+$/.test(k)&&Array.isArray(o)?+k:k]}return o}
  function fmt(v,f){
    if(v===undefined||v===null)return '?';
    if(f==='raw')return esc(Array.isArray(v)?'['+v.join(', ')+']':String(v));
    if(typeof v!=='number')return esc(String(v));
    if(f==='i')return Math.round(v).toLocaleString('en-US');
    if(f==='mb')return (v/1e6).toFixed(2);
    if(f==='e'){if(v===0)return '0';const s=v.toExponential(1).split('e');return s[0]+'&times;10<sup>'+(+s[1])+'</sup>'}
    if(/^\d$/.test(f||''))return v.toLocaleString('en-US',{minimumFractionDigits:+f,maximumFractionDigits:+f});
    return String(v);
  }
  function fill(root){(root||document).querySelectorAll('[data-v]').forEach(el=>{const [p,f]=el.dataset.v.split('|');el.innerHTML=fmt(get(p),f)})}
  function quotes(root){(root||document).querySelectorAll('[data-q]').forEach(el=>{const q=E.quotes[el.dataset.q];if(!q)return;
    if(el.classList.contains('ext-qh'))el.innerHTML='<a href="'+q.url+'" target="_blank" rel="noopener noreferrer"><code>'+esc(q.path)+'</code> lines '+q.first+(q.last>q.first?'&ndash;'+q.last:'')+'</a> ('+q.version+')';
    else el.textContent=q.text})}
  const tbl=(head,rows,cls)=>'<div class="tw"><table class="rd-tbl '+(cls||'')+'"><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
  function bars(el,items,unit,dec){const mx=Math.max(...items.map(i=>i.v));
    el.innerHTML=items.map(i=>'<div class="row'+(i.hl?' hl':'')+'"><div class="nm">'+i.k+(i.sub?'<span class="ml">'+i.sub+'</span>':'')+'</div><div class="track"><div class="fill" style="width:'+(100*i.v/mx).toFixed(1)+'%;background:'+(i.c||'var(--acc)')+'"></div></div><div class="val">'+i.v.toLocaleString('en-US',{minimumFractionDigits:dec,maximumFractionDigits:dec})+' '+unit+'</div></div>').join('')}
  // horizontal bars drawn as SVG at the measured width; items {k (plain text), sub, v, c}
  function svgBars(el,items,unit,dec){const W=RD.width(el),wide=W>=560,mx=Math.max(...items.map(i=>i.v));
    const lw=wide?Math.min(230,W*0.34):0,vw=78,bx=lw+4,bw=Math.max(60,W-bx-vw-6),rh=wide?34:46;let y=4,b='';
    items.forEach(i=>{const ty=wide?y+13:y+12,by=wide?y+3:y+18,w=Math.max(2,bw*i.v/mx);
      if(wide){b+=RD.t(0,ty,esc(i.k),{fs:12,fill:'var(--ink)'});if(i.sub)b+=RD.t(0,ty+14,esc(i.sub),{fs:12,fill:'var(--mute)'})}
      else{b+=RD.t(0,ty,esc(i.k)+(i.sub?'  ('+esc(i.sub)+')':''),{fs:12,fill:'var(--ink)'})}
      b+='<rect x="'+bx+'" y="'+by+'" width="'+w.toFixed(1)+'" height="16" rx="3" fill="'+(i.c||'var(--acc)')+'"/>';
      b+=RD.t(bx+w+5,by+12.5,i.v.toLocaleString('en-US',{minimumFractionDigits:dec,maximumFractionDigits:dec})+' '+unit,{fs:12,fill:'var(--ink)',w:600});
      y+=rh});
    el.innerHTML=RD.svg(W,y+2,b,'bar chart')}
  return {get,fmt,fill,quotes,tbl,bars,svgBars,esc};
})();
(function(){
  const E=window.EXT,U=window.EXTU,esc=RD.esc,$=id=>document.getElementById(id);
  U.fill($('t-adv'));U.quotes($('t-adv'));
  // A1 levels table
  const lv=E.levels;
  $('ext-lv-rows').innerHTML=[['function','<code>__torch_function__</code> (plain subclass)'],['dispatch','<code>__torch_dispatch__</code> wrapper, outputs rewrapped'],['dispatch_unwrap','<code>__torch_dispatch__</code> wrapper, plain outputs']].map(([k,l])=>'<tr><td>'+l+'</td><td>'+lv[k].nf+'</td><td>'+lv[k].nb+'</td><td><code>'+lv[k].loss_type+'</code></td><td><code>'+lv[k].grad_type+'</code></td></tr>').join('');
  // A3 int8 stats
  const q=E.int8,st=RD.stat;
  $('ext-int8-stats').innerHTML=st('Block weights, float32',(q.bytes_float/1e6).toFixed(2)+' MB',q.n_quantized+' matrices')+st('Same, Int8Weight',(q.bytes_int8/1e6).toFixed(2)+' MB','int8 qdata + float32 scales')+st('Loss, step 0',q.eager_loss.toFixed(6),'float32: '+E.sub_ref_loss.toFixed(6))+st('Parameters with gradients',q.trainable_with_grad+' of '+q.trainable,'trainable; '+q.frozen_int8+' int8 frozen');
  const ops=o=>Object.entries(o).map(([k,v])=>'<code>'+esc(k)+'</code> &times;'+v).join(', ');
  $('ext-int8-fw').innerHTML=ops(q.eager_forward_ops);$('ext-int8-bw').innerHTML=ops(q.eager_backward_ops);
  // A4 AOT graph excerpt and torchao calls
  $('ext-aot').textContent=q.aot_fw_head.slice(2,7).join('\n');
  const ao=E.real.find(r=>r.aten_calls);$('ext-ao-calls').innerHTML=ao?ao.aten_calls.map(c=>'<code>'+esc(c)+'</code>').join(', '):'';
  const fw=E.timing.int8_forward_cpu;
  const drawFw=()=>U.svgBars($('ext-int8-bars'),Object.entries(fw).map(([k,v])=>({k,v:v.median_ms,c:k.includes('int8')?'var(--c4)':'var(--c1)',sub:'runs '+v.runs_ms.join(', ')})),'ms',2);
  drawFw();RD.onRender(drawFw);RD.onResize(drawFw);
  // A5 real subclasses
  $('ext-real').innerHTML=U.tbl(['Tensor','Class','Inner tensors (from __tensor_flatten__)','Bytes'],E.real.map(r=>[esc(r.label),'<code>'+esc((r['class']||'').split('.').pop())+'</code>',
    r.inner?r.inner.map(i=>'<code>'+esc(i.name)+'</code> '+(i.dtype?esc(i.dtype.replace('torch.',''))+' ['+i.shape.join(', ')+']':esc(i.type||''))).join('<br>'):'(plain tensor: its own storage)',
    (r.inner_bytes||1048576).toLocaleString('en-US')]),'tbl-sm');
})();
