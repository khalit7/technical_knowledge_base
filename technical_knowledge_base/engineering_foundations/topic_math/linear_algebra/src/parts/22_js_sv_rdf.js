// ---- Advanced tab: helpers shared by its figures (RDF), the GPT-2 table, the LoRA spectra and the embedding facts, all from LA_DATA ----
(function(){
  const D=window.LA_DATA,F=LA.fixed,$=id=>document.getElementById(id);
  // arrow from (x1,y1) to (x2,y2) in screen coordinates
  const arrow=(x1,y1,x2,y2,col,w,dash)=>{const a=Math.atan2(y2-y1,x2-x1),h=8;
    return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+col+'" stroke-width="'+(w||2)+'"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>'+
      '<polygon points="'+x2+','+y2+' '+(x2-h*Math.cos(a-0.4))+','+(y2-h*Math.sin(a-0.4))+' '+(x2-h*Math.cos(a+0.4))+','+(y2-h*Math.sin(a+0.4))+'" fill="'+col+'"/>'};
  window.RDF={arrow};
  // ---------- 14. GPT-2 low-rank table ----------
  const k90=s=>{const t=s.reduce((a,v)=>a+v*v,0);let c=0;for(let i=0;i<s.length;i++){c+=s[i]*s[i];if(c>=0.9*t)return i+1}return s.length};
  window.RDF.k90=k90;
  const NAMES={W_Q:'Query W_Q',W_K:'Key W_K',W_V:'Value W_V',W_O:'Attention output W_O',W_in:'MLP input (768 to 3072)',W_out:'MLP output (3072 to 768)'};window.RDF.NAMES=NAMES;
  function lowtab(){const el=$('rd-low-tab');if(!el)return;const L=k=>(k||[]).find(p=>p[0]===64);
    let h='<table class="mini"><thead><tr><th>Layer 5 matrix</th><th class="num">k90 real</th><th class="num">k90 random</th><th class="num">Output error at k = 64</th><th class="num">Loss at k = 64</th></tr></thead><tbody>';
    Object.keys(D.mats).forEach(n=>{const m=D.mats[n],l=L(m.loss_k);h+='<tr><td>'+NAMES[n]+'</td><td class="num">'+k90(m.s)+'</td><td class="num">'+k90(m.rand_s)+'</td><td class="num">'+(100*m.out_err[63]).toFixed(0)+'%</td><td class="num">'+l[1].toFixed(3)+' (+'+(l[1]-D.base_loss).toFixed(2)+')</td></tr>'});
    el.innerHTML=h+'</tbody></table>';$('rd-low-base').textContent=D.base_loss.toFixed(3);
    $('rd-low-whole').innerHTML='all 48 matrices: '+D.whole.map(w=>Math.round(w.frac*100)+'% of rank, loss '+w.loss.toFixed(2)).join('; ');
    }
  // ---------- 14. LoRA spectra ----------
  function lora(){const el=$('rd-lora-svg');if(!el)return;const W=RD.width(el),two=W>=560,pw=two?(W-20)/2:W,ph=210,H=two?ph:2*ph+16;let b='';
    D.lora.forEach((L,j)=>{const ox=two?j*(pw+20):0,oy=two?0:j*(ph+16),l=ox+38,r=ox+pw-8,t=oy+22,bt=oy+ph-28,n=L.r+1;
      const X=i=>l+(i-1)/(n-1)*(r-l),Y=v=>bt-v*(bt-t);
      b+=RD.t(ox+4,oy+12,L.name.split('/')[1]+' (r = '+L.r+', α = '+L.alpha+')',{fs:11.5,w:600});
      [0,0.5,1].forEach(v=>{b+='<line x1="'+l+'" y1="'+Y(v)+'" x2="'+r+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-4,Y(v)+4,v.toFixed(1),{fs:10,a:'end',fill:'var(--mute)'})});
      const med=[];for(let i=0;i<n;i++){const vs=L.layers.map(x=>x.s[i]/x.s[0]).sort((a,c)=>a-c);med.push(vs[Math.floor(vs.length/2)])}
      L.layers.forEach(x=>{b+='<polyline points="'+x.s.slice(0,n).map((v,i)=>X(i+1).toFixed(1)+','+Y(v/x.s[0]).toFixed(1)).join(' ')+'" fill="none" stroke="var(--c'+(j?4:1)+')" stroke-opacity=".3"/>'});
      b+='<polyline points="'+med.map((v,i)=>X(i+1).toFixed(1)+','+Y(v).toFixed(1)).join(' ')+'" fill="none" stroke="var(--c'+(j?4:1)+')" stroke-width="2.6"/>';
      const ticks=L.r<=8?[1,2,4,6,8,9]:[1,8,16,24,33];ticks.forEach(i=>{b+=RD.t(X(i),bt+14,String(i),{fs:10,a:i===n?'end':'middle',fill:'var(--mute)'})});
      b+=RD.t((l+r)/2,bt+26,'singular value index i',{fs:10,a:'middle',fill:'var(--mute)'})});
    el.innerHTML=RD.svg(W,H,b,'Singular values of two real LoRA updates');
    const frac=L=>{const f=L.layers.map(x=>{const t=x.s.reduce((a,v)=>a+v*v,0);return x.s[0]*x.s[0]/t}).sort((a,c)=>a-c);const m=f.length/2;return (f[m-1]+f[m])/2};
    const fa=frac(D.lora[0]),fb=frac(D.lora[1]);$('rd-lora-top1a').textContent=Math.round(fa*100)+'%';$('rd-lora-top1b').textContent=Math.round(fb*100)+'%';
    $('rd-lora-cap').innerHTML='Each thin line is one of the 12 layers: the singular values of ΔW = (α/r)BA for the whole <code>c_attn</code> matrix, divided by the largest; the thick line is the median. The value at index r + 1 is zero (about 10⁻¹⁴ before rounding). Adapters: '+D.lora.map(L=>'<code>'+L.name+'</code> (revision '+L.rev.slice(0,7)+')').join(' and ')+', read with PyTorch, base GPT-2 small.'}
  function attn(){const a=$('rd-attn-randcos');if(a)a.textContent=D.emb_rand_cos_mean.toFixed(2);const m=$('rd-attn-mean');if(m)m.textContent=Math.round(D.emb_mean_ratio*100)+'%';
    const q=$('rd-attn-qkrank');if(q)q.textContent=D.head0_qk_rank}
  lowtab();attn();RD.onRender(lora);RD.onResize(lora);lora();
})();
