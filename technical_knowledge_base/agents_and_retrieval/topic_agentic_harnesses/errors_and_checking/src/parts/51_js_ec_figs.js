// ---- the lesson's own figures: claim and check, the try sent back once, solved tries by limit, the 77 squares, before and after a review (data: window.EC, written by build_lesson.py) ----
(function(){
  const D=window.EC, esc=RD.esc, $=id=>document.getElementById(id), T=RD.t, ink='var(--ink)', mute='var(--mute)';
  const fig=(id,f)=>{const g=()=>f($(id),RD.width($(id)));RD.onRender(g);RD.onResize(g)};
  const arrow='<defs><marker id="ec-ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs>';
  const line=(d,c)=>'<path d="'+d+'" stroke="'+c+'" stroke-width="2" fill="none" marker-end="url(#ec-ah)"/>';
  const box=(x,y,w,h,a,b,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="8" fill="color-mix(in srgb,'+c+' 12%,var(--card))" stroke="'+c+'"/>'+T(x+w/2,y+(b?h/2-4:h/2+5),a,{a:'middle',fs:13,w:600,fill:ink})+(b?T(x+w/2,y+h/2+13,b,{a:'middle',fs:11.5,fill:mute}):'');
  // section 1
  fig('ec-circle',(el,w)=>{const b=Math.min(150,(w-40)/2),r=w-b,m=w/2;let g=arrow;
    g+=T(0,14,'The model judges itself',{fs:13,w:600,fill:'var(--bad)'});
    g+=box(m-b/2,26,b,42,'understanding','of the task','var(--c1)')+box(0,112,b,42,'the code','','var(--c5)')+box(r,112,b,42,'"done, it is right"','','var(--c1)');
    g+=line('M'+(m-b/4)+' 70L'+(b/2+10)+' 108',mute)+line('M'+(m+b/4)+' 70L'+(r+b/2-10)+' 108',mute);
    g+=T(m,174,'a mistake above reaches both',{a:'middle',fs:12,fill:mute});
    const y=196;g+=T(0,y+14,'A check runs the code',{fs:13,w:600,fill:'var(--good)'});
    g+=box(0,y+28,b,42,'the code','','var(--c5)')+box(r,y+28,b,42,'15, 28, 57','what it really gives','var(--c5)')+line('M'+(b+3)+' '+(y+49)+'H'+(r-4),mute);
    g+=box(0,y+100,b,42,'14, 29, 57','what somebody wants','var(--c4)')+box(r,y+100,b,42,'not the same: wrong','','var(--bad)')+line('M'+(r+b/2)+' '+(y+72)+'V'+(y+96),mute)+line('M'+(b+3)+' '+(y+121)+'H'+(r-4),mute);
    el.innerHTML=RD.svg(w,y+146,g,'Above: the code and the claim both come from the model\'s understanding. Below: the code is run, and its result is compared with what somebody wants.')});
  // section 3: the try, step by step
  const B=D.back, diff=e=>'- '+e[0]+'\n+ '+e[1], tail=B.said.split('\n').filter(l=>/^(FAIL:|AssertionError|Ran|FAILED)/.test(l)||/self\.assertEqual/.test(l)).map(l=>l.trim()).join('\n');
  const S=[['Model','var(--c1)','repairs the line that prints',diff(B.edit1),0],['Model','var(--c1)','prints one example, runs its tests, says "done"','print: '+B.example+'\ntests: '+B.own1.join(' in 0.004s: ').replace(/ in 0\.004s: OK/,', OK').replace(/ in 0\.004s/,'')+'\n\n"'+B.done1.split('. ')[0]+'."',0],
    ['Program','var(--mute)','runs the program\'s copy: 46 tests',tail,1],['Program → model','var(--c4)','adds this message to the conversation','Not finished: the tests fail.\n'+tail,1],
    ['Model','var(--c1)','opens its test file (this test is missing), then money.py','in the message:  percent_of(99, 50) should be 50, is 49.5\nin money.py:     99 * 50 / 100 = 49.5',1],['Model','var(--c1)','repairs percent_of',diff(B.edit2),1],
    ['Model','var(--c1)','runs its tests again, says "done"','"... I updated percent_of to use the existing divide function instead of floating-point division to ensure proper rounding to the nearest cent. All 45 tests now pass."',1],['Program','var(--mute)','runs the program\'s copy again','46 of 46 pass: "done" is accepted',2]];
  const paint=i=>{const s=S[i],lamp=['not checked yet','1 of 46 fails','46 of 46 pass'][i<2?0:i<7?1:2],c=[mute,'var(--bad)','var(--good)'][i<2?0:i<7?1:2];
    $('ec-back-fig').innerHTML='<div class="ec-do" style="border-left:4px solid '+s[1]+'"><b>'+s[0]+'</b><br>'+esc(s[2])+'</div><div class="ec-msgs"><div class="hot rd-new" style="--k:'+s[1]+'"><pre>'+esc(s[3])+'</pre></div></div><p class="ec-cap" style="color:'+c+';font-weight:600">The program\'s copy: '+lamp+'</p>'};
  let held=0;const hold=()=>{const f=$('ec-back-fig');f.style.minHeight='';let m=0;S.forEach((_,i)=>{paint(i);m=Math.max(m,f.offsetHeight)});if(m)f.style.minHeight=m+'px'};
  RD.anim({card:'ec-back-card',ctl:'ec-back-ctl',n:S.length,ms:5200,label:'Step of the try',list:'sx-ecback',draw:i=>{const w=$('ec-back-fig').clientWidth;if(w!==held){held=w;hold()}paint(i)}});
  // section 4
  fig('ec-steps',(el,w)=>{const h=150,x0=34,y=v=>h-v*1.9;let g='',top=0;
    [['A test is missing in the model\'s copy (10 tasks)',D.split[0],50,'var(--c5)'],['No test is missing (36 tasks)',D.split[1],180,'var(--c1)']].forEach(([t,a,n,c])=>{const bw=(w-x0)/4;g+='<g transform="translate(0,'+top+')">'+T(0,14,t,{fs:13,w:600,fill:ink});
      [0,25,50].forEach(v=>{g+='<path d="M'+x0+' '+y(v)+'H'+w+'" stroke="var(--line)"/>'+T(x0-6,y(v)+4,v+'%',{a:'end',fs:11,fill:mute})});
      a.forEach((s,i)=>{const x=x0+i*bw+bw*.18,b=bw*.64,p=100*s/n;g+='<rect x="'+x+'" y="'+y(p)+'" width="'+b+'" height="'+(h-y(p))+'" rx="4" fill="'+c+'"/>'+T(x+b/2,y(p)-5,Math.round(p)+'%',{a:'middle',fs:12.5,w:600,fill:ink})+T(x+b/2,h+17,['never','once','twice','3 times'][i],{a:'middle',fs:12,fill:ink})});g+='</g>';top+=h+44});
    el.innerHTML=RD.svg(w,top-14,g,'Solved at most 0, 1, 2, 3 times sent back. Ten tasks: '+D.split[0].join(', ')+' of 50. Other 36: '+D.split[1].join(', ')+' of 180')});
  // section 5
  fig('ec-coins',(el,w)=>{const c=(x,y,v,o)=>'<g opacity="'+(o||1)+'"><circle cx="'+x+'" cy="'+y+'" r="19" fill="color-mix(in srgb,var(--c4) 16%,var(--card))" stroke="var(--c4)" stroke-width="1.5"/>'+T(x,y+5,v,{a:'middle',fs:13,w:600,fill:ink})+'</g>';let g='',L=112;
    [['in the drawer',[50,20,20,20],'',''],["the obvious rule",[50],'10 missing: "cannot"','var(--bad)'],['right',[20,20,20],'60','var(--good)']].forEach(([h,a,t,k],i)=>{const y=22+i*48;g+=T(0,y+5,h,{fs:13,fill:ink});a.forEach((v,j)=>g+=c(L+20+j*44,y,v));if(t)g+=T(L+a.length*44+8,y+5,t,{fs:13,w:600,fill:k})});
    el.innerHTML=RD.svg(w,142,g,'Drawer: one 50, three 20. The rule takes the 50 and cannot go on; three 20s make 60.')});
  fig('ec-waffle',(el,w)=>{const per=11,q=Math.min(26,(w-10)/per),K=[['var(--c4)',"the model's copy"],['var(--c5)',"only the program's copy"],['var(--bad)','only the hidden test']];let g='',k=0;
    D.who.forEach((n,j)=>{for(let i=0;i<n;i++,k++)g+='<rect x="'+(k%per)*q+'" y="'+Math.floor(k/per)*q+'" width="'+(q-4)+'" height="'+(q-4)+'" rx="4" fill="'+K[j][0]+'"/>'});
    const y=Math.ceil(k/per)*q+10;D.who.forEach((n,j)=>{g+='<rect x="0" y="'+(y+j*26)+'" width="16" height="16" rx="4" fill="'+K[j][0]+'"/>'+T(26,y+13+j*26,'<tspan font-weight="650">'+n+'</tspan>  '+K[j][1],{fs:13,fill:ink})});
    el.innerHTML='<p class="ec-cap" style="margin:0 0 8px">Who could have said "wrong"?</p>'+RD.svg(w,y+78,g,'Of 77 wrong results: '+D.who[0]+' fail the model\'s own tests, '+D.who[1]+' only the 46 of the program, '+D.who[2]+' no test of the project')});
  // section 7
  fig('ec-lookfig',(el,w)=>{let g='',y=0;const W=D.look.wrong,R=D.look.right,sum=a=>a.reduce((p,c)=>p+c,0),k=w/sum(R);
    [[W,'wrong before the review',[['repaired','var(--good)'],['changed, still wrong','var(--bad)'],['nothing changed, still wrong','color-mix(in srgb,var(--bad) 45%,var(--card))']]],[R,'right before the review',[['nothing changed','color-mix(in srgb,var(--good) 45%,var(--card))'],['changed, still right','var(--good)'],['spoiled','var(--bad)']]]].forEach(([a,h,L])=>{
      g+=T(0,y+14,'<tspan font-weight="650">'+sum(a)+'</tspan> '+h,{fs:13,fill:ink});let x=0;a.forEach((v,i)=>{g+='<rect x="'+x+'" y="'+(y+24)+'" width="'+Math.max(3,v*k-2)+'" height="26" rx="3" fill="'+L[i][1]+'"/>';x+=v*k});
      a.forEach((v,i)=>{g+='<rect x="0" y="'+(y+60+i*22)+'" width="14" height="14" rx="3" fill="'+L[i][1]+'"/>'+T(22,y+72+i*22,'<tspan font-weight="650">'+v+'</tspan>  '+L[i][0],{fs:12.5,fill:ink})});y+=146});
    el.innerHTML=RD.svg(w,y-14,g,'Wrong before: '+W[0]+' repaired, '+W[1]+' changed and still wrong, '+W[2]+' unchanged. Right before: '+R[0]+' unchanged, '+R[1]+' changed and still right, '+R[2]+' spoiled')});
})();
