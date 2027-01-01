// ---- lesson 0: the figures of the Reading tab, drawn with the world's helpers (BMW); our runs' numbers from 22_js_l0_data.js, published ones with their source in each figure ----
(function(){
const G=window.L0D,D=window.BMW,el=id=>document.getElementById(id);if(!G||!el('l0-kf'))return;
D.style();   // strip, map and card are plain HTML: their look comes from here
const RUN='our run, 1 January 2027',put=(id,k,o,max)=>{const e=el(id);e.innerHTML=D[k](Object.assign({width:Math.min(max||560,RD.width(e))},o))};
const bar=(n,w,kind)=>({name:n,v:w.v,lo:Math.round((w.v-w.pm)*10)/10,hi:Math.round((w.v+w.pm)*10)/10,kind});
const puzzle=()=>put('l0-f0','axis',{min:40,max:80,items:[{name:'printed by xAI',v:59.1,kind:'plain'},{name:'printed by OpenAI',v:65.8,kind:'plain'},{name:'printed by Anthropic',v:69.2,kind:'plain'}],real:'the three announcements linked in the text'});
const Q=['What is three fifth of 100?','A. 3   B. 5   C. 20   D. 60'.replace(/   /g,'\u00a0\u00a0 ')],STEPS=[{name:'Question',text:Q,by:'the benchmark'},{name:'Prompt',text:Q.concat('Reply with the letter of the correct option only.'),by:'whoever runs the test'},{name:'Output',text:'C',mono:true,by:'the model'},{name:'Key',text:'D',mono:true,by:'the benchmark'},{name:'Grade',text:'C is not D: 0',kind:'bad',by:'the grader'}];
let step=0;const way=i=>{step=i;put('l0-kf','itemway',{steps:STEPS,upTo:i+1,real:'MMLU; '+RUN})};
const wayB=()=>put('l0-bf','itemway',{steps:[{name:'Prompt',text:Q.concat('Work it out step by step. End with one line of the form "Answer: X" ...'),by:'we'},{name:'Output, shortened',text:['3 × 100 = 300','300 ÷ 5 = 60','The calculated value is 60, which corresponds to option D.','Answer: D'],by:'the model'},{name:'Grade',text:'D is D: 1',kind:'good',by:'the grader'}],real:'MMLU; '+RUN});
const two=()=>put('l0-wf','axis',{items:[bar('A, letter only',G.letter,'plain'),bar('B, step by step',G.steps,'Marram')],chance:25,real:RUN});
const swap=(id,a,b)=>{const e=el(id);if(!e.innerHTML.includes(a))throw new Error('axis label changed');e.innerHTML=e.innerHTML.split(a).join(b)};   // the world's label says "highest possible"; for MMLU the source gives the share of faulty questions
const height=()=>{put('l0-hf','axis',{chance:25,human:34.5,ceiling:93.5,items:[{name:'GPT-3, 2020',v:43.9,kind:'plain'},bar('letter only',G.letter,'Marram'),bar('step by step',G.steps,'Marram')],real:'MMLU paper, 2020; MMLU-Redux, 2024; '+RUN});swap('l0-hf','highest possible with this key 93.5%','6.5% of the questions have an error')};
const date=()=>{put('l0-df','life',{from:2020,to:2025,ceiling:93.5,stages:[{from:2020,to:2025,name:'MMLU, 2020 to 2024'}],points:[{t:2020.69,v:43.9,name:'GPT-3'},{t:2023.2,v:86.4,name:'GPT-4'},{t:2024.7,v:92.3,name:'o1'}],real:'the papers and pages linked below the text'});swap('l0-df','ceiling set by errors in the key: 93.5%','above this line: 6.5% of the questions have an error')};
// ten squares, once in order and once sorted into mathematics and the rest
const sorted=()=>{const e=el('l0-sf'),W=Math.min(460,RD.width(e)),s=Math.min(36,(W-9*5)/10),bad=[1,5,10],all=[1,2,3,4,5,6,7,8,9,10],sq=(n,x,y)=>{const b=bad.includes(n),c=b?'--bad':'--good';return D.rect(x,y,s,s,'color-mix(in srgb,var('+c+') 26%,var(--card))',{s:'var('+c+')',rx:5})+D.text(x+s/2,y+s/2+4.5,b?n+' ×':n,{a:'middle',w:600})},row=(t,L,y)=>D.text(1,y+12,t,{fs:13,w:600})+L.map((n,i)=>sq(n,1+i*(s+5),y+20)).join(''),h=s+44;
  e.innerHTML=D.svg(W,3*h-16,row('Together: 7 of 10 = 70%',all,0)+row('Mathematics: 0 of 3',bad,h)+row('Everything else: 7 of 7',all.filter(n=>!bad.includes(n)),2*h),'Ten grades. Together 7 of 10. Mathematics, questions 1, 5 and 10: 0 of 3. Everything else: 7 of 7.')};
const A=RD.anim({card:'l0-kc',ctl:'l0-kk',n:5,ms:2600,label:'Step',list:'sx-l0-k',draw:way});
const all=()=>{puzzle();way(step);wayB();two();height();date();sorted()};all();RD.onRender(all);RD.onResize(all);
})();
