// The figures of lesson 16, 2D: eight messages in different layouts, the real pages of one chat, and the two that step. Numbers: 56_js_ns_data.js (NSD, from lesson16/l16.json).
(function(){
  if(!window.DBW||!window.RD||!window.NSD)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.NSD,r1=x=>Math.round(x*10)/10,num=DBW.num;
  $('ns-strip').innerHTML=DBW.strip({lesson:16});$('ns-place').textContent=DBW.place(16);
  const CHAT={1:1,2:1,3:2,4:1,5:3,6:1,7:4,8:4,9:1},COL={1:'var(--c4)',2:'var(--c2)',3:'var(--c3)',4:'var(--mute)'},H=44;
  const tint=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const both=(id,f)=>{const g=()=>{const el=$(id);if(el)f(el,RD.width(el))};g();RD.onRender(g);RD.onResize(g)};
  // one message: its id, and the chat it belongs to; o.hit: part of the answer; o.miss: should be here and is not
  const cell=(x,y,w,id,o)=>{const c=COL[CHAT[id]];return '<rect x="'+r1(x)+'" y="'+y+'" width="'+r1(w)+'" height="'+H+'" rx="5" fill="'+(o.miss?'none':tint(c,o.hit?38:16))+'" stroke="'+(o.miss?'var(--bad)':tint(c,60))+'"'+(o.miss?' stroke-dasharray="4 3" stroke-width="2"':'')+'/>'+
    T(x+w/2,y+20,o.miss?id+'?':id,{a:'middle',fs:16,w:o.hit||o.miss?750:450,fill:o.miss?'var(--bad)':o.hit?'var(--ink)':'var(--mute)'})+T(x+w/2,y+36,o.miss?'missing':'chat '+CHAT[id],{a:'middle',fs:12,fill:'var(--mute)'})};
  const frame=(x,y,w,h,on)=>'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="8" fill="'+(on?tint('var(--c1)',9):'none')+'" stroke="'+(on?'var(--c1)':'var(--line)')+'" stroke-width="'+(on?3:1.3)+'"/>';
  // boxes of the disk, two messages in each
  const boxes=(W,y,title,B,read,ans)=>{let s=T(1,y+13,title,{fs:13.5,w:700});const per=W<430?2:4,g=10,bw=Math.min(150,(W-4-(per-1)*g)/per),cw=(bw-15)/2;y+=24;
    B.forEach((b,i)=>{const x=2+(i%per)*(bw+g),yy=y+Math.floor(i/per)*(H+22),on=read.includes(i);s+=frame(x,yy,bw,H+12,on);b.forEach((m,j)=>s+=cell(x+5+j*(cw+5),yy+6,cw,m,{hit:ans.includes(m)}))});
    return [s,y+Math.ceil(B.length/per)*(H+22)+8]};
  both('ns-l1',(el,W)=>{let [a,y]=boxes(W,0,'By facts, in the order of arrival: 2 boxes',[[1,2],[3,4],[5,6],[7,8]],[1,2],[4,6]);const [b,z]=boxes(W,y+6,'For the question, by chat and time: 1 box',[[1,2],[4,6],[3,5],[7,8]],[1],[4,6]);
    el.innerHTML=DBW.svg(W,z-6,a+b,'The eight messages in boxes of two. In the order of arrival, 4 and 6 lie in two boxes; sorted by chat and time, they lie in one.')});
  // one line for each document, partition or list; kind says what is read
  const lines=(W,L,kind,ans)=>{let s='',y=0;const cw=Math.min(66,(W-14-4*5)/5);L.forEach(([name,ids],i)=>{const n=ids.length,w=n*(cw+5)+7,on=i===0;s+=T(1,y+13,name,{fs:13.5,w:700});y+=20;s+=frame(2,y,w,H+12,on&&kind==='all');
      ids.forEach((m,j)=>s+=cell(7+j*(cw+5),y+6,cw,m,{hit:on&&ans.includes(m)}));
      if(on&&kind!=='all'){const k=kind==='front'?0:n-2;s+='<rect x="'+r1(4+k*(cw+5))+'" y="'+(y+2)+'" width="'+r1(2*(cw+5)+1)+'" height="'+(H+8)+'" rx="7" fill="none" stroke="var(--c1)" stroke-width="3"/>'}y+=H+26});return [s,y]};
  const show=(id,L,kind,ans,label)=>both(id,(el,W)=>{const [s,y]=lines(W,L,kind,ans);el.innerHTML=DBW.svg(W,y-8,s,label)});
  show('ns-l3',[['document 1, "Cooking rice"',[1,2,4,6]],['document 2, "A poem"',[3]],['document 3, "Welsh greetings"',[5]],['document 4, "Money back"',[7,8]]],'all',[4,6],'Four documents, one for each chat. Document 1 with messages 1, 2, 4 and 6 is read as a whole.');
  show('ns-l4',[['partition chat_id = 1',[6,4,2,1]],['partition chat_id = 2',[3]],['partition chat_id = 3',[5]],['partition chat_id = 4',[8,7]]],'front',[4,6],'Four partitions, one for each chat, newest first. Only messages 6 and 4 at the front of partition 1 are read.');
  show('ns-l4b',[['partition user_id = 1 (Emma)',[6,4,3,2,1]],['partition user_id = 2 (Karim)',[8,7]],['partition user_id = 3 (Lucia)',[5]]],'all',[6,4,3,2,1],'Three partitions, one for each user. Emma has 6, 4, 3, 2 and 1; Karim 8 and 7; Lucia 5.');
  show('ns-l5',[['key chat:1',[1,2,4,6]],['key chat:2',[3]],['key chat:3',[5]],['key chat:4',[7,8]]],'back',[4,6],'Four lists, one for each chat, oldest first. Messages 4 and 6 at the end of the list chat:1 are read.');
  // the real chat: its pages in the table, to scale
  both('ns-strip-real',(el,W)=>{const N=D.table,X=p=>2+p/N*(W-4),h=54,last=new Set(D.last);let s='<rect x="2" y="24" width="'+(W-4)+'" height="'+h+'" rx="4" fill="var(--soft)" stroke="var(--line)"/>';
    s+=T(2,15,'page 0',{fs:12,fill:'var(--mute)'})+T(W-2,15,'page '+num(N),{fs:12,a:'end',fill:'var(--mute)'});
    D.pages.forEach(p=>{const on=last.has(p);s+='<rect x="'+r1(X(p))+'" y="'+(on?20:26)+'" width="'+(on?1.6:1)+'" height="'+(on?h+8:h-4)+'" fill="'+(on?'var(--c1)':'var(--mute)')+'"'+(on?'':' opacity=".55"')+'/>'});
    s+=T(X(D.last[0]),96,'the latest 50: '+D.last.length+' pages',{fs:13,w:700,a:'middle'});el.innerHTML=DBW.svg(W,104,s,'The table as a bar: the chat has messages on '+D.pages.length+' pages, about in the middle of the table, and the latest 50 on '+D.last.length+' of them')});
  // section 7: tokens 0 to 99 (made up), four machines, three copies, a quorum, a fifth machine
  const TK=[[2,12],[1,31],[4,57],[3,88]];let ri=0;
  const ring=i=>{ri=i;const el=$('ns-ring'),W=RD.width(el),X=t=>2+t/100*(W-4),five=i===4,M=five?[['A',0,24],['E',25,37],['B',38,49],['C',50,74],['D',75,99]]:[['A',0,24],['B',25,49],['C',50,74],['D',75,99]],y=62;let s='';
    const holds=[['B'],['B','C','D'],['B','C','D'],['B','C','D'],['E','B','C','D']][i],down=i===2?'D':i===3?'B':'',asked=i===2?['B','C']:i===3?['C','D']:[],msg=(m)=>i===2?(m==='D'?'6':'9'):i===3?(m==='D'?'6':'9'):five?'9':'6';
    TK.forEach(([c,t])=>{const x=X(t+.5),on=c===1;s+='<line x1="'+r1(x)+'" y1="42" x2="'+r1(x)+'" y2="'+(y+2)+'" stroke="'+(on?'var(--c1)':'var(--mute)')+'" stroke-width="'+(on?3:1.5)+'"/>'+T(x,18,'chat '+c,{a:'middle',fs:13,w:on?750:450})+T(x,35,t,{a:'middle',fs:13,w:on?750:450})});
    M.forEach(([n,a,b])=>{const x=X(a),w=X(b+1)-x-3,dn=n===down,old=five&&n==='D',nw=five&&n==='E',cx=x+w/2;s+='<rect x="'+r1(x)+'" y="'+y+'" width="'+r1(w)+'" height="48" rx="6" fill="'+(nw?tint('var(--good)',22):'var(--soft)')+'" stroke="'+(dn?'var(--bad)':nw?'var(--good)':'var(--line)')+'"'+(dn?' stroke-dasharray="5 4" stroke-width="2"':'')+'/>'+T(cx,y+20,n,{a:'middle',fs:16,w:700})+T(cx,y+38,a+(w<60?'-':' to ')+b,{a:'middle',fs:12,fill:'var(--mute)'});
      if(holds.includes(n)){const cw=Math.min(w,82),q=asked.includes(n);s+='<rect x="'+r1(cx-cw/2)+'" y="'+(y+58)+'" width="'+r1(cw)+'" height="44" rx="6" fill="'+tint('var(--c4)',dn||old?8:26)+'" stroke="'+(q?'var(--c1)':tint('var(--c4)',60))+'" stroke-width="'+(q?3:1)+'"/>'+T(cx,y+76,'chat 1',{a:'middle',fs:cw<60?11:12.5,w:600})+T(cx,y+93,dn?'down':old?'may go':cw<60?'to '+msg(n):'newest: '+msg(n),{a:'middle',fs:12,fill:dn?'var(--bad)':'var(--ink)'})}});
    const st=['Token 31 lies between 25 and 49: machine B.','Copies on B and the next two, C and D.','The write reaches B and C: 2 of 3.','C and D are asked; C has the later write.','Chat 1 is now on E, B and C; D may drop it.'][i];s+=T(2,y+128,st,{fs:13.5,w:600});el.innerHTML=DBW.svg(W,y+138,s,st)};
  RD.anim({card:'ns-fig-ring',ctl:'ns-ctl-ring',n:5,ms:5600,label:'Which machines hold chat 1',list:'ns-sx-ring',draw:ring});RD.onResize(()=>ring(ri));
  // section 2: pages of six layouts, one square each
  const P=[['Index on chat_id',4,173],['Index on chat, time, id',5,17],['Table sorted by CLUSTER',5,2],['Sorted, then 20,000 new messages',0,54],['Index with INCLUDE',5,0],['One JSONB list per chat',3,7]];let pi=0;
  const pages=i=>{pi=i;const el=$('ns-pages'),W=RD.width(el),[name,a,b]=P[i],n=a+b,g=3,cols=Math.floor((W-4)/17),c=(W-4)/cols-g;let s=T(1,15,name,{fs:14,w:700})+T(W-2,15,n+' pages',{a:'end',fs:16,w:750});
    for(let k=0;k<n;k++)s+='<rect x="'+r1(2+(k%cols)*(c+g))+'" y="'+r1(28+Math.floor(k/cols)*(c+g))+'" width="'+r1(c)+'" height="'+r1(c)+'" rx="3" fill="'+(k<a?'var(--c4)':'var(--c1)')+'"/>';
    const h=28+Math.ceil(177/cols)*(c+g)+8;s+=T(2,h+10,i===3?'blue: pages of the index and of the table':'purple: index ('+a+'), blue: '+(i===5?'table and list':'table')+' ('+b+')',{fs:12.5,fill:'var(--mute)'});el.innerHTML=DBW.svg(W,h+18,s,name+': '+n+' pages')};
  RD.anim({card:'ns-fig-pages',ctl:'ns-ctl-pages',n:6,ms:4200,label:'Pages read in six layouts',list:'ns-sx-pages',draw:pages});RD.onResize(()=>pages(pi));
  // section 6: the program dies between two writes
  let ki=0;const kill=i=>{ki=i;const el=$('ns-kill'),W=RD.width(el),cw=Math.min(62,(W-14-6*5)/6),nine=i>0;let s='',y=0;
    const row=(name,ids,miss)=>{s+=T(1,y+13,name,{fs:13.5,w:700});y+=20;const n=ids.length+(miss?1:0);s+=frame(2,y,n*(cw+5)+7,H+12,false);let j=0;if(miss)s+=cell(7,y+6,cw,9,{miss:true}),j=1;ids.forEach(m=>{s+=cell(7+j*(cw+5),y+6,cw,m,{hit:m===9});j++});y+=H+26};
    row('messages_by_chat, partition chat 1',nine?[9,6,4,2,1]:[6,4,2,1]);row('messages_by_chat, partition chat 2',[3]);row('messages_by_user, partition Emma',[6,4,3,2,1],i===3);
    const st=['The program is about to write message 9.','First INSERT: answered.','Killed. The second INSERT is never sent.','Two tables, two answers, no error.'][i];s+=T(1,y+8,st,{fs:13.5,w:i>1?700:450,fill:i>1?'var(--bad)':'var(--ink)'});el.innerHTML=DBW.svg(W,y+18,s,st)};
  RD.anim({card:'ns-fig-kill',ctl:'ns-ctl-kill',n:4,ms:4600,label:'Killed between two writes',list:'ns-sx-kill',draw:kill});RD.onResize(()=>kill(ki));
})();
