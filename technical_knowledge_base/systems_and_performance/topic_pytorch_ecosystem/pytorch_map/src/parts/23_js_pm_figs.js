// The map's own drawing: one training step as three lines over the same five floors (steps, 2D), and the strip of the course's parts. Text helpers come from the course's shared drawings (PTW).
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,O='var(--c2)',M='var(--mute)',L='var(--line)',C='var(--card)';
  const strip=$('pm-strip');if(strip)strip.innerHTML=PTW.strip({lesson:25});const pl=$('pm-place');if(pl)pl.textContent=PTW.place(25);
  const FL=['Your line \u00b7 lessons 4, 5','The dispatcher: operator calls \u00b7 lesson 9','The record \u00b7 lessons 3, 10','The kernels, on the card \u00b7 lessons 9, 11','The bytes: MB on the card \u00b7 lessons 8, 13'];
  const CE=[[['model(x, y)'],['backward()'],['opt.step()']],[['137 calls'],['290 calls'],['not counted']],[['is written'],['is read from','its end'],['off']],[['in the queue,','then at work'],['in the queue,','then at work'],['in the queue,','then at work']],[['73.1 at the','end'],['109.2 at most,','then 51.0'],['63.7 at most']]];
  // hot: the cells (column, floor) that the step is about; upto: the cells already passed
  const all=c=>[0,1,2,3,4].map(f=>[c,f]);
  const ST=[
    {hot:[[0,0]],say:'Python runs your forward, one operation after the other.'},
    {hot:[[0,1]],say:'Each operation looks up its kernel in the table.'},
    {hot:[[0,2]],say:'Autograd notes what was done, and keeps what the way back needs.'},
    {hot:[[0,3]],say:'Python hands the work over and goes on. The card works through the queue.'},
    {hot:[[0,4]],say:'Results, and what is kept for the way back: from 38.3 to 73.1 MB.'},
    {hot:all(1),say:'The same floors on the way back. The slopes go into .grad.'},
    {hot:all(2),say:'The optimiser moves the parameters. Nothing is recorded.'},
    {hot:[[2,4]],clear:1,say:'zero_grad() lets the slopes go: 38.3 MB, as before the step.'},
    {hot:[[0,3],[1,3],[2,3]],clear:1,say:'print(loss) needs a number: Python waits until the queue is done.'}];
  const wrap=(s,n)=>{const o=[''];s.split(' ').forEach(w=>{const l=o[o.length-1];if(l&&(l+' '+w).length>n)o.push(w);else o[o.length-1]=l?l+' '+w:w});return o};
  function draw(i){const el=$('pm-fig');if(!el)return;const W=Math.max(280,Math.floor(RD.width(el))),q=ST[i],g=8,cw=(W-2*g)/3,ch=42;let s='',y=0;
    const seen=(c,f)=>i>=8||(c===0?(i>=5||f<=i):c===1?i>=5:i>=6),hot=(c,f)=>q.hot.some(h=>h[0]===c&&h[1]===f);
    FL.forEach((name,f)=>{s+=T(1,y+12,name,{fs:12.5,fill:M,w:600});y+=18;
      CE[f].forEach((t,c)=>{const x=c*(cw+g),h=hot(c,f),on=seen(c,f);if(c===2&&f===4&&q.clear)t=['cleared: 38.3'];
        s+='<rect x="'+(x+1.2)+'" y="'+(y+1)+'" width="'+(cw-2.4)+'" height="'+(ch-2)+'" rx="7" fill="'+(h?'color-mix(in srgb,var(--c2) 20%,var(--card))':on?'var(--soft)':C)+'" stroke="'+(h?O:L)+'" stroke-width="'+(h?2.4:1.2)+'"'+(on?'':' stroke-dasharray="4 4"')+'/>';
        t.forEach((v,k)=>{s+=T(x+cw/2,y+(t.length>1?18+k*15:26),v,{fs:12.5,a:'middle',fill:on||h?undefined:M,w:h?650:undefined})})});
      y+=ch+7});
    const say=wrap(q.say,Math.floor(W/7.3));y+=8;for(let k=0;k<3;k++)if(say[k])s+=T(1,y+8+k*17,say[k],{fs:13.5});y+=50;
    el.innerHTML=PTW.svg(W,y,s,'Step '+(i+1)+' of 9. '+q.say+' Three columns, model(x, y), backward() and opt.step(), over five floors: your line; operator calls, 137 and 290; the record, written, read from its end, off; the kernels in the queue of the card; memory, 73.1 MB after forward, 109.2 at most on the way back, 63.7 at most in the update, 38.3 after clearing.')}
  if($('pm-ctl')){const A=RD.anim({card:'pm-card',ctl:'pm-ctl',n:ST.length,draw,ms:4600,label:'Station of the step',list:'sx-pm'});RD.onResize(()=>A.redraw())}
})();
