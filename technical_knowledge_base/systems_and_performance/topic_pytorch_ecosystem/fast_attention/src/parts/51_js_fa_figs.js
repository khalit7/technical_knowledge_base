// The figures of lesson 15, 2D, with the course's shared drawings (PTW). Recorded data (filled in by lesson15/build_data.py); the numbers written here are checked by lesson15/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',r1=x=>Math.round(x*10)/10;
  $('fa-strip').innerHTML=PTW.strip({lesson:15});$('fa-place').textContent=PTW.place(15);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?8:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const line=(a,b,c,d,s,w,da)=>'<line x1="'+r1(a)+'" y1="'+r1(b)+'" x2="'+r1(c)+'" y2="'+r1(d)+'" stroke="'+(s||'var(--dim)')+'" stroke-width="'+(w||1)+'"'+(da?' stroke-dasharray="5 4"':'')+'/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})};
  // a table of who may see whom: n rows, n columns; f(row, column) gives the fill; axis names at the sides
  const seen=(W,n,f,o)=>{o=o||{};const L=o.left||62,c=Math.min(o.max||34,(W-L-6)/n),X=j=>L+j*c,Y=i=>38+i*c;let b=T(L,14,'the place that is seen',{fs:12.5,fill:M})+T(0,34,'who sees',{fs:12.5,fill:M});
    for(let i=0;i<n;i++){if(!o.few||i%o.few===0||i===n-1){b+=T(X(i)+c/2,33,i,{fs:12,a:'middle',fill:M});b+=T(L-8,Y(i)+c/2+4,(o.rowName||'place ')+i,{fs:12,a:'end',fill:M})}for(let j=0;j<n;j++)b+=rect(X(j)+.6,Y(i)+.6,c-1.2,c-1.2,f(i,j),'var(--line)',{rx:c>14?3:1,sw:.6})}
    return {b,X,Y,c,h:Y(n)+4}};

  fig('fa-f-rule',W=>{const g=seen(W,6,(i,j)=>j<=i?mix(B,50):'var(--soft)');return RD.svg(W,g.h,g.b,'A table of 6 by 6: each place sees itself and the places before it, 21 of 36 cells')});

  // section 1: areas to scale; side in proportion to the window
  fig('fa-f-square',W=>{const S=Math.min(330,W-110),L=4,y0=26;let b='';[[8192,'2,147 MB'],[4096,'537 MB'],[2048,'134 MB'],[1024,'34 MB']].forEach(([t,m],k)=>{const s=S*t/8192;b+=rect(L,y0+S-s,s,s,mix(O,[16,30,48,70][k]),O,{rx:2});if(k<2)b+='<g class="hl">'+T(L+s-6,y0+S-s+17,PTW.num(t)+(k||W<430?': ':' places: ')+m,{fs:k&&W<430?12:13,a:'end',w:700})+'</g>'});
    [[2048,'2,048: 134 MB',.19],['1024','1,024: 34 MB',.06]].forEach(([t,s,f])=>{b+=line(L+S*t/8192,y0+S-S*f,L+S+6,y0+S-S*f,M,1,1)+T(L+S+10,y0+S-S*f+4,s,{fs:12.5,w:600})});const q=S*Math.sqrt(16.777/2147.48);b+=rect(L+S+10,y0,q,q,mix(G,60),G,{rx:2})+T(L+S+10,y0+q+17,'queries:',{fs:12.5})+T(L+S+10,y0+q+33,'17 MB',{fs:12.5,w:700});
    return RD.svg(W,y0+S+4,b,'Areas of the table of shares: 34, 134, 537 and 2,147 MB for 1,024, 2,048, 4,096 and 8,192 places; the queries at 8,192 places take 17 MB')});

  // section 2: one row, piece by piece
  const drA=$('fa-dr-a');
  const stepA=i=>{const W=Math.min(620,RD.width(drA)),n=W<430,g=n?6:12,cw=(W-2*g)/3,y=30;let b=T(0,16,'the row of place 1',{fs:13.5,w:700});
    [['with place 0','fit 0.71','2.03','(10, 0)',1],['with place 1','fit 1.41','4.11','(20, 10)',2],['with place 2','masked','','',9]].forEach(([a,f,w,v,s],k)=>{const x=k*(cw+g),on=i===s,back=i===5&&k===0,gone=(i>s&&!back)||k===2;
      b+=rect(x,y,cw,92,on||back?mix(back?G:O,28):'var(--card)',on?O:back?G:'var(--dim)',{sw:on||back?2.6:1.2,d:gone})+T(x+cw/2,y+20,a,{fs:12.5,a:'middle',fill:M})+T(x+cw/2,y+40,f,{fs:13.5,a:'middle',w:600,fill:k===2?M:I});
      if(k<2)b+=(on||back?'<g class="rd-new">'+T(x+cw/2,y+62,'weight '+w,{fs:13.5,a:'middle',w:700,fill:back?G:O})+'</g>':T(x+cw/2,y+62,i>s?'forgotten':'',{fs:12.5,a:'middle',fill:M}))+T(x+cw/2,y+82,'value '+v,{fs:12.5,a:'middle',fill:M})});
    const st=[['0','0, 0'],['2.03','20.3, 0'],['6.14','102.5, 41.1'],['6.14','102.5, 41.1'],['6.14',''],['6.14','']][i],y2=y+126,bw=(W-g)/2,hot=i===1||i===2;
    b+=T(0,y2-10,i<4?'what is held at this moment':'what is kept',{fs:13.5,w:700})+rect(0,y2,bw,50,mix(B,hot||i>=4?34:14),B,{sw:hot||i===4?2.6:1.2})+T(bw/2,y2+20,'total',{fs:12.5,a:'middle',fill:M})+T(bw/2,y2+41,st[0],{fs:16,a:'middle',w:700});
    b+=rect(bw+g,y2,bw,50,i>=4?'none':mix(B,hot?34:14),i>=4?'var(--dim)':B,{sw:hot?2.6:1.2,d:i>=4})+T(bw+g+bw/2,y2+20,i>=4?'sum: no longer needed':'sum',{fs:12.5,a:'middle',fill:M})+T(bw+g+bw/2,y2+41,st[1],{fs:15,a:'middle',w:700});
    const y3=y2+84,done=i>=3;b+=T(0,y3-10,'the result of place 1',{fs:13.5,w:700})+rect(0,y3,W-1,46,done?mix(G,i===3?34:16):'none',done?G:'var(--dim)',{d:!done,sw:i===3?2.6:1.2})+(done?'<g class="'+(i===3?'rd-new':'')+'">'+T(W/2,y3+29,i===3?'(102.5, 41.1) / 6.14 = (16.7, 6.7)':'(16.7, 6.7)',{fs:n?13.5:15.5,a:'middle',w:700})+'</g>':'');
    b+=i===5?'<g class="rd-new">'+T(W/2,y3+72,'share of place 0, once more: 2.03 / 6.14 = 0.33',{fs:n?12.5:14,a:'middle',w:700,fill:G})+'</g>':'';
    drA.innerHTML=RD.svg(W,y3+80,b,'Step '+(i+1)+' of 6. Total '+st[0]+(st[1]?', sum '+st[1]:'')+(done?', result 16.7, 6.7':''))};
  const A=RD.anim({card:'fa-fig-a',ctl:'fa-ctl-a',n:6,ms:4600,label:'Step through one row',list:'fa-sx-a',draw:stepA});

  // section 4: three doors
  fig('fa-f-doors',W=>{const D=[['flash',['16-bit numbers, no mask tensor,','at most 256 numbers a head,','last dimension: stride 1?'],B],['efficient',['16 or 32 bits, and a head size','that it can cut up,','last dimension: stride 1?'],G],['math',['no condition: it takes the rest,','with the T × T table'],O]],h=94,gp=30;let b=T(W/2,16,'your call',{fs:13.5,a:'middle',w:700});
    D.forEach(([n,q,c],k)=>{const y=40+k*(h+gp),w=W*.7;b+=PTW.arrow(w/2,y-(k?gp-2:18),w/2,y-3,{c:M,w:2})+(k?T(w/2+10,y-10,'no',{fs:13,w:700}):'')+rect(0,y,w,h,mix(c,16),c)+T(12,y+23,n,{fs:16,w:700})+q.map((s,j)=>T(12,y+43+j*18,s,{fs:13})).join('')+PTW.arrow(w+3,y+h/2,W*.79,y+h/2,{c:c,w:2.4})+T(W*.745,y+h/2-9,'yes',{fs:13,a:'middle',w:700})+T(W*.81,y+h/2+5,'runs',{fs:14,w:700,fill:c})});
    return RD.svg(W,40+3*h+2*gp+4,b,'Three kernels asked in turn: flash needs 16-bit numbers, no mask tensor, at most 256 numbers a head and stride 1 in the last dimension, efficient takes 16 or 32 bits and the same stride, math takes the rest')});

  // section 5: time and memory, one block of bars for each window
  const Q=@@FIG cost@@,KN={ms:['flash, word','efficient, word','efficient, no mask','efficient, tensor'],mb:['flash, word','efficient, word','efficient, tensor']},KC={ms:[B,G,'var(--mute)',O],mb:[B,G,O]};
  const bars=(k,unit,dig)=>W=>{const L=124;let b='',y=0;Q.forEach(q=>{const mx=Math.max(...q[k]);b+=T(0,y+15,PTW.num(q.T)+' places',{fs:13.5,w:700});y+=24;q[k].forEach((v,j)=>{const w=(W-L-86)*v/mx;b+=T(0,y+15,KN[k][j],{fs:12.5})+rect(L,y+2,Math.max(2,w),17,mix(KC[k][j],50),KC[k][j],{rx:3})+T(L+Math.max(2,w)+7,y+15.5,dig(v)+' '+unit,{fs:12.5,w:700});y+=23});y+=12});
    return RD.svg(W,Math.max(20,y),b,Q.map(q=>PTW.num(q.T)+' places: '+q[k].map((v,j)=>KN[k][j]+' '+dig(v)+' '+unit).join(', ')).join('; '))};
  fig('fa-f-time',bars('ms','ms',v=>v<1?v.toFixed(2):v.toFixed(v<10?2:1)));fig('fa-f-mem',bars('mb','MB',v=>v<100?v.toFixed(1):PTW.num(Math.round(v))));

  // section 6: a window of 8 places, 5 real
  fig('fa-f-fill',W=>{const g=seen(W,8,(i,j)=>i<5&&j<=i?mix(B,50):'var(--soft)',{left:66});let b=g.b;const {X,Y,c}=g;
    b+=rect(X(5),Y(0),3*c,5*c,'none',O,{rx:3,sw:2.4})+rect(X(0),Y(5),8*c,3*c,mix(M,18),M,{rx:3,d:1})+'<g class="hl">'+T(X(4),Y(6)+c/2+5,'rows that nobody uses',{fs:13,a:'middle',w:600})+'</g>';
    return RD.svg(W,g.h+20,b+T(X(5)+1.5*c,g.h+13,'filled up: 5 to 7',{fs:12.5,a:'middle',fill:O,w:600}),'8 places, 5 real ones. The columns of the filled places 5 to 7 are empty in the rows of the real places')});

  // section 7: 16 places, texts of 10 and 6, tiles of 4
  const drB=$('fa-dr-b'),tx=i=>i<10?0:1,may=(i,j)=>tx(i)===tx(j)&&j<=i,kind=(a,b)=>{let n=0;for(let i=0;i<4;i++)for(let j=0;j<4;j++)n+=may(4*a+i,4*b+j);return n===16?2:n?1:0};
  const stepB=i=>{const W=Math.min(620,RD.width(drB)),K=[0,0];const g=seen(W,16,(r,c)=>{if(!may(r,c))return i===2&&!kind(r>>2,c>>2)?'none':'var(--soft)';const k=kind(r>>2,c>>2);return i<2?mix(tx(r)?O:B,50):i===2?mix(tx(r)?O:B,26):i===3?mix(tx(r)?O:B,k===1?62:16):mix(tx(r)?O:B,k===2?62:i===4?16:40)},{max:27,left:62,few:3}),{X,Y,c}=g;let b=g.b;
    if(i>0)for(let a=0;a<4;a++)for(let d=0;d<4;d++){const k=kind(a,d),on=(i===2&&k===0)||(i===3&&k===1)||(i===4&&k===2);b+=rect(X(4*d),Y(4*a),4*c,4*c,'none',on?I:M,{rx:2,sw:on?3:1.2});if(on&&i>1)b+='<g class="hl rd-new">'+T(X(4*d)+2*c,Y(4*a)+2*c+5,['skip','ask','full'][k],{fs:13,a:'middle',w:700})+'</g>'}
    drB.innerHTML=RD.svg(W,g.h+24,b+T(W/2,g.h+16,['76 of 256 pairs are allowed','16 tiles of 4 × 4','8 empty tiles: no work','7 mixed tiles: the rule is asked for each pair','1 full tile: no need to ask','computed: 8 of 16 tiles'][i],{fs:13.5,a:'middle',w:700}),'16 places, a text of 10 and a text of 6, 16 tiles: 8 empty, 7 mixed, 1 full. Step '+(i+1)+' of 6')};
  const Bm=RD.anim({card:'fa-fig-b',ctl:'fa-ctl-b',n:6,ms:4600,label:'Step through the tiles',list:'fa-sx-b',draw:stepB});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bm.redraw()});
})();
