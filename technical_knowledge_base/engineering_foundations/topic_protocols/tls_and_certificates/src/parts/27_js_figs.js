// ---- Reading: static annotated figures (the key schedule; revocation, termination and inspection moved to lesson 7 on 2026-12-26; the hero, the resumption comparison and the chain became 3D stages on 2026-11-07) ----
// Every figure is drawn at its container's measured width and redrawn on resize; text stays short labels (captions are HTML).
window.TLF=(function(){
  const esc=RD.esc;
  const CW=6.2; // approximate width of one character at 11 px
  const wrap=(s,px,fs)=>{const cw=CW*(fs||11)/11,max=Math.max(4,Math.floor(px/cw)),out=[];let line='';
    String(s).split(' ').forEach(w=>{if(!line)line=w;else if((line+' '+w).length<=max)line+=' '+w;else{out.push(line);line=w}});if(line)out.push(line);return out};
  const text=(x,y,s,o)=>{o=o||{};return '<text x="'+x+'" y="'+y+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' font-size="'+(o.fs||11)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.w?' font-weight="'+o.w+'"':'')+(o.it?' font-style="italic"':'')+'>'+esc(s)+'</text>'};
  // several lines centred or anchored at x, first baseline y; returns [svg, height]
  const lines=(x,y,arr,o)=>{o=o||{};const lh=o.lh||13;return [arr.map((s,i)=>text(x,y+i*lh,s,o)).join(''),arr.length*lh]};
  const rect=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(1,w).toFixed(1)+'" height="'+h.toFixed(1)+'" rx="'+(o.rx==null?6:o.rx)+'" fill="'+(o.fill||'var(--soft)')+'" stroke="'+(o.stroke||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const defs=id=>'<defs>'+[['k','var(--mute)'],['b','var(--acc)'],['r','var(--bad)'],['g','var(--good)']].map(m=>'<marker id="'+id+'-'+m[0]+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="'+m[1]+'"/></marker>').join('')+'</defs>';
  const COL={k:'var(--mute)',b:'var(--acc)',r:'var(--bad)',g:'var(--good)'};
  const line=(x1,y1,x2,y2,id,c,o)=>{o=o||{};c=c||'k';return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" stroke="'+COL[c]+'" stroke-width="'+(o.sw||1.6)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.noarrow?'':' marker-end="url(#'+id+'-'+c+')"')+'/>'};
  // register a figure: draw(W) returns [svgBody, height]
  function fig(elId,label,draw){
    const el=document.getElementById(elId);if(!el)return;
    const go=()=>{const W=Math.max(280,Math.min(880,RD.width(el)));const r=draw(W);el.innerHTML=RD.svg(W,Math.ceil(r[1]),r[0],label)};
    go();RD.onRender(go,"t-adv");RD.onResize(go,"t-adv");
  }
  return {wrap,text,lines,rect,defs,line,fig,CW};
})();

(function(){
  const F=TLF,D=window.D,fmt=n=>Number(n).toLocaleString('en-US');

  // ---- key schedule, simplified ----
  F.fig('tl-ks','Key derivation: the shared secret, an optional PSK and the transcript hash go into HKDF, which yields the keys',W=>{
    const id='tlk',m=2;let s=F.defs(id);
    const ins=[['shared secret','from the key exchange'],['transcript hash','the messages so far'],['PSK','only when resuming']];
    const n=3,g=8,iw=(W-2*m-(n-1)*g)/n,ih=W<520?58:44;
    ins.forEach((t,i)=>{const x=m+i*(iw+g);s+=F.rect(x,4,iw,ih,{fill:i===0?'var(--acc2)':'var(--soft)',stroke:i===0?'var(--acc)':'var(--line)',dash:i===2?'4 3':''});
      s+=F.text(x+iw/2,21,t[0],{a:'middle',w:600,fs:11});s+=F.lines(x+iw/2,36,F.wrap(t[1],iw-8).slice(0,2),{a:'middle',fs:11,fill:'var(--mute)'})[0];
      s+=F.line(x+iw/2,ih+4,W/2+(i-1)*Math.min(30,iw/4),ih+30,id,i===0?'b':'k',{dash:i===2?'4 3':''})});
    const hy=ih+32,hw=Math.min(240,W-2*m);
    s+=F.rect(W/2-hw/2,hy,hw,30,{fill:'var(--acc)',stroke:'var(--acc)'})+F.text(W/2,hy+19,'HKDF (extract, then expand)',{a:'middle',w:600,fs:11,fill:'var(--bg)'});
    const outs=[['client handshake key','encrypts the client Finished'],['server handshake key','encrypts the Certificate to Finished'],['Finished keys','MAC over the transcript'],['client application key','the request'],['server application key','the streamed tokens'],['resumption secret','becomes the next ticket']];
    const cols=W<520?2:3,ow=(W-2*m-(cols-1)*g)/cols,oh=W<520?58:44,by=hy+48;
    s+='<line x1="'+(W/2)+'" y1="'+(hy+30)+'" x2="'+(W/2)+'" y2="'+(by-8)+'" stroke="var(--acc)" stroke-width="1.6"/>';
    const xs=[];for(let c=0;c<cols;c++)xs.push(m+c*(ow+g)+ow/2);
    s+='<line x1="'+xs[0]+'" y1="'+(by-8)+'" x2="'+xs[cols-1]+'" y2="'+(by-8)+'" stroke="var(--acc)" stroke-width="1.6"/>';
    outs.forEach((t,i)=>{const r=Math.floor(i/cols),c=i%cols,x=m+c*(ow+g),y=by+r*(oh+g);
      if(r===0)s+=F.line(xs[c],by-8,xs[c],y-1,id,'b');
      s+=F.rect(x,y,ow,oh,{fill:i===5?'var(--soft)':'var(--acc2)',stroke:i===5?'var(--line)':'var(--acc)'});
      s+=F.text(x+ow/2,y+18,F.wrap(t[0],ow-6)[0],{a:'middle',w:600,fs:11});s+=F.lines(x+ow/2,y+33,F.wrap(t[1],ow-8).slice(0,2),{a:'middle',fs:11,fill:'var(--mute)'})[0]});
    const rows=Math.ceil(outs.length/cols);
    return [s,by+rows*(oh+g)];
  });
})();
