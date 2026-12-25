// The figures of lesson 24, 2D, with the course's shared drawings (PTW). Recorded data is filled in by lesson24/build_data.py; numbers written here are checked by lesson24/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',r1=x=>Math.round(x*10)/10;
  $('lt-strip').innerHTML=PTW.strip({lesson:24});$('lt-place').textContent=PTW.place(24);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.r==null?7:o.r)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.3)+'"/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const stat=[],fig=(id,f,max)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(max||640,RD.width(el)))})};

  // section 1: the ten duties, one after the other, in the program
  const LN=[...document.querySelectorAll('#lt-cv .ln')].map(e=>[e,e.dataset.d.split(' ')]);
  const step=i=>{$('lt-cv').classList.add('play');LN.forEach(([e,d])=>e.classList.toggle('on',d.includes(String(i+1))))};

  // section 4: the length of the slopes, 150 steps
  const LEN=@@JSON length@@;
  fig('lt-f-len',W=>{const H=290,L=30,x=i=>L+4+i/149*(W-L-12),y=v=>H-40-v/14*(H-62);let b='';
    [0,2,4,6,8,10,12,14].forEach(v=>{b+=line(L,y(v),W-4,y(v),'var(--line)')+T(L-6,y(v)+4,v,{fs:12,a:'end',fill:M})});[0,50,100,149].forEach(v=>{b+=T(x(v),H-22,v,{fs:12,a:v===149?'end':'middle',fill:M})});
    LEN.forEach((v,i)=>{b+='<circle cx="'+r1(x(i))+'" cy="'+r1(y(v))+'" r="3" fill="'+(v>1?O:B)+'"/>'});
    b+=line(L,y(1),W-4,y(1),I,2,1)+T(x(0)+10,y(LEN[0])+4,'step 0: '+LEN[0].toFixed(2),{fs:12.5,w:700})+T((L+W)/2,H-4,'step',{fs:12.5,a:'middle',fill:M})+T(L,12,'length of all slopes',{fs:12.5,fill:M});
    return RD.svg(W,H,b,'The length of the slopes over 150 steps: first 11.1, then once 13.7 at step 10, and mostly between 1 and 3; 145 of 150 are above 1')});

  // section 5: one setting changed
  const DOTS=@@DOTS@@;
  fig('lt-f-dots',W=>{const rh=43,H=DOTS.length*rh+34,x=v=>12+(v+.25)/.8*(W-24);let b='';
    [-.2,0,.2,.4].forEach(v=>{b+=line(x(v),0,x(v),H-24,v?'var(--line)':'var(--mute)',v?1:1.6)+T(x(v),H-6,(v>0?'+':v<0?'\u2212':'')+Math.abs(v).toFixed(1),{fs:12,a:'middle',fill:M})});
    DOTS.forEach(([n,d],k)=>{const y=k*rh+15,ok=(Math.min(...d)>0||Math.max(...d)<0)&&Math.max(...d.map(Math.abs))>.01;b+='<g class="hl">'+T(14,y,n,{fs:12.5})+'</g>'+d.map(v=>'<circle cx="'+r1(x(v))+'" cy="'+(y+13)+'" r="4.5" fill="'+(ok?O:M)+'" fill-opacity=".75"/>').join('')});
    return RD.svg(W,H,b,'Change of the loss after 150 steps for nine changed settings, five starts each; the smaller step size moves it most, by about 0.46')});

  // section 6: how much each piece counts
  fig('lt-f-share',W=>{const N=[124,10,90,13],rh=66,H=4*rh+26,L=2,x=v=>v/.56*(W-60);let b='';
    N.forEach((n,k)=>{const y=k*rh+14,t=n/237;b+=T(L,y,'piece '+(k+1)+': '+n+' characters',{fs:13,w:700});[[t,G],[.25,O]].forEach(([v,c],q)=>{const yy=y+7+q*19;b+=rect(L,yy,x(v),15,mix(c,55),c,{r:3})+T(L+x(v)+7,yy+12,(v*100).toFixed(q?0:1)+'%',{fs:12.5})})});
    b+=T(L,H-6,'green: share of the characters',{fs:12.5,fill:G})+T(W<400?L+196:L+230,H-6,'orange: a quarter each',{fs:12.5,fill:O});
    return RD.svg(W,H,b,'Shares of the four pieces: 52.3, 4.2, 38.0 and 5.5 percent of the characters; the mean of means gives each 25 percent')});

  // section 8: four questions
  fig('lt-f-ask',W=>{const Q=[['Change the order','of the step?','own loop','with Accelerate',B],['Fine-tune in','a known way?','Trainer, TRL','PEFT if short',O],['A large model from','zero, many cards?','torchtitan','copy and change it','var(--c4)'],['Many people,','many kinds?','Lightning','one shape for all','var(--c6)']],rh=88,H=4*rh+52,g=46,w=(W-g-4)/2;let b='';
    Q.forEach(([a,c,d,e,k],i)=>{const y=2+i*rh;b+=rect(2,y,w,56,'var(--card)','var(--dim)')+T(2+w/2,y+24,a,{fs:13,w:600,a:'middle'})+T(2+w/2,y+42,c,{fs:13,w:600,a:'middle'})+PTW.arrow(4+w,y+28,w+g-1,y+28,{c:k,w:2})+T(w+g/2,y+20,'yes',{fs:12,a:'middle',fill:M})+rect(2+w+g,y,w,56,mix(k,14),k)+T(2+w*1.5+g,y+24,d,{fs:14,w:700,a:'middle'})+T(2+w*1.5+g,y+43,e,{fs:12.5,a:'middle',fill:M});
      b+=PTW.arrow(2+w/2,y+58,2+w/2,y+rh-1,{c:M,w:1.6})+T(10+w/2,y+76,'no',{fs:12,fill:M})});
    b+=rect(2,4*rh+2,w,40,mix(G,14),G)+T(2+w/2,4*rh+27,'own loop',{fs:14,w:700,a:'middle'});
    return RD.svg(W,H,b,'Four questions with the library to take at the first yes; four times no: your own loop')});

  const draw=()=>stat.forEach(f=>f());draw();RD.onRender(draw);RD.onResize(draw);
  RD.anim({card:'lt-fig-a',ctl:'lt-ctl-a',n:10,ms:3200,label:'Duty',list:'lt-sx-a',draw:step});
})();
