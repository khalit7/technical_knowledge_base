// The figures of lesson 1, 2D: the course's shared drawings (NTW) and 40_js_pk_data.js (PKD, recorded).
(function(){
  if(!window.NTW||!window.RD||!window.PKD)return;const $=id=>document.getElementById(id),T=NTW.text,D=PKD,B='var(--c1)',O='var(--c2)',G='var(--good)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',I='var(--ink)',X='var(--dim)',r1=x=>Math.round(x*10)/10;
  $('pk-strip').innerHTML=NTW.strip({lesson:1});$('pk-place').textContent=NTW.place(1);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,d)=>'<g class="rd-new">'+NTW.arrow(x1,y1,x2,y2,{c:c,w:2.4,dash:d})+'</g>',svg=(W,H,b,l)=>NTW.svg(W,H,b,l),MONO='ui-monospace,SFMono-Regular,Menlo,Consolas,monospace';
  const say=(W,y,t,ok)=>{const Q=NTW.wrap(t,W-16,12.5),h=Q.length*17+10;return {h,b:rect(.5,y,W-1,h,mix(ok?G:M,14),ok?G:L,{rx:7,c:'rd-new'})+Q.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join('')}};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- four computers in a row
  const N=[['laptop','192.168.1.20'],['home router','192.168.1.1'],['middle router','198.51.100.1'],['server','203.0.113.10']];
  function road(W,at,o){o=o||{};const gap=W>=470?46:14,bw=(W-3*gap-2)/4,wide=W>=470,h=wide?44:42,X=i=>1+i*(bw+gap)+bw/2;let b='';
    for(let i=0;i<3;i++)b+=line(X(i)+bw/2,o.y+h/2,X(i+1)-bw/2,o.y+h/2,M,i===1?3:1.6);if(wide)b+=T((X(1)+X(2))/2,o.y+h/2-7,'40 ms',{a:'middle',fs:11.5,fill:M});
    N.forEach(([n,a],i)=>{const on=i===at,x=X(i)-bw/2;b+=rect(x,o.y,bw,h,on?mix(B,18):C,on?B:M,{sw:on?2.4:1.1});if(wide)b+=T(X(i),o.y+18,n,{a:'middle',fs:13,w:700})+T(X(i),o.y+35,a,{a:'middle',fs:12,fill:M});else{const w=n.split(' ');w.forEach((q,k)=>{b+=T(X(i),o.y+(w.length>1?18+k*15:25),q,{a:'middle',fs:12.5,w:700})})}});
    return {b,X,bw,h}}

  // ---- animation A: one entry of each table
  const A=[{at:0,go:1,who:"The laptop's table",rows:[['default','to the home router'],['192.168.1.0/24','directly']],win:0,note:'to 203.0.113.10: not a neighbour'},
    {at:1,go:2,who:"The home router's table",rows:[['default','to the middle router'],['192.168.1.0/24','directly, at home'],['198.51.100.0/24','directly, on the long line']],win:0,note:'to 203.0.113.10: only the default entry fits'},
    {at:2,go:3,who:"The middle router's table",rows:[['192.0.2.0/24','directly, the name servers'],['198.51.100.0/24','directly, on the long line'],['203.0.113.0/24','directly, the services']],win:2,note:'to 203.0.113.10: the third entry fits, with 24 bits'},
    {at:3,who:'The server',rows:[['203.0.113.10','my own address']],win:0,note:'arrived',ok:1},
    {at:3,go:2,back:1,who:"The server's table, for its answer",rows:[['default','to the middle router'],['10.0.0.0/24','directly, inside the service'],['203.0.113.0/24','directly, the services']],win:0,note:'the answer is a new packet and starts from the beginning',ok:1}];
  function sceneA(W,s){const R=road(W,s.at,{y:34});let b=R.b;const px=s.go!==undefined?(R.X(s.at)+R.X(s.go))/2:R.X(s.at),pw=W<470?58:78;
    const ax=s.go!==undefined?arr(R.X(s.at),14,R.X(s.go),14,s.back?G:B):'';b+=ax+rect(Math.min(W-pw-1,Math.max(1,px-pw/2)),2,pw,24,s.back?mix(G,30):mix(B,30),s.back?G:B,{rx:5,c:'rd-new'})+T(Math.min(W-pw/2-1,Math.max(pw/2+1,px)),18,s.back?'answer':'question',{a:'middle',fs:W<470?11.5:12.5,w:700});
    let y=34+R.h+16;b+=rect(.5,y,W-1,30+3*32,mix(B,4),L,{rx:10})+T(11,y+20,s.who,{fs:13,w:700});
    s.rows.forEach(([g,t],i)=>{const on=i===s.win,yy=y+30+i*32,k=W<400?112:138;b+=rect(7,yy,W-14,27,on?mix(G,20):C,on?G:L,{sw:on?2:1,rx:5,c:on?'rd-new':''})+T(15,yy+18,g,{fs:12.5,w:on?700:500,mono:0})+T(15+k,yy+18,t,{fs:12.5,fill:on?I:M,w:on?700:400})});
    y+=30+3*32+10;const q=say(W,y,s.note,s.ok);return svg(W,y+44,b+q.b,'The packet is at the '+N[s.at][0]+'. '+s.who+': '+s.rows.map(r=>r.join(' ')).join('; ')+'. '+s.note)}

  // ---- animation B: traceroute
  const BS=[{n:0,note:'the laptop knows only its own router'},{n:1,note:'the first report: 192.168.1.1'},{n:2,note:'the second report: 198.51.100.1'},{n:3,note:'the server itself reports: the end is reached',ok:1}],TR=[['192.168.1.1','0.03 ms'],['198.51.100.1','80.1 ms'],['203.0.113.10','80.1 ms']];
  function sceneB(W,s){const R=road(W,s.n,{y:2}),y0=2+R.h+12,lh=62;let b=R.b;if(!s.n)b=road(W,0,{y:2}).b;
    for(let k=1;k<=3;k++){const y=y0+(k-1)*lh,on=k<=s.n,cur=k===s.n;b+='<g opacity="'+(on?cur||s.n===3?1:.6:.28)+'"'+(cur?' class="rd-new"':'')+'>'+line(R.X(0),y+13,R.X(k),y+13,B,2.4)+line(R.X(k),y+41,R.X(0),y+41,O,2,1)+(on?'<path d="M'+r1(R.X(0)+1)+' '+(y+41)+'l9 -5v10z" fill="'+O+'"/>':'');
      for(let i=0;i<=k;i++){const v=i===3?1:k-i,dead=v===0;b+='<circle cx="'+r1(R.X(i))+'" cy="'+(y+13)+'" r="11" fill="'+(dead?mix(O,45):i===3?mix(G,40):C)+'" stroke="'+(dead?O:i===3?G:B)+'" stroke-width="1.8"/>'+T(R.X(i),y+17.5,String(v),{a:'middle',fs:12.5,w:700})}
      const lab=k===3?'"nobody here waits for this"':'"hop limit used up"',mid=(R.X(0)+R.X(k))/2,w=NTW.textWidth(lab,12)*1.06+8,cx=Math.max(w/2+14,mid);b+=(k===1?T(R.X(1)+16,y+45,lab,{fs:12}):rect(cx-w/2,y+33,w,16,C,'none')+T(cx,y+45,lab,{a:'middle',fs:12}))+'</g>'}
    let y=y0+3*lh+2;b+=rect(.5,y,W-1,26+3*20,S,L,{rx:8})+T(10,y+18,'traceroute prints',{fs:12,fill:M});TR.forEach(([a,t],i)=>{b+=i<s.n?'<g'+(i===s.n-1?' class="rd-new"':'')+'>'+T(14,y+38+i*20,(i+1)+'  '+a,{fs:12.5,mono:1,w:600})+T(W-14,y+38+i*20,t,{a:'end',fs:12.5,mono:1})+'</g>':T(14,y+38+i*20,(i+1)+'  ...',{fs:12.5,mono:1,fill:M})});
    y+=26+60+10;const q=say(W,y,s.note,s.ok);return svg(W,y+44,b+q.b,'Packets with hop limit 1, 2 and 3; '+s.n+' sent so far. '+s.note)}

  // ---- animation C: address translation
  const srv='203.0.113.10',out='198.51.100.7',lap='192.168.1.20',pho='192.168.1.21',P=D.phone;
  const CS=[{who:0,dir:1,inn:[lap,srv,'7'],rows:0,note:'inside the home, the sender is the laptop'},{who:0,dir:1,inn:[lap,srv,'7'],out:[out,srv,'7'],ch:[0],rows:1,lit:0,note:'outside, the same packet comes from the router'},
    {who:0,dir:-1,out:[srv,out,'7'],rows:1,note:'the server has never seen 192.168.1.20'},{who:0,dir:-1,out:[srv,out,'7'],inn:[srv,lap,'7'],ch:[1],rows:1,lit:0,ok:1,note:'number 7 belongs to the laptop'},
    {who:1,dir:1,inn:[pho,srv,'7'],out:[out,srv,P],ch:[0,2],rows:2,lit:1,note:'7 is taken outside, so the phone gets '+P},{who:1,dir:-1,out:[srv,out,P],inn:[srv,pho,'7'],ch:[1,2],rows:2,lit:1,ok:1,note:'number '+P+' belongs to the phone'}];
  function sceneC(W,s){const g=W<470?16:40,bw=(W-2*g-2)/3,X=i=>1+i*(bw+g);let b='';const box=(x,y,h,n,a,on)=>rect(x,y,bw,h,on?mix(B,18):C,on?B:M,{sw:on?2.4:1.1})+T(x+bw/2,y+h/2-(a?3:-4),n,{a:'middle',fs:13,w:700})+(a?T(x+bw/2,y+h/2+14,a,{a:'middle',fs:12,fill:M}):'');
    b+=box(X(0),2,42,'laptop',lap,s.who===0)+box(X(0),52,42,'phone',pho,s.who===1)+box(X(1),2,92,'home router','',!!s.ch)+T(X(1)+bw/2,72,'outside:',{a:'middle',fs:11.5,fill:M})+T(X(1)+bw/2,86,out,{a:'middle',fs:12,fill:M})+box(X(2),2,92,'server',srv,s.dir===-1&&!s.inn);
    const yy=s.who?73:23,go=(x1,x2,y,on)=>on?(s.dir>0?arr(x1,y,x2,y,s.dir>0?B:G):arr(x2,y,x1,y,G)):line(x1,y,x2,y,L,1.4);b+=go(X(0)+bw,X(1),yy,s.inn)+go(X(1)+bw,X(2),48,s.out);if(!s.who)b+=line(X(0)+bw,73,X(1),73,L,1.4);else b+=line(X(0)+bw,23,X(1),23,L,1.4);
    const cw=(W-12)/2,cy=108,ch=92,K=['from','to','number'],card=(x,t,v,side)=>{let q=T(x+9,cy+18,t,{fs:12.5,w:700});if(!v)return rect(x,cy,cw,ch,'none',L,{d:1,rx:8})+T(x+cw/2,cy+ch/2+4,s.dir>0?'not there yet':'not there yet',{a:'middle',fs:12,fill:M});
      v.forEach((z,i)=>{const chg=side&&(s.ch||[]).includes(i),y=cy+27+i*21;if(chg)q+=rect(x+5,y,cw-10,19,mix(O,30),O,{rx:4,c:'rd-new'});q+=T(x+9,y+14,K[i],{fs:12,fill:M})+T(x+cw-9,y+14,z,{a:'end',fs:12.5,w:700})});return rect(x,cy,cw,ch,side?C:mix(M,4),side?B:L,{rx:8,sw:side?1.6:1})+q};
    const newIn=s.dir<0;b+=card(1,W<400?'packet at home':'the packet, at home',s.inn,!!s.inn&&(newIn||!s.out))+card(cw+11,W<400?'packet outside':'the packet, outside',s.out,!!s.out&&(!newIn||!s.inn));
    let y=cy+ch+12;b+=rect(.5,y,W-1,28+2*28,mix(B,4),L,{rx:9})+T(10,y+18,"the router's table: inside, outside",{fs:12.5,w:700});[[lap+', 7',out+', 7'],[pho+', 7',out+', '+P]].forEach((r,i)=>{const on=s.lit===i,q=y+26+i*28;b+=i<s.rows?rect(6,q,W-12,24,on?mix(G,22):C,on?G:L,{rx:5,sw:on?2:1,c:on?'rd-new':''})+T(13,q+16.5,r[0],{fs:12,w:600})+T(W-13,q+16.5,r[1],{a:'end',fs:12,w:600}):rect(6,q,W-12,24,'none',L,{rx:5,d:1})});
    y+=28+56+10;const q=say(W,y,s.note,s.ok);return svg(W,y+44,b+q.b,'The packet at home: '+(s.inn?'from '+s.inn[0]+' to '+s.inn[1]+' number '+s.inn[2]:'nothing yet')+'; outside: '+(s.out?'from '+s.out[0]+' to '+s.out[1]+' number '+s.out[2]:'nothing yet')+'. '+s.note)}
  const play=(k,Q,f,label,ms)=>{const el=$('pk-dr-'+k);if(!el)return;const a=RD.anim({card:'pk-fig-'+k,ctl:'pk-ctl-'+k,n:Q.length,draw:i=>{el.innerHTML=f(RD.width(el),Q[i])},ms:ms||4800,label,list:'pk-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',A,sceneA,'Step of the way');play('b',BS,sceneB,'Packet of traceroute',5200);play('c',CS,sceneC,'Step of the translation',5200);

  // ---- the map: every computer of the lesson, twice: without the routers' addresses (opening) and with the three networks (section 4)
  fig('pk-puz',W=>{const g=10,hw=(W-g-2)/2,fs=W<420?11.5:12.5,p=W<420?4:7,bw=(hw-3*p)/2;let b='';const box=(x,y,w,h,n,L,c)=>rect(x,y,w,h,c?mix(c,20):C,c||M,{sw:c?2:1.2})+T(x+w/2,y+18,n,{a:'middle',fs:13,w:700})+L.map((t,i)=>T(x+w/2,y+35+i*15,t,{a:'middle',fs})).join('');
    const mx=W/2,my=212;[["Ana's home",'home router'],["Ben's home","Ben's router"]].forEach(([n,r],i)=>{const x=1+i*(hw+g),lx=i?x+hw/2-bw/2:x+p,rw=Math.min(hw-2*p,Math.max(200,hw*.62)),rx=x+hw/2-rw/2;b+=rect(x,1,hw,150,mix(B,4),L,{d:1,rx:10})+T(x+9,18,n,{fs:12.5,w:600,fill:M});
      b+=line(lx+bw/2,74,lx+bw/2,112,M,1.6)+(i?'':line(x+2*p+bw+bw/2,74,x+2*p+bw+bw/2,112,M,1.6))+line(x+hw/2,140,mx+(i?26:-26),my,B,3)+box(lx,28,bw,46,'laptop',['192.168.1.20'],O)+(i?'':box(x+2*p+bw,28,bw,46,'phone',['192.168.1.21']))+box(rx,110,rw,32,r,[],B)});
    const w=Math.min(190,W*.52);b+=T(mx,174,'the long line',{a:'middle',fs:12.5,w:600})+T(mx,190,W<420?'40 ms':'40 ms one way',{a:'middle',fs:12.5,fill:M})+line(mx,my+32,mx,my+56,M,1.6)+box(mx-w/2,my,w,32,'middle router',[],B)+box(mx-w/2,my+56,w,46,'server (chat.test)',['203.0.113.10']);
    return svg(W,my+104,b,"Ana's home: laptop 192.168.1.20 and phone 192.168.1.21 behind the home router. Ben's home: laptop 192.168.1.20 behind Ben's router. The long line, 40 ms, leads from both routers to the middle router, and from there it is one step to the server, 203.0.113.10")});
  fig('pk-nets',W=>{const F=[["Ana's home",'192.168.1.0/24',1,B],['the long line, 40 ms one way','198.51.100.0/24',133,O],["the server's network",'203.0.113.0/24',265,G]],h=122,fs=12.5;let b='';F.forEach(([n,r,y,c])=>{b+=rect(1,y,W-2,h,mix(c,7),c,{rx:10,sw:1.4})+T(12,y+18,n,{fs,w:700})+T(12,y+35,r,{fs})});
    const q=(W-2-4*8)/3,X=i=>9+i*(q+8),chip=(i,y,n,a)=>rect(X(i),y,q,44,C,M,{sw:1.2})+T(X(i)+q/2,y+18,n,{a:'middle',fs:12.5,w:700})+T(X(i)+q/2,y+35,a,{a:'middle',fs:W<400?11.5:12.5});
    // a router: one box across the border of two frames, one address on each side
    const rt=(i,y,n,up,dn)=>rect(X(i),y,q,72,mix(B,22),B,{sw:2.2})+T(X(i)+q/2,y+16,up,{a:'middle',fs:W<400?11.5:12.5})+T(X(i)+q/2,y+40,n,{a:'middle',fs:12.5,w:700})+T(X(i)+q/2,y+65,dn,{a:'middle',fs:W<400?11.5:12.5});
    b+=chip(0,56,'laptop','192.168.1.20')+chip(1,56,'phone','192.168.1.21')+rt(2,92,'home router','192.168.1.1','198.51.100.7')+chip(0,188,"Ben's router",'198.51.100.8')+rt(2,224,'middle router','198.51.100.1','203.0.113.1')+chip(0,320,'server','203.0.113.10');
    return svg(W,389,b,"Three networks. Ana's home, 192.168.1.0/24: laptop .20, phone .21, home router .1. The long line, 198.51.100.0/24: home router .7, Ben's router .8, middle router .1. The server's network, 203.0.113.0/24: middle router .1, server .10")});
  // ---- a question cut into packets
  fig('pk-cut',W=>{const tot=4199,hd=[22,20],k=(W-2-hd[0]-hd[1]-4)/1448,kt=(W-2)/tot,cs=[mix(G,42),mix(G,26),mix(G,14)];let b=T(1,14,'what the program sends: 4,199 bytes',{fs:12.5,w:600}),x=1;D.pieces.forEach(([z,d],i)=>{b+=rect(x,22,d*kt-1,30,cs[i],G,{rx:3})+T(x+d*kt/2,42,'part '+(i+1),{a:'middle',fs:12.5,w:600});x+=d*kt});
    b+=T(1,80,'what crosses the line: three packets',{fs:12.5,w:600});D.pieces.forEach(([z,d],i)=>{const y=88+i*42;b+=rect(1,y,hd[0],32,mix(B,55),B,{rx:3})+rect(1+hd[0]+2,y,hd[1],32,mix(M,35),M,{rx:3})+rect(1+hd[0]+hd[1]+4,y,d*k,32,cs[i],G,{rx:3})+T(1+hd[0]+hd[1]+4+d*k/2,y+21,'part '+(i+1)+': '+NTW.num(d)+' bytes',{a:'middle',fs:12.5,w:600})});return svg(W,88+3*42-6,b,'4,199 bytes are cut into parts of 1,448, 1,448 and 1,303 bytes; each travels in a packet with a label of 20 bytes and 32 bytes of TCP')});
  fig('pk-lab',W=>{const H='45 00 00 54 cf af 40 00 40 01 6d 32 c0 a8 01 14 cb 00 71 0a'.split(' '),c=Math.min(46,(W-150)/4),F=[[2,2,'size: 84',M],[8,1,'hop limit: 64, kind: 1',O],[9,1,'',G],[12,4,'from: 192.168.1.20',B],[16,4,'to: 203.0.113.10',"var(--c4)"]],col=i=>{const f=F.find(f=>i>=f[0]&&i<f[0]+f[1]);return f&&f[3]};let b='';
    H.forEach((h,i)=>{const x=1+(i%4)*c,y=2+Math.floor(i/4)*34,q=col(i);b+=rect(x,y,c-3,30,q?mix(q,q===M?38:32):'none',q||L,{rx:4})+T(x+(c-3)/2,y+20,h,{a:'middle',fs:13,mono:1,w:q?700:400,fill:q?I:M})});F.forEach(f=>{if(f[2])b+=T(4*c+8,2+Math.floor(f[0]/4)*34+20,f[2],{fs:12.5,w:600})});b+=T(4*c+8,2+34+20,'not needed here',{fs:12.5,fill:M});return svg(W,172,b,'The 20 bytes of the label: '+H.join(' '))});
  // ---- 32 bits, compared
  fig('pk-bits',W=>{const Q=[['192.168.1.20',"Ana's laptop"],['192.168.1.21',"Ana's phone"],['203.0.113.10','the server'],['192.168.2.21','looks similar']],g=W<430?3:7,c=(W-4-3*g)/32,a0=PKR.bits(PKR.num(Q[0][0]));let b='';
    Q.forEach(([a,n],r)=>{const y=r*66,z=PKR.bits(PKR.num(a)),bad=[...z.slice(0,24)].some((v,i)=>v!==a0[i]);b+=T(1,y+15,a+'/24',{fs:12.5,w:700})+T(W-1,y+15,n+(r?bad?': no':': neighbour':''),{a:'end',fs:12.5,w:600,fill:r?bad?O:G:M});
      [...z].forEach((v,i)=>{const x=2+i*c+Math.floor(i/8)*g,net=i<24,dif=net&&v!==a0[i];b+=rect(x,y+25,c-1,22,net?dif?mix(O,55):mix(G,28):S,'none',{rx:1.5})+T(x+(c-1)/2,y+40.5,v,{a:'middle',fs:W<430?11:12,mono:1,fill:net?I:M,w:dif?700:400})});b+=rect(.7,y+22.5,24*c+2*g+1.6,27,'none',bad?O:G,{sw:1.8,rx:4})});
    return svg(W,4*66-10,b,'The 32 bits of four addresses; the phone has the same first 24 bits as the laptop, the server and 192.168.2.21 do not')});
  // ---- at home
  fig('pk-home',W=>{const bw=Math.min(150,(W-70)/2),x1=12,x2=W-12-bw,h=50;let b=rect(1,1,W-2,212,mix(B,4),L,{d:1,rx:12})+T(12,20,"Ana's home: 192.168.1.0/24",{fs:12.5,w:600,fill:M});const box=(x,y,hh,n,L2,c)=>rect(x,y,bw,hh,c?mix(c,18):C,c||M,{sw:c?2:1.2})+T(x+bw/2,y+20,n,{a:'middle',fs:13,w:700})+L2.map((t,i)=>T(x+bw/2,y+37+i*16,t,{a:'middle',fs:12})).join('');
    b+=NTW.arrow(x1+bw,104,x2,64,{c:G,w:2.6})+NTW.arrow(x1+bw,120,x2,164,{c:B,w:2.6})+box(x1,86,h,'laptop',['192.168.1.20'])+box(x2,36,h,'phone',['192.168.1.21'],G)+box(x2,130,68,'home router',['192.168.1.1','and 198.51.100.7'],B);
    b+=NTW.arrow(x2+bw/2,199,x2+bw/2,240,{c:B,w:2.6})+T(x2+bw/2-10,234,'to the server',{a:'end',fs:12.5,w:600});return svg(W,246,b,'The laptop sends packets for the phone directly, and packets for the server to the home router, which passes them on')});
  // ---- ten questions, ten answers
  fig('pk-late',W=>{const x1=92,x2=W-96,top=34,k=1.62,Y=t=>top+t*k,H=Y(250);let b=T(x1,14,'question sent',{a:'middle',fs:12.5,w:700})+T(x2,14,'answer arrives',{a:'middle',fs:12.5,w:700})+line(x1,top-10,x1,H,M,1.6)+line(x2,top-10,x2,H,M,1.6);
    D.asks.forEach((t,i)=>{const lost=i===5;b+=T(x1-10,Y(t)+4,(i+1)+' at '+Math.round(t),{a:'end',fs:12.5,w:600,fill:lost?O:I});});let last=0,ys=D.answers.map(([n,t])=>last=Math.max(Y(t),last+15));
    D.answers.forEach(([n,t],i)=>{const c=n===4?O:B;b+=line(x1+(0),Y(D.asks[n-1]),x2-2,Y(t),c,n===4?2.2:1.5)+line(x2,Y(t),x2+9,ys[i],M,1)+T(x2+12,ys[i]+4,n+' at '+Math.round(t),{fs:12.5,w:600,fill:n===4?O:I})});
    b+=T(x1+8,Y(D.asks[5])+4,'no answer',{fs:12,fill:O,w:600,halo:1});
    return svg(W,H+4,b,'Answers in the order of arrival: '+D.answers.map(a=>a[0]+' at '+a[1]+' ms').join(', '))});

  // ---- the live box
  (function(){const box=$('pk-live');if(!box)return;const pre=$('pk-pre'),ex=$('pk-exs'),to=$('pk-to'),tab=$('pk-tab'),res=$('pk-res'),esc=RD.esc;let cur=0;
    pre.innerHTML=D.presets.map((p,i)=>'<button data-m="'+i+'">'+esc(p.name)+'</button>').join('');
    function load(i,a){cur=i;const p=D.presets[i];tab.value=p.lines.map(l=>l[0]+'  '+l[1]).join('\n');tab.rows=Math.max(3,p.lines.length+1);to.value=p.try[a===undefined?(i===2?0:0):a];ex.innerHTML=p.try.map(t=>'<button data-m="'+t+'">'+t+'</button>').join('');pre.querySelectorAll('button').forEach((b,k)=>b.classList.toggle('on',k===i));go()}
    const bitrow=(a,r)=>{const z=PKR.bits(a);return '<span class="pk-bits" aria-hidden="true">'+[...z].map((v,i)=>(i&&i%8===0?' ':'')+'<i class="'+(i<Math.min(r.k,r.same)?'s':i===r.same&&i<r.k?'d':'f')+'">'+v+'</i>').join('')+'</span>'};
    function go(){ex.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.m===to.value.trim()));const L=tab.value.split('\n').map(s=>s.trim()).filter(Boolean).map(s=>{const m=/^(\S+)\s*(.*)$/.exec(s);return [m[1],m[2]]});
      if(!L.length){res.innerHTML='<p class="say bad">The table is empty: nothing fits, "Network is unreachable".</p>';return}
      const R=PKR.route(L.map(l=>l[0]),to.value);if(R.err){res.innerHTML='<p class="say bad">'+esc(R.err)+'</p>';return}
      const fit=R.rows.filter(r=>r.fits).length,w=R.rows[R.win];
      res.innerHTML=R.rows.map((r,i)=>'<div class="pk-ln '+(i===R.win?'win':r.fits?'':'no')+'"><div class="h"><b>'+esc(r.name)+'</b><span>'+(r.k===0?'fits everything, compares 0 bits':r.fits?'fits: all '+r.k+' bits are equal':'does not fit: bit '+(r.same+1)+' of its '+r.k+' differs')+'</span></div>'+bitrow(R.address,r)+'</div>').join('')+
        (w?'<p class="say">'+(fit>1?fit+' entries fit. The longest wins, with '+w.k+' bits: ':'One entry fits: ')+'<b>'+esc(w.name)+'</b>. Next step: '+esc(L[R.win][1]||'(not written in the table)')+'.</p>':'<p class="say bad">No entry fits: the packet is not sent, "Network is unreachable".</p>')}
    pre.addEventListener('click',e=>{const b=e.target.closest('button');if(b)load(+b.dataset.m)});ex.addEventListener('click',e=>{const b=e.target.closest('button');if(b){to.value=b.dataset.m;go()}});to.addEventListener('input',go);tab.addEventListener('input',go);load(0)})();
  // ---- Advanced: two ranges
  (function(){const a=$('pk-ra'),b=$('pk-rb'),o=$('pk-rr');if(!a)return;const go=()=>{$('pk-rx').querySelectorAll('button').forEach(q=>q.classList.toggle('on',q.dataset.a===a.value.trim()&&q.dataset.b===b.value.trim()));const r=PKR.clash(a.value,b.value);if(r.err){o.innerHTML='<p class="say bad">'+RD.esc(r.err)+'</p>';return}const s=x=>x.name+': '+PKR.dot(x.net)+' to '+r.end(x);
      o.innerHTML='<p class="small" style="margin:12px 0 0">'+s(r.a)+'<br>'+s(r.b)+'</p>'+(r.meet?'<p class="say bad">No. '+(r.equal?'They are the same range':r.small.name+' lies completely inside '+r.big.name)+': '+NTW.num(r.count)+' address'+(r.count>1?'es exist':' exists')+' in both.</p>':'<p class="say">Yes. No address is in both.</p>')};
    a.addEventListener('input',go);b.addEventListener('input',go);$('pk-rx').addEventListener('click',e=>{const q=e.target.closest('button');if(q){a.value=q.dataset.a;b.value=q.dataset.b;go()}});go()})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
