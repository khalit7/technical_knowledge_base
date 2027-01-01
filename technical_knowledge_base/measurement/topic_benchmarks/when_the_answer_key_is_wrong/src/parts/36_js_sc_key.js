// ---- The stage of section 3 (stg-key, renderer v2): the 100 checked virology questions of MMLU as cubes, coloured by MMLU-Redux 2.0's labels
// (window.KR.redux.seq, in the order of its file), the flagged ones lifted out; ten HELM models as bars, counted again (MMLU-Redux, Table 2, KR.redux.t2).
// No ranks are written on the bars: the choice of 43 questions alone changes about 8 of 10 (lesson4/sim_ranks.py). On a phone the cubes and the bars are shown in turn. ----
(function(){
  if(!document.getElementById('stg-key')||!window.S3||!window.KR)return;const {mix,lerp,cl}=S3;
  const K=window.KR,RX=K.redux,E=KU.esc,A=KU.a,SUBJ=RX.t2subj,SUBJK=RX.seqSubj,MODELS=Object.keys(RX.t2);
  const SHORT={'Claude 3.5 Sonnet (20240620)':'Claude 3.5 Sonnet','Claude 3 Opus (20240229)':'Claude 3 Opus','Llama 3.1 Instruct Turbo (405B)':'Llama 3.1 405B','GPT-4o (2024-05-13)':'GPT-4o',
    'Gemini 1.5 Pro (001)':'Gemini 1.5 Pro (001)','GPT-4 (0613)':'GPT-4 (0613)','Qwen2 Instruct (72B)':'Qwen2 72B','GPT-4 Turbo (2024-04-09)':'GPT-4 Turbo',
    'Gemini 1.5 Pro (0409 preview)':'Gemini 1.5 Pro (0409)','Llama 3.1 Instruct Turbo (70B)':'Llama 3.1 70B'};
  const sh=n=>SHORT[n]||n,TYPES={w:'bad',n:'c5',m:'c4',q:'c6',p:'c1',e:'mute'};
  // ---- what each step shows, from the data ----
  function mm(){const codes=RX.seq[SUBJK[0]].split(''),fl=codes.filter(c=>c!=='o').length,wk=codes.filter(c=>c==='w').length,before={},after={};
    MODELS.forEach(m=>{const [a,,c]=RX.t2[m][0];before[m]=a;after[m]=c});return {codes,fl,wk,ok:100-fl,before,after}}
  const ALL=K.redux.subjects.find(x=>x.k===SUBJK[0]).t,pts=(a,b)=>Math.round(100*b)-Math.round(100*a);
  // the readout under the chips: the counts of the step being shown
  function readout(k){const cnt=document.getElementById('ky-cnt'),src=document.getElementById('ky-src');if(!cnt)return;
    const d=mm(),v=k>=3?d.after:d.before,up=MODELS.map(m=>pts(d.before[m],d.after[m])),hi=Math.round(100*Math.max(...Object.values(v))),lo=Math.round(100*Math.min(...Object.values(v)));
    cnt.innerHTML=KU.stat('Cubes shown',k>=2?d.ok:100,'checked questions')+KU.stat('Flagged',k>=1?d.fl:'?',k>=1?d.wk+' wrong keys':'not yet checked')+
      KU.stat('Rise of the ten scores',k>=3?Math.min(...up)+' to '+Math.max(...up):'?',k>=3?'points':'not yet counted')+KU.stat('The ten scores',lo+' to '+hi+'%',k>=3?'on '+d.ok+' good questions':'on all '+ALL+' questions');
    src.innerHTML='Labels: '+A('MMLU-Redux 2.0','https://huggingface.co/datasets/edinburgh-dawg/mmlu-redux-2.0')+' (CC BY 4.0), in the order of its file, where the flagged questions of a kind often stand together. Scores: '+A('Gema et al., Table 2','https://arxiv.org/abs/2406.04127')+'.'}
  // ---- the scene ----
  const XB=-4.4,BL=3.6,FX=1.05,FP=.33,win=(e,a,b)=>cl((e-a)/(b-a),0,1);
  const rowsZ=(n,i)=>{const p=n>8?.5:.6;return -((n-1)*p)/2+i*p};
  // the scores and their order at a step, for either mode
  function vals(k){const d=mm();return k>=3?d.after:d.before}
  const order=v=>{const o={};Object.keys(v).sort((a,b)=>v[b]-v[a]).forEach((m,i)=>o[m]=i);return o};
  function bars(R,P,k,e,pk){const names=MODELS,n=names.length,v1=vals(k),v0=vals(pk),o1=order(v1),o0=order(v0),d=mm();
    const t=e,colr=k>=3?P.c4:P.c1;
    names.forEach(m=>{const z=lerp(rowsZ(n,o0[m]),rowsZ(n,o1[m]),t),v=lerp(v0[m],v1[m],t),len=Math.max(.02,v*BL);
      if(k===4){const w0=d.before[m]*BL,w1=len-w0;R.box([XB+w0/2,0,z],[w0,.16,.26],{fill:mix(P.paper,P.c1,.55),shadow:false});R.box([XB+w0+w1/2,0,z],[w1,.16,.26],{fill:mix(P.paper,P.c4,.55),shadow:false})}   // old score and gain
      else R.box([XB+len/2,0,z],[len,.16,.26],{fill:mix(P.paper,colr,.55),shadow:false});
      R.label([XB,0,z],sh(m),{al:'right',dx:-8,fs:R.W<520?11:12,grp:R.W<520?undefined:'rows'});
      R.label([XB+len,.17,z],Math.round(100*v1[m])+'%'+(k===4?' (+'+pts(d.before[m],d.after[m])+')':''),{al:'left',dx:6,mono:true,fs:12,c:P.ink,a:k!==pk&&e<1?win(e,.8,1):1})});
    R.label([XB+BL/2,0,rowsZ(n,n-1)+.3],k===4?'blue: before, purple: the gain':k===3?'score on the '+d.ok+' good questions':'HELM score, all '+ALL+' questions',{fs:12,dy:26,c:P.mute,wide:1});
    return names.map(m=>[XB+lerp(v0[m],v1[m],t)*BL,lerp(rowsZ(n,o0[m]),rowsZ(n,o1[m]),t)])}
  const cubesOnly=k=>k===1||k===2;   // the steps that show the cubes on a phone; the others show the bars
  function drawMM(R,P,k,e,pk){const d=mm(),ph=R.W<520;if(ph&&!cubesOnly(k)){bars(R,P,k,e,pk);return}
    d.codes.forEach((c,i)=>{const x=FX+(i%10)*FP,z=-1.5+Math.floor(i/10)*FP,flaw=c!=='o';
      let fill=P.paper,y=0,a=1;
      if(k>=1)fill=flaw?mix(P.paper,P[TYPES[c]]||P.mute,.8):mix(P.paper,P.good,.5);
      if(k===1&&pk===0)fill=mix(P.paper,fill,win(e,(i%10)/20,(i%10)/20+.5));
      if(flaw&&k>=2){const u=k===2?e:1;y=.95*u;a=1-.8*u}
      R.box([x,y,z],[.25,.2,.25],{fill,a:a*(k===4?(pk===3?1-e:0):1),shadow:false,lw:.6})});
    if(k!==4)R.label([FX+FP*4.5,0,1.75],k>=2?d.ok+' of 100 kept':'100 checked '+SUBJ[0].toLowerCase()+' questions',{fs:12.5,b:1,dy:12,c:k>=2?P.good:P.ink});
    if(k>=2&&k!==4)R.label([FX+FP*4.5,1.0,-1.65],d.fl+' flagged, taken out',{fs:12,c:P.bad,a:k===2?e:1,dy:-6,wide:1});
    if(ph)return;const ends=bars(R,P,k,e,pk);
    if(k===3){ends.forEach(([x,z])=>R.flowArc([FX+FP*4.5,.2,0],[x,.1,z],.6,{c:P.c4,a:.55,r:.045,n:5,speed:1.4}))}}
  function draw(R,k,e,st){const P=R.P,pk=st&&st.pk!=null&&Math.abs(st.pk-k)<=1?st.pk:k;R.grid(-5.2,4.8,-2.7,2.7,.5);drawMM(R,P,k,e,pk)}
  let cur=0;const phone=()=>{const w=document.getElementById('stg-key').clientWidth;return w>40&&w<520};
  const full={cam:[.12,1.0],bounds:[[-4.5,0,-2.5],[4.2,1.0,2.4]]};
  const st=S3.stage({id:'stg-key',list:'sx-key-mmlu',fig:'ten scores, without the faulty questions',cam:full.cam,bounds:full.bounds,aspect:.46,dur:1600,hold:5200,draw,
    margin:w=>w<520?(cubesOnly(cur)?[22,14,26,14]:[10,96,10,132]):[16,14,16,150],
    view:k=>phone()?(cubesOnly(k)?{cam:[.12,1.0],bounds:[[.9,0,-1.7],[4.2,1.0,1.7]]}:{cam:[.04,1.25],bounds:[[-4.5,0,-2.5],[-1.1,.2,2.4]]}):k===4?{cam:[.08,1.0],bounds:[[-4.5,0,-2.5],[.6,.3,2.4]]}:full,onStep:k=>{cur=k;try{readout(k)}catch(err){}}});
  readout(0);
})();
