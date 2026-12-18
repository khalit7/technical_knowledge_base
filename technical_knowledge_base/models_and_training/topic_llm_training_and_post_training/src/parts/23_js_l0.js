// ---- Lesson 0's figures: drawn with the course world's LTWD (src/world/world_draw.js) from window.L0D (22_js_l0_data.js) ----
(function(){
  const D=window.L0D,W=window.LTWD;if(!D||!W||!document.getElementById('l0-f1'))return;
  const $=id=>document.getElementById(id);
  const W3=['dog','ball','happy'],P='Words: dog, ball, happy';
  const fx=(v,d)=>(+v).toFixed(d);
  function seg(id,f){const el=$(id);if(!el)return;el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;el.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));f(b.dataset.m)})}
  function bars(id,rows){const el=$(id);if(!el)return;el.innerHTML=rows.map(r=>'<div>'+r[0]+'</div><div class="tr"><div class="fl" style="width:'+Math.max(0.6,100*r[1]).toFixed(1)+'%"></div></div><div class="v">'+fx(r[1],3)+'</div>').join('')}
  // 1: the pretraining loss curve
  function f1(){W.draw($('l0-f1'),'lossCurves',{runs:[{name:'training loss',points:D.train}],logX:true,xLabel:'tokens seen (log scale)',yLabel:'loss (nats per token)',yRange:[1,9],
    hlines:[{y:D.floors.uniform,label:'even guess 8.318'},{y:D.floors.unigram,label:'token frequencies 6.005'},{y:D.base.final_heldout_loss,label:'held-out at the end 1.372'}]})}
  // 2: robin-base, chat or plain prompt, three seeds
  let p2='chat',s2=0;
  function f2(){$('l0-f2t').innerHTML=W.tokenStrip({tokens:D.tokens.prompt});
    const chat=p2==='chat',txt=chat?D.samples['robin-base'][s2]:D.plain[s2];
    $('l0-f2').innerHTML=W.sampleCard({model:'robin-base',prompt:chat?P:'Write a story that uses the words dog, ball and happy.',words:W3,text:txt,seed:s2,maxChars:300})}
  seg('l0-f2p',m=>{p2=m;f2()});seg('l0-f2s',m=>{s2=+m;f2()});
  // 3: SFT, the graded tokens and robin-sft's answer
  let s3=0;
  function f3(){const pr=D.tokens.prompt,an=D.tokens.answer.slice(0,40),n=pr.length;
    $('l0-f3t').innerHTML=W.tokenStrip({tokens:pr.concat(an),hl:an.map((_,i)=>n+i)});
    $('l0-f3').innerHTML=W.sampleCard({model:'robin-sft',prompt:P,words:W3,text:D.samples['robin-sft'][s3],seed:s3,maxChars:300});
    bars('l0-f3b',[['robin-base',D.table['robin-base'].all_three],['robin-sft',D.table['robin-sft'].all_three]])}
  seg('l0-f3s',m=>{s3=+m;f3()});
  // 4: one judged DPO pair
  function f4(){const p=D.pair;if(!p)return;const pr='Words: '+p.words.join(', ');
    $('l0-f4a').innerHTML=W.sampleCard({model:'robin-sft, answer 1',prompt:pr,words:p.words,text:p.chosen});
    $('l0-f4b').innerHTML=W.sampleCard({model:'robin-sft, answer 2',prompt:pr,words:p.words,text:p.rejected})}
  // 4c: the DPO loss against the margin, with the two worked pairs and the median (numbers from src/l0/dpo_scan.json and dpo_pair.json)
  function f4c(){const el=$('l0-f4c');if(!el)return;const L=z=>Math.log1p(Math.exp(-z)),pts=[];for(let z=-2;z<=4.0001;z+=0.1)pts.push([+z.toFixed(2),L(z)]);
    W.draw(el,'lossCurves',{runs:[{name:'loss',points:pts},{name:'figure pair 1.18',points:[[1.1795,L(1.1795)]],dots:true},{name:'shout pair 0.012',points:[[0.0118,L(0.0118)]],dots:true}],
      xLabel:'margin (β × gap)',yLabel:'loss',xRange:[-2,4],yRange:[0,2.2],vlines:[{x:0.5747,label:'median 0.57'}]})}
  // 5: one GRPO group of 16
  let s5=-1;
  const G=D.group_example,rs=G.rewards,mean=rs.reduce((a,b)=>a+b,0)/rs.length,sd=Math.sqrt(rs.reduce((a,r)=>a+(r-mean)*(r-mean),0)/(rs.length-1)),adv=rs.map(r=>(r-mean)/(sd+1e-4));
  function f5(){const el=$('l0-f5d');if(s5<0)s5=0;
    el.innerHTML=rs.map((r,i)=>'<button class="r'+r+(i===s5?' on':'')+'" data-i="'+i+'" aria-label="Answer '+(i+1)+', reward '+r+'"><b>'+r+'</b>'+(adv[i]>0?'+':'−')+fx(Math.abs(adv[i]),2)+'</button>').join('');
    $('l0-f5').innerHTML=W.sampleCard({model:'robin-dpo, answer '+(s5+1)+' of 16 (reward '+rs[s5]+')',prompt:'Words: '+G.words.join(', '),words:G.words,text:G.texts[s5],maxChars:360})}
  $('l0-f5d').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;s5=+b.dataset.i;f5()});
  // 6: the pipeline, all three by stage, before and after
  let s6=0;
  function f6(){W.draw($('l0-f6p'),'pipeline',{hl:['pretrain','sft','pref','rl']});
    bars('l0-f6b',D.order.map(k=>[k,D.table[k].all_three]));
    $('l0-f6a').innerHTML=W.sampleCard({model:'robin-base',prompt:P,words:W3,text:D.samples['robin-base'][s6],seed:s6,maxChars:220});
    $('l0-f6c').innerHTML=W.sampleCard({model:'robin-grpo',prompt:P,words:W3,text:D.samples['robin-grpo'][s6],seed:s6,maxChars:220})}
  seg('l0-f6s',m=>{s6=+m;f6()});
  // 7: the cheap row and robin's sizes
  function f7(){W.draw($('l0-f7p'),'pipeline',{hl:['lora','quant','distil'],checkpoints:false});
    const c=D.cheap,mb=b=>fx(b/1e6,1)+' MB';
    const K16=139776; // lesson 13: the position table and the normalisation weights stay bf16; every other number 4 bits plus a 16-bit scale per 64 (4.25 bits): 14.8 MB
    $('l0-f7t').innerHTML='<thead><tr><th>robin stored as</th><th>Size</th></tr></thead><tbody>'+
      [['32-bit floats',mb(c.bytes.fp32)],['16-bit (bf16)',mb(c.bytes.bf16)],['8-bit integers',mb(c.bytes.int8)],['4-bit, groups of 64 (lesson 13)',mb((c.params-K16)*4.25/8+K16*2)],
       ['rank-8 LoRA (trained numbers)',c.lora_trainable.toLocaleString('en-US')+' ('+fx(100*c.lora_share,2)+'%)']].map(r=>'<tr><td>'+r[0]+'</td><td>'+r[1]+'</td></tr>').join('')+'</tbody>'}
  // summary: the whole pipeline
  function f8(){W.draw($('l0-f8'),'pipeline',{hl:['pretrain','sft','pref','rl']})}
  const all=()=>{[f1,f2,f3,f4,f4c,f5,f6,f7,f8].forEach(f=>{try{f()}catch(e){setTimeout(()=>{throw e})}})};
  const widthOnly=()=>{[f1,f4c,f6,f7,f8].forEach(f=>{try{f()}catch(e){setTimeout(()=>{throw e})}})};
  RD.onRender(all);RD.onResize(widthOnly);all();
})();
