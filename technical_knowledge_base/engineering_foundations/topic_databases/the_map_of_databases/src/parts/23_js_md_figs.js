// The map's own drawing: one charge on its way through the server (steps, 2D), and the strip of the course's parts. Text helpers come from the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD)return;const $=id=>document.getElementById(id),T=DBW.text,O='var(--c2)',M='var(--mute)',L='var(--line)',S='var(--soft)',C='var(--card)';
  const strip=$('md-strip');if(strip)strip.innerHTML=DBW.strip({lesson:18});const pl=$('md-place');if(pl)pl.textContent=DBW.place(18);
  // what stands where after each step. mem, file, stb: the versions of Karim's row ('x' in front: old); mark: another transaction must wait; note: the log's notes in memory; disk: the log's notes on the disk
  const ST=[
    {say:'The program waits. The planner chooses: use the index on user_id.',mem:[],note:[],disk:[],file:['90'],stb:['90'],hot:['plan']},
    {say:'The index names the page. The page is fetched into memory.',mem:['90'],note:[],disk:[],file:['90'],stb:['90'],hot:['mem']},
    {say:'The row is marked. Whoever else wants to change it must wait.',mem:['90'],mark:1,note:[],disk:[],file:['90'],stb:['90'],hot:['mem']},
    {say:'The new version and the note about it are made, both in memory.',mem:['x90','58'],mark:1,note:['Karim: 58'],disk:[],file:['90'],stb:['90'],hot:['mem','note']},
    {say:'COMMIT: the notes go to the disk. The program still waits.',mem:['x90','58'],mark:1,note:[],disk:['Karim: 58','commit'],file:['90'],stb:['90'],hot:['disk']},
    {say:'The program gets its answer: saved. The lock is free.',mem:['x90','58'],note:[],disk:['Karim: 58','commit'],file:['90'],stb:['90'],hot:['plan'],ok:1},
    {say:'The standby has received the log and repeated it.',mem:['x90','58'],note:[],disk:['Karim: 58','commit'],file:['90'],stb:['x90','58'],hot:['stb'],ok:1},
    {say:'A checkpoint writes the page to the file of the table.',mem:['x90','58'],note:[],disk:['Karim: 58','commit'],file:['x90','58'],stb:['x90','58'],hot:['file'],ok:1},
    {say:'The old version is removed. The file follows at a later checkpoint.',mem:['58'],note:[],disk:['Karim: 58','commit'],file:['x90','58'],stb:['x90','58'],hot:['mem'],ok:1}];
  const wrap=(s,n)=>{const o=[''];s.split(' ').forEach(w=>{const l=o[o.length-1];if(l&&(l+' '+w).length>n)o.push(w);else o[o.length-1]=l?l+' '+w:w});return o};
  function draw(i){const el=$('md-wfig');if(!el)return;const W=Math.max(280,Math.floor(RD.width(el))),q=ST[i],g=10,cw=(W-g)/2;let s='',y=0;
    const box=(x,y,w,h,t,on)=>'<rect x="'+(x+1)+'" y="'+(y+1)+'" width="'+(w-2)+'" height="'+(h-2)+'" rx="8" fill="'+C+'" stroke="'+(on?O:L)+'" stroke-width="'+(on?2.4:1.3)+'"/>'+T(x+10,y+19,t,{fs:12.5,fill:M});
    const rows=(x,y,w,a,on,mark)=>a.length?a.map((v,k)=>{const old=v[0]==='x',t='Karim: '+v.replace('x',''),yy=y+k*24,tw=DBW.textWidth(t,13.5);return '<rect x="'+(x+10)+'" y="'+yy+'" width="'+(w-20)+'" height="21" rx="5" fill="'+(on&&k===a.length-1?'color-mix(in srgb,var(--c2) 22%,var(--card))':S)+'"/>'+T(x+17,yy+15,t,{fs:13.5,fill:old?M:undefined,w:old?undefined:650})+(old?'<path d="M'+(x+15)+' '+(yy+10.5)+'H'+(x+20+tw)+'" stroke="'+M+'" stroke-width="1.5"/>':'')+(mark&&k===0?T(x+w-16,yy+15,'marked',{a:'end',fs:12,fill:O,w:650}):'')}).join(''):T(x+17,y+15,'not here yet',{fs:12.5,fill:M});
    const notes=(x,y,w,a,on)=>a.length?a.map((v,k)=>'<rect x="'+(x+10)+'" y="'+(y+k*24)+'" width="'+(w-20)+'" height="21" rx="2" fill="'+(on?'color-mix(in srgb,var(--c2) 22%,var(--card))':S)+'" stroke="'+L+'"/>'+T(x+17,y+15+k*24,v,{fs:13,w:600})).join(''):T(x+17,y+15,'no new note',{fs:12.5,fill:M});
    const on=k=>q.hot.includes(k),say=wrap(q.say,Math.floor(W/7.1));
    s+=box(0,y,W,34,'',on('plan'))+T(11,y+22,q.ok?'The program: answered, "saved"':'The program: waits',{fs:13.5,w:650});y+=46;
    s+=T(2,y+10,'In the server\u2019s memory',{fs:13,w:650});y+=17;s+=box(0,y,cw,82,'page of credits',on('mem'))+rows(0,y+27,cw,q.mem,on('mem')&&i!==2,q.mark)+box(cw+g,y,cw,82,'end of the log',on('note'))+notes(cw+g,y+27,cw,q.note,on('note'));y+=95;
    s+=T(2,y+10,'On the disk',{fs:13,w:650});y+=17;s+=box(0,y,cw,82,'file of credits',on('file'))+rows(0,y+27,cw,q.file,on('file'))+box(cw+g,y,cw,82,'file of the log',on('disk'))+notes(cw+g,y+27,cw,q.disk,on('disk'));y+=95;
    s+=T(2,y+10,'On the standby',{fs:13,w:650});y+=17;s+=box(0,y,W,82,'page of credits, in its memory',on('stb'))+rows(0,y+27,W,q.stb,on('stb'));y+=96;
    for(let k=0;k<3;k++)if(say[k])s+=T(2,y+8+k*17,say[k],{fs:13.5});y+=48;
    el.innerHTML=DBW.svg(W,y,s,'Step '+(i+1)+' of 9. '+q.say+' In memory: '+(q.mem.map(v=>v.replace('x','old ')).join(', ')||'nothing')+'. In the file of the table: '+q.file.map(v=>v.replace('x','old ')).join(', ')+'. Log on the disk: '+(q.disk.join(', ')||'no new note')+'. Standby: '+q.stb.map(v=>v.replace('x','old ')).join(', ')+'.')}
  if($('md-wctl')){const A=RD.anim({card:'md-wcard',ctl:'md-wctl',n:ST.length,draw,ms:4600,label:'Step of the charge',list:'sx-md'});RD.onResize(()=>A.redraw())}
})();
