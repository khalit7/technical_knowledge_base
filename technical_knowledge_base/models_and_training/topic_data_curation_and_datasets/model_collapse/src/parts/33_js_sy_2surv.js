// copied by src/old/copy_old.py from the older page (23_sy_rd2.js: survival calculator and bigram animation)
(function(){
  const D=window.SY||{},esc=RD.esc;
  (function(){const pS=document.getElementById('sy-surv-p'),nS=document.getElementById('sy-surv-n'),gS=document.getElementById('sy-surv-g'),out=document.getElementById('sy-surv-out');if(!pS)return;
    const fmt=x=>x>=0.995?(100*x).toFixed(1)+'%':x>=0.01?(100*x).toFixed(1)+'%':x>=1e-6?(100*x).toPrecision(2)+'%':'under 0.0001%';
    function up(){const p=+pS.value,n=+nS.value,g=+gS.value;document.getElementById('sy-surv-gv').textContent=g;
      const miss=Math.exp(n*Math.log1p(-p)),surv=Math.pow(1-miss,g);
      out.innerHTML=RD.stat('Expected count per sample',(n*p).toLocaleString('en-US',{maximumFractionDigits:2}),'n &times; p')+RD.stat('Lost in one generation',fmt(miss),'(1 &minus; p)<sup>n</sup>')+RD.stat('Survives '+g+' generations, at most',fmt(surv),'(1 &minus; (1 &minus; p)<sup>n</sup>)<sup>g</sup>')}
    [pS,nS,gS].forEach(e=>e.addEventListener('input',up));up()})();

  // bigram collapse animation
  (function(){const B=D.bigram,host=document.getElementById('sy-bg-svg');if(!B||!host)return;
    const M=B.modes,G=M.replace.length-1,NAME={replace:'Replace',keep10:'Keep 10% real',accumulate:'Accumulate'},CL={replace:'var(--c2)',keep10:'var(--c5)',accumulate:'var(--c3)'};
    let mode='replace';const all=[].concat(...Object.values(M).map(r=>r.map(x=>x.test_ppl))),ymax=Math.ceil(Math.max(...all)/10)*10+5,ymin=Math.floor(Math.min(...all)/10)*10;
    function draw(i){const w=RD.width(host),h=230,l=44,r=12,t=12,b=34,X=g=>l+(w-l-r)*g/G,Y=v=>t+(h-t-b)*(1-(v-ymin)/(ymax-ymin));
      let s='';for(let v=ymin;v<=ymax;v+=20){s+='<line x1="'+l+'" x2="'+(w-r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-6,Y(v)+4,v,{a:'end'})}
      for(let g=0;g<=G;g+=2)s+=RD.t(X(g),h-b+16,g,{a:'middle'});s+=RD.t((l+w-r)/2,h-4,'generation',{a:'middle',fill:'var(--mute)'});
      s+='<text x="12" y="'+(t+(h-t-b)/2)+'" transform="rotate(-90 12 '+(t+(h-t-b)/2)+')" text-anchor="middle" font-size="11" fill="var(--mute)">perplexity on real stories</text>';
      Object.keys(M).forEach(m=>{const rows=M[m].slice(0,m===mode?i+1:G+1);const d=rows.map((x,g)=>(g?'L':'M')+X(g).toFixed(1)+' '+Y(x.test_ppl).toFixed(1)).join(' ');
        s+='<path d="'+d+'" fill="none" stroke="'+CL[m]+'" stroke-width="'+(m===mode?3:1.2)+'" opacity="'+(m===mode?1:.45)+'"/>';
        if(m===mode){const x=rows[rows.length-1];s+='<circle cx="'+X(i)+'" cy="'+Y(x.test_ppl)+'" r="4" fill="'+CL[m]+'"/>'}
        else{const x=M[m][G];s+=RD.t(X(G)-2,Y(x.test_ppl)-5,NAME[m],{a:'end',fs:10,fill:'var(--mute)'})}});
      host.innerHTML=RD.svg(w,h,s,'Perplexity on held-out real stories by generation');
      const x=M[mode][i],x0=M[mode][0];
      document.getElementById('sy-bg-cap').innerHTML='<div class="t">'+NAME[mode]+', generation '+i+(i===0?' (trained on real stories)':'')+'</div><p>'+(i===0?'The bigram model counted '+B.params.train_tokens.toLocaleString('en-US')+' words of real TinyStories. Every later generation is refit on text sampled from the model before it.':mode==='replace'?'Refit only on the previous model\'s samples: every word pair the sample missed is gone for good.':mode==='keep10'?'Refit on 90% sampled text plus a fresh random 10% of the real stories: lost words can come back.':'Refit on the real stories plus every sample so far: nothing real is ever removed.')+'</p><p class="small"><i>Sampled: "'+esc(x.examples[0])+'"</i></p>';
      document.getElementById('sy-bg-cnt').innerHTML=RD.stat('Perplexity, real stories',x.test_ppl.toFixed(1),'generation 0: '+x0.test_ppl.toFixed(1))+RD.stat('Word types in training data',x.vocab.toLocaleString('en-US'),'of '+x0.vocab.toLocaleString('en-US'))+RD.stat('Distinct word pairs',x.bigrams.toLocaleString('en-US'),'of '+x0.bigrams.toLocaleString('en-US'))}
    // a widget (the outcome of each workflow is the point): no autoplay, opens on generation 10
    const A=RD.anim({card:'sy-bg-card',ctl:'sy-bg-ctl',n:G+1,draw,ms:900,label:'Generation',auto:false,start:G});
    RD.seg(document.getElementById('sy-bg-seg'),m=>{mode=m;A.go(G,true)});RD.onResize(()=>A.redraw())})();

})();
