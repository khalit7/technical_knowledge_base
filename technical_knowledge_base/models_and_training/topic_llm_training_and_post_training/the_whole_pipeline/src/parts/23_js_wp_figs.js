// ---- The whole pipeline: the Reading tab's five figures. Numbers are the lessons' recorded outputs (src/out/numbers.json, written by src/mk_numbers.py) and the recipes data (src/data/recipes.json); no network, no libraries ----
(function(){
  const $=id=>document.getElementById(id);
  if(!$('wp-f0'))return;
  const W=window.LTWD;
  const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' font-size="'+(o.fs||11)+'"'+(o.fill?' fill="'+o.fill+'"':' fill="var(--ink)"')+(o.w?' font-weight="'+o.w+'"':'')+'>'+s+'</text>'};
  const svg=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+esc(l)+'" style="max-width:100%;height:auto;display:block">'+b+'</svg>';
  const wid=el=>{const w=el&&el.clientWidth;return Math.max(260,Math.floor(w&&w>40?w:Math.min(560,(document.documentElement.clientWidth||600)-40)))};

  // 0: the pipeline (the course world's shared figure)
  function f0(){if(W)W.draw($('wp-f0'),'pipeline',{hl:['pretrain','sft','pref','rl']})}

  // 1: six measures, four checkpoints (null = not measured), gold where measured
  const CK=['base','SFT','DPO','GRPO'];
  const M=[
    {t:'All three words (the check)',v:[0.004,0.361,0.818,0.956],g:0.930,d:3,lo:0,hi:1},
    {t:'Story-words loss (forgetting)',v:[1.325,1.432,1.436,1.441],g:null,d:3,lo:1.2,hi:1.5},
    {t:'Uses of the words per answer',v:[null,5.7,9.7,12.8],g:7.8,d:1,lo:0,hi:14},
    {t:'Repeated 3-grams per answer',v:[null,5.03,4.60,5.88],g:4.12,d:2,lo:0,hi:7},
    {t:"owl-base's reading loss",v:[null,null,1.346,1.427],g:1.183,d:3,lo:1.0,hi:1.5},
    {t:'KL per answer from robin-sft',v:[null,0,6.07,15.77],g:null,d:2,lo:0,hi:17}];
  const CC=['var(--mute)','var(--c1)','var(--c2)','var(--c4)'];
  function f1(){const el=$('wp-f1');const w=wid(el),cols=w<460?2:3,gap=10,cw=(w-gap*(cols-1))/cols,ch=118;const rows=Math.ceil(M.length/cols);let b='';
    M.forEach((m,k)=>{const ox=(k%cols)*(cw+gap),oy=Math.floor(k/cols)*(ch+gap);
      b+='<rect x="'+ox.toFixed(1)+'" y="'+oy+'" width="'+cw.toFixed(1)+'" height="'+ch+'" rx="8" fill="var(--card)" stroke="var(--line)"/>';
      b+=T(ox+8,oy+15,esc(m.t.length*5.6>cw-12?m.t.slice(0,Math.floor((cw-16)/5.6))+'…':m.t),{fs:10.5,w:600});
      const x0=ox+8,x1=ox+cw-8,y0=oy+92,y1=oy+26,bw=(x1-x0)/4;const Y=v=>y0-(Math.max(m.lo,Math.min(m.hi,v))-m.lo)/(m.hi-m.lo)*(y0-y1);
      b+='<line x1="'+x0.toFixed(1)+'" x2="'+x1.toFixed(1)+'" y1="'+y0+'" y2="'+y0+'" stroke="var(--line)"/>';
      m.v.forEach((v,i)=>{const cx=x0+bw*i+bw/2;
        if(v===null){b+=T(cx,y0-4,'n/m',{a:'middle',fs:9.5,fill:'var(--mute)'})}
        else{const y=Y(v);b+='<rect x="'+(cx-bw*0.3).toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+(bw*0.6).toFixed(1)+'" height="'+Math.max(0.8,y0-y).toFixed(1)+'" rx="2" fill="'+CC[i]+'"/>';
          b+=T(cx,y-3,v===0?'0':(+v).toFixed(m.d).replace(/^0\./,'.'),{a:'middle',fs:9.5})}
        b+=T(cx,y0+12,CK[i],{a:'middle',fs:9.5,fill:'var(--mute)'})});
      if(m.g!==null){const y=Y(m.g);b+='<line x1="'+x0.toFixed(1)+'" x2="'+x1.toFixed(1)+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" stroke="var(--bad)" stroke-dasharray="4 3"/>';
        b+=T(x1,oy+ch-4,'gold '+m.g,{a:'end',fs:9.5,fill:'var(--bad)'})}
      if(m.lo>0)b+=T(x0,oy+ch-4,'axis from '+m.lo,{fs:9,fill:'var(--mute)'});
    });
    el.innerHTML=svg(w,rows*(ch+gap)-gap,b,'Six measures of robin-base, robin-sft, robin-dpo and robin-grpo; gold stories dashed')}

  // 2: post-training compute as a share of the family's pretraining, log scale 0.01% to 100%
  const S=[
    {n:'InstructGPT SFT',v:0.13,f:'pub'},{n:'InstructGPT PPO-ptx',v:1.6,f:'pub'},{n:'Tulu 3 70B, final runs',v:0.10,f:'join'},
    {n:'DeepSeek-R1 on V3',v:5.5,f:'join'},{n:'OLMo 2 7B mid-training*',v:3.7,f:'mid'},
    {n:'robin SFT',v:1.6,f:'robin'},{n:'robin DPO (no sampling)',v:1.9,f:'robin'},{n:'robin GRPO',v:52,f:'robin'}];
  function f2(){const el=$('wp-f2');const w=wid(el),lw=w<420?118:150,rh=24,top=18,x0=lw+6,x1=w-44,H=top+S.length*rh+26;
    const X=p=>x0+(Math.log10(p)+2)/4*(x1-x0);let b='';
    [0.01,0.1,1,10,100].forEach(p=>{const x=X(p);b+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(top-4)+'" y2="'+(top+S.length*rh)+'" stroke="var(--line)"/>'+T(x,top+S.length*rh+14,p+'%',{a:'middle',fs:10,fill:'var(--mute)'})});
    b+='<defs><pattern id="wp-hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="var(--c1)" opacity=".35"/><line x1="0" y1="0" x2="0" y2="5" stroke="var(--c1)" stroke-width="2.4"/></pattern></defs>';
    S.forEach((s,i)=>{const y=top+i*rh,c=s.f==='robin'?'var(--c2)':s.f==='join'?'url(#wp-hatch)':s.f==='mid'?'var(--mute)':'var(--c1)';
      if(s.f==='mid'||(s.f==='robin'&&S[i-1].f!=='robin'))b+='<line x1="4" x2="'+x1+'" y1="'+(y+1)+'" y2="'+(y+1)+'" stroke="var(--mute)" stroke-dasharray="3 3"/>';
      b+=T(lw,y+15,esc(s.n),{a:'end',fs:10.5});
      const xe=X(s.v2||s.v);b+='<rect x="'+x0+'" y="'+(y+5)+'" width="'+(X(s.v)-x0).toFixed(1)+'" height="13" rx="2" fill="'+c+'"/>';
      if(s.v2)b+='<rect x="'+X(s.v).toFixed(1)+'" y="'+(y+5)+'" width="'+(xe-X(s.v)).toFixed(1)+'" height="13" fill="'+c+'" opacity=".45"/>';
      b+=T(xe+4,y+15,(s.v2?s.v+' to '+s.v2:s.v)+'%',{fs:10})});
    b+=T(x0,11,'share of the same family\'s pretraining (log scale)',{fs:10,fill:'var(--mute)'});
    el.innerHTML=svg(w,H,b,'Post-training compute as a share of pretraining: published runs and robin')}

  // 3: which ruler sees which failure (2 caught, 1 partly, 0 blind)
  const RC=['Its own training number','Held-out loss','Loss on text not trained on','Held-out task score','Measures beside the reward','Gradient norm','A check built for it'];
  const RF=[
    ['Loss spike (pretraining)',[2,1,0,0,0,2,0],''],
    ['Contaminated evaluation',[0,0,0,0,0,0,2],'n-gram match'],
    ['Forgetting (SFT)',[0,1,2,0,0,0,0],''],
    ['Template mismatch (SFT)',[0,0,0,0,0,0,2],'serving layout'],
    ['Both answers fall (DPO)',[0,0,0,0,0,0,2],'both log-probs'],
    ['Reward hacking (RL)',[0,0,0,0,2,0,1],'KL to reference'],
    ['Too little capacity (LoRA)',[0,0,0,2,0,0,0],''],
    ['Rounding error (quantization)',[0,2,0,1,0,0,2],'KL, top-1 flips'],
    ['Costs more than it saves (distillation)',[0,1,0,0,0,0,2],'equal compute']];
  function f3(){const el=$('wp-f3');const dot=v=>'<span class="wp-dot d'+v+'" aria-label="'+['blind','partly','caught'][v]+'"></span>';
    el.innerHTML='<div class="tw"><table class="wp-mx"><thead><tr><th></th>'+RC.map(c=>'<th><span>'+esc(c)+'</span></th>').join('')+'</tr></thead><tbody>'+
      RF.map(r=>'<tr><th>'+esc(r[0])+'</th>'+r[1].map((v,i)=>'<td>'+dot(v)+(i===6&&r[2]?'<small>'+esc(r[2])+'</small>':'')+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'}

  // 4: recipes as lanes of stages (from src/data/recipes.json "seq"; robin from the world)
  const KC={pt:'var(--c1)',mid:'var(--c3)',lc:'var(--c5)',sft:'var(--c4)',pref:'var(--c2)',rl:'var(--bad)',dist:'var(--mute)',inh:'var(--line)'};
  const KN={pt:'pretraining',mid:'late stage',lc:'long context',sft:'SFT',pref:'preferences',rl:'RL',dist:'distillation',inh:'inherited base'};
  const R=[
    ['robin (the course)',[['pt','Pretraining 486M tokens'],['sft','SFT 13,259'],['pref','DPO 12,680 pairs'],['rl','GRPO 51,200 answers']]],
    ['Llama 3.1 405B',[['pt','Pretraining 15.6T at 8K'],['lc','Long context, 6 stages to 128K'],['mid','Anneal, last 40M'],['loop',6,[['pref','Reward model'],['sft','Rejection sampling + SFT'],['pref','DPO']]]]],
    ['Tulu 3 70B',[['inh','Llama 3.1 70B base'],['sft','SFT 939K'],['pref','DPO 334K'],['rl','RLVR, 29,946 prompts']]],
    ['OLMo 2 7B',[['pt','Pretraining 3.90T'],['mid','3 anneals x 50B, souped'],['sft','SFT 939K'],['pref','DPO 366.7K'],['rl','RLVR']]],
    ['DeepSeek-V3',[['pt','Pretraining 14.8T at 4K'],['lc','YaRN to 32K, then 128K'],['sft','SFT 1.5M (R1-distilled)'],['rl','GRPO']]],
    ['DeepSeek-R1',[['inh','DeepSeek-V3-Base'],['sft','Cold start, thousands'],['rl','Reasoning RL'],['sft','SFT 800K'],['rl','RL, all scenarios'],['dist','800K samples into 6 students']]],
    ['Qwen3-235B-A22B',[['pt','S1, over 30T at 4K'],['mid','S2 reasoning, ~5T'],['lc','S3 at 32K'],['sft','Long-CoT cold start'],['rl','Reasoning RL, 3,995'],['sft','Thinking-mode fusion'],['rl','General RL'],['dist','Teacher for 6 models']]]];
  function f4(){const el=$('wp-f4');const chip=s=>'<span class="wp-chip" style="border-left-color:'+KC[s[0]]+'"'+(s[0]==='inh'?' data-inh="1"':'')+' title="'+KN[s[0]]+'">'+esc(s[1])+'</span>';
    el.innerHTML='<div class="wp-lanes">'+R.map(r=>'<div class="wp-lane"><div class="wp-ln">'+esc(r[0])+'</div><div class="wp-chips">'+r[1].map(s=>s[0]==='loop'?'<span class="wp-loop"><i>x'+s[1]+' rounds</i>'+s[2].map(chip).join('')+'</span>':chip(s)).join('<span class="wp-ar">&#8250;</span>')+'</div></div>').join('')+'</div>'+
      '<div class="wp-legend">'+Object.keys(KN).map(k=>'<span><i style="background:'+KC[k]+'"></i>'+KN[k]+'</span>').join('')+'</div>'}

  function all(){[f0,f1,f2,f3,f4].forEach(f=>{try{f()}catch(e){if(window.onerror)window.onerror(e.message,'23_js_wp_figs.js',0,0,e)}})}
  all();
  if(window.RD){RD.onRender(all,'t-read');RD.onResize(all,'t-read')}
})();
