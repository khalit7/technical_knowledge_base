// The figures of lesson 4, 2D, from 50_js_pi_data.js (PID, measured) and the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD||!window.PID)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.PID,n=DBW.num,B='var(--c1)',O='var(--c2)',M='var(--mute)',S='var(--soft)',L='var(--line)',r1=x=>Math.round(x*10)/10;
  $('pi-strip').innerHTML=DBW.strip({lesson:4});$('pi-place').textContent=DBW.place(4);
  const stat=[],rect=(x,y,w,h,f,s,o)=>'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+((o&&o.rx)||0)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+((o&&o.sw)||1)+'"'+(o&&o.op?' opacity="'+o.op+'"':'')+'/>',
    line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  // 1 the page to scale: eight lines of 1,024 bytes
  fig('pi-pgf',W=>{let y0=30;const lh=30,g=5,X=b=>(b%1024)/1024*W;let s='';
    const seg=(a,b,f,st,o)=>{let q='';while(a<b){const l=Math.floor(a/1024),e=Math.min(b,(l+1)*1024),x=X(a);q+=rect(x,y0+l*(lh+g),(e-a)/1024*W,lh,f,st,o);a=e}return q};
    let kx=0,ky=0;[['header',M],['pointers','var(--c5)'],['free space','var(--card)'],['rows','var(--dim)'],['our chat',B]].forEach(([t,c])=>{const w=DBW.textWidth(t,12)+26;if(kx+w-8>W){kx=0;ky+=18}s+=rect(kx+.5,ky+4.5,11,11,c,M,{rx:2})+T(kx+16,ky+14,t,{fs:12});kx+=w});y0+=ky;
    s+=seg(0,8192,'var(--card)',L);D.page.items.forEach(([lp,o,len])=>{s+=seg(o,o+len,lp===50||lp===51?B:'var(--dim)','var(--card)')});s+=seg(24,D.page.lower,'var(--c5)','none')+seg(0,24,M,'none');
    [50,51].forEach(lp=>{const o=24+4*(lp-1);s+=seg(o,o+4,B,'none')});const y=o=>y0+Math.floor(o/1024)*(lh+g)+20;
    s+=T(X(2048)+(W<500?2:7),y(2048),'50',{fs:12,w:700,fill:'var(--card)'});const i2=D.page.items.find(i=>i[0]===51);s+=T(X(i2[1])+7,y(i2[1]),'51',{fs:12,w:700,fill:'var(--card)'});
    return DBW.svg(W,y0+8*(lh+g)+2,s,'Page 78,044 to scale: a header of 24 bytes, 63 line pointers, 132 free bytes, 63 rows; rows 50 and 51 belong to chat 500,025')});
  // 2 the table's pages, all against nine
  stat.push(()=>{DBW.draw($('pi-scf1'),'pages',{total:D.table,read:'all',max:300,label:'Without help'});DBW.draw($('pi-scf2'),'pages',{total:D.table,read:D.chat,max:300,label:'The pages that hold the 24 messages'})});
  // 3 eight messages and their index
  fig('pi-ixf',W=>{const m=[[1,1],[2,1],[3,2],[4,1],[5,3],[6,1],[7,4],[8,4]],ix=[[1,[1,2,4,6]],[2,[3]],[3,[5]],[4,[7,8]]],rh=28,y0=30,lw=Math.min(150,W*.36),rw=Math.min(190,W*.44),rx=W-rw-1;let s=T(1,16,'index on chat_id',{fs:13,w:700})+T(rx,16,'table messages',{fs:13,w:700});
    ix.forEach(([k,l],i)=>{const y=y0+14+i*52,on=k===1;s+=rect(1,y,lw,34,on?'color-mix(in srgb,var(--c1) 18%,var(--card))':S,on?B:L,{rx:6,sw:on?2:1})+T(11,y+22,'chat '+k,{fs:13,w:600})+T(lw-9,y+22,l.join(', '),{fs:13,a:'end',fill:M});l.forEach(r=>{s+=line(lw+3,y+17,rx-3,y0+(r-1)*rh+12,on?B:'var(--dim)',on?2:1.2)})});
    m.forEach(([id,c],i)=>{const y=y0+i*rh,on=c===1;s+=rect(rx,y,rw,24,on?'color-mix(in srgb,var(--c1) 18%,var(--card))':S,on?B:L,{rx:4,sw:on?2:1})+T(rx+8,y+16,'line '+id,{fs:12.5})+T(rx+rw-8,y+16,'chat '+c,{fs:12.5,a:'end',fill:on?'var(--ink)':M})});
    return DBW.svg(W,y0+8*rh+4,s,'The index entry of chat 1 points to lines 1, 2, 4 and 6 of the table')});
  // 4 the walk
  if($('pi-btk')){const lv=['root','inner page','leaf','table page'],cnt=['1 page','97 pages','27,323 pages','158,069 pages'];RD.anim({card:'pi-bt',ctl:'pi-btk',list:'sx-pibt',n:5,ms:5200,label:'The walk through the B-tree',draw:i=>{const el=$('pi-btf'),W=RD.width(el),rh=92;let s='';
      const rows=D.walk.map((p,l)=>l<2?{no:p.page,k:p.around.map(a=>n(a[0])),on:2,ent:p.entries+' entries'}:{no:p.page,k:['4,937,571','4,937,572','4,937,573','4,937,574','4,937,575'],on:2,ent:p.entries+' entries'}).concat([{no:78044,k:['line 48','line 49','line 50','line 51','line 52'],on:2,ent:'63 rows'}]);
      rows.forEach((r,l)=>{const y=6+l*rh,act=i===l+1,seen=i>=l+1,cw=(W-8)/5;
        s+=rect(1,y,W-2,64,act?'color-mix(in srgb,var(--c1) 10%,var(--card))':'var(--card)',act?B:L,{rx:8,sw:act?2.2:1});const head=lv[l]+(seen||l===0?' '+n(r.no):'');
        s+=T(10,y+19,head,{fs:13,w:700,fill:seen||i===0?'var(--ink)':M})+T(W-10,y+19,seen?r.ent:'one of '+cnt[l],{fs:12,a:'end',fill:M});
        if(seen)r.k.forEach((k,j)=>{const on=j===r.on;s+=rect(5+j*cw,y+29,cw-3,27,on?B:S,on?B:L,{rx:4})+T(5+j*cw+(cw-3)/2,y+47,k,{a:'middle',fs:cw<70?10.5:12,w:on?700:400,fill:on?'var(--card)':'var(--ink)'})});
        else s+=T(10,y+47,i===0?(l===3?'the rows themselves':cnt[l]+(l===2?', all 10 million ids in order':'')):'not read yet',{fs:12.5,fill:M});
        if(l<3){const x=5+2*cw+(cw-3)/2,on=i>l+1;s+=line(x,y+(seen?57:65),x,y+rh-3,on?B:'var(--dim)',on?2.4:1.4)+'<path d="M'+r1(x-5)+' '+(y+rh-8)+' L'+r1(x+5)+' '+(y+rh-8)+' L'+r1(x)+' '+(y+rh-1)+' Z" fill="'+(on?B:'var(--dim)')+'"/>'}});
      const y=6+4*rh-10;s+=T(1,y+4,'pages read so far: '+i,{fs:13,w:700});
      el.innerHTML=DBW.svg(W,y+12,s,'B-tree on id, step '+(i+1)+' of 5: '+i+' pages read')}})}
  // 5 three ways to lie
  fig('pi-clf',W=>{const sets=[['in random order: 24 table pages',Array(24).fill(1)],['as they arrived: 9 table pages',Object.values(D.perPage.reduce((o,p)=>(o[p]=(o[p]||0)+1,o),{}))],['sorted by chat: 2 table pages',D.sorted]];let y=4,s='';
    const c=30,g=5,per=Math.max(6,Math.floor((W+g)/(c+g)));
    sets.forEach(([t,a],q)=>{s+=T(1,y+12,t,{fs:13,w:700});y+=20;a.forEach((k,i)=>{const x=1+(i%per)*(c+g),yy=y+Math.floor(i/per)*(c+g);s+=rect(x,yy,c,c,B,'none',{rx:4});const co=k>4?(k>12?5:4):Math.ceil(Math.sqrt(k)),ro=Math.ceil(k/co);for(let j=0;j<k;j++)s+='<circle cx="'+r1(x+c*((j%co)+.5)/co)+'" cy="'+r1(yy+c*(Math.floor(j/co)+.5)/ro)+'" r="'+(k>12?2:2.5)+'" fill="var(--card)"/>'});y+=Math.ceil(a.length/per)*(c+g)+12});
    return DBW.svg(W,y,s,'24 messages on 24 pages in random order, on 9 as they arrived, on 2 sorted by chat')});
  // 6 rows kept against pages
  fig('pi-nof',W=>{const H=250,x0=46,x1=W-12,y0=22,yb=H-44,X=v=>x0+v/7e6*(x1-x0),Y=v=>yb-v/170000*(yb-y0);let s=T(1,12,'pages read',{fs:12,fill:M});
    [0,50000,100000,150000].forEach(v=>{s+=line(x0,Y(v),x1,Y(v),L)+T(x0-6,Y(v)+4,v?v/1000+'k':'0',{a:'end',fs:12,fill:M})});[0,2e6,4e6,6e6].forEach(v=>{s+=T(X(v),yb+17,v/1e5+'%',{a:'middle',fs:12,fill:M})});s+=T((x0+x1)/2,H-8,'share of the rows kept',{a:'middle',fs:12,fill:M});
    s+=line(x0,Y(D.table),x1,Y(D.table),'var(--ink)',1.6,true);
    [[D.tokens.filter(r=>r[0]<7e6),O],[D.sent.filter(r=>r[0]<7e6),B]].forEach(([a,c])=>{s+='<path d="M'+r1(X(0))+' '+r1(Y(0))+' '+a.map(r=>'L'+r1(X(r[0]))+' '+r1(Y(r[1]))).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="2.2"/>'+a.filter((r,i)=>i%1===0).map(r=>'<circle cx="'+r1(X(r[0]))+'" cy="'+r1(Y(r[1]))+'" r="4" fill="'+(r[2]?c:'var(--card)')+'" stroke="'+c+'" stroke-width="2"/>').join('')});
    {const p=D.sent[1],x=X(p[0]);s+=line(x,Y(D.table)+3,x,Y(p[1])-7,B,1.6,true)}
    s+='<g class="hl">'+T(X(D.sent[1][0])+7,Y(100000),'saved',{fs:12.5,fill:B})+T(X(9e5),Y(130000),'tokens < ...',{fs:13,w:700,fill:O})+T(X(3.6e6),Y(52000),'sent_at < ...',{fs:13,w:700,fill:B})+'</g>';
    return DBW.svg(W,H,s,'Pages read through the index against the share of rows kept, for tokens and sent_at')});
  // 7 two orders, Emma
  let mode='good';const two=()=>{const el=$('pi-twf');if(!el)return;const W=RD.width(el),E=[['Emma','2 March, 09:00',1],['Emma','2 March, 09:05',2],['Lucia','3 March, 08:30',3],['Karim','3 March, 10:20',4],['Karim','3 March, 10:30',5]],good=mode==='good',o=good?[0,1,3,4,2]:[0,1,2,3,4],rh=36,readFrom=good?1:4;let s='';
      o.forEach((k,i)=>{const e=E[k],y=4+i*rh,rd=i<=readFrom,mine=e[0]==='Emma';s+=rect(1,y,W-2,30,rd?'color-mix(in srgb,'+(mine?B:O)+' 20%,var(--card))':S,rd?(mine?B:O):L,{rx:6,sw:rd?2:1});const a=e[0],b=e[1];s+=T(12,y+20,good?a:b,{fs:13,w:600})+T(W*.42,y+20,good?b:a,{fs:13})+T(W-12,y+20,'chat '+e[2],{fs:12.5,a:'end',fill:M})});
      s+=T(1,4+5*rh+14,good?'From Emma\'s last entry up: 2 read, 2 kept.':'From the newest entry up: 5 read, 2 kept.',{fs:13,w:700});el.innerHTML=DBW.svg(W,4+5*rh+22,s,good?'Sorted by user, then time: two entries read, both Emma\'s':'Sorted by time, then user: five entries read, two are Emma\'s')};
  stat.push(two);if($('pi-twm'))RD.seg($('pi-twm'),m=>{mode=m;two()});
  // 6 forty real pages and their short messages
  fig('pi-shf',W=>{const g=4,per=W<420?10:20,c=Math.min(30,(W-2-g*(per-1))/per),rows=Math.ceil(40/per);let s='';for(let i=0;i<40;i++){const k=(D.short.find(r=>r[0]===78000+i)||[0,0])[1],x=1+(i%per)*(c+g),y=2+Math.floor(i/per)*(c+g);s+=rect(x,y,c,c,k?O:S,k?'none':L,{rx:4});for(let j=0;j<k;j++)s+='<circle cx="'+r1(x+c*(j+1)/(k+1))+'" cy="'+r1(y+c/2)+'" r="3" fill="var(--card)"/>'}
    const y=2+rows*(c+g);s+=T(1,y+14,D.short.reduce((a,r)=>a+r[1],0)+' short messages on '+D.short.length+' of 40 pages',{fs:13,w:700});return DBW.svg(W,y+20,s,'40 pages of the table; '+D.short.length+' of them hold a message with fewer than 6 tokens')});
  // 7 one sorted list, two questions
  fig('pi-saf',W=>{const e=['user1778','user1779','user2778','user5','user7780','user7781','user778','user9778'],g=12,cw=(W-g-2)/2,rh=30;let s='';[["LIKE 'user778@%'",x=>x==='user778',B],["LIKE '%778@...'",x=>x.endsWith('778'),O]].forEach(([t,f,c],q)=>{const x=1+q*(cw+g);s+=T(x,14,t,{fs:13,w:700});e.forEach((u,i)=>{const on=f(u),y=24+i*rh;s+=rect(x,y,cw,25,on?'color-mix(in srgb,'+c+' 22%,var(--card))':S,on?c:L,{rx:4,sw:on?2:1})+T(x+8,y+17,u+'@...',{fs:12.5,w:on?700:400})})});
    return DBW.svg(W,24+8*rh,s,'Eight sorted emails: the one that starts with user778@ is in one place, the four that end in 778 are scattered')});
  // 9 pages changed by 1,000 messages, by part
  fig('pi-cof',W=>{const cl={table:M,id:B,'other two':M},rh=34,x0=74,mx=Math.max(...D.cost.map(r=>r[1])),bw=W-x0-46;let s='';D.cost.forEach(([nm,v],i)=>{const y=4+i*rh,w=v/mx*bw;s+=T(x0-8,y+18,nm,{a:'end',fs:13})+rect(x0,y+3,Math.max(2,w),22,cl[nm]||O,'none',{rx:2})+T(x0+w+7,y+19,n(v),{fs:13,w:700})});
    return DBW.svg(W,4+D.cost.length*rh,s,'Pages changed by 1,000 inserts, by part: '+D.cost.map(r=>r.join(' ')).join(', '))});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
  // the lesson's own section menu (21_js_rd_common.js marks the Advanced one, #rd-nav)
  const nav=$('pi-nav');if(nav&&'IntersectionObserver' in window){const map={};nav.querySelectorAll('a').forEach(a=>map[a.getAttribute('href').slice(1)]=a);const io=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){Object.values(map).forEach(a=>a.classList.remove('cur'));const a=map[en.target.id];a.classList.add('cur');nav.scrollLeft=Math.max(0,a.offsetLeft-40)}}),{rootMargin:'-45% 0px -50% 0px'});Object.keys(map).forEach(id=>{const e=$(id);if(e)io.observe(e)})}
})();
