// ---- Reading: static annotated figures (user namespace, runtimes, GPUs) ----
// 2026-11-07: the hero, nsproxy, cgroup rule, three gates, sandboxes and overlay stepper became 3D stages (30a to 30f).
// Every figure is drawn at its container's measured width and redrawn on resize; nothing moves.
// Labels are short; the explaining sentences are in the HTML beside each figure.
(function(){
  const D=window.CT_DATA,E=RD.esc,$=id=>document.getElementById(id);
  const T=(x,y,s,o)=>RD.t(Math.round(x),Math.round(y),E(s),o||{});
  function wrap(s,w,fs){const n=Math.max(5,Math.floor(w/((fs||11)*0.57)));const out=[];let cur='';
    String(s).split(' ').forEach(t=>{if(cur&&(cur+' '+t).length>n){out.push(cur);cur=t}else cur=cur?cur+' '+t:t});if(cur)out.push(cur);return out}
  // wrapped lines; returns {s, h}
  function para(x,y,s,w,o){o=o||{};const fs=o.fs||11,lh=o.lh||Math.round(fs*1.34),L=wrap(s,w,fs);
    return {s:L.map((l,i)=>T(x,y+i*lh,l,o)).join(''),h:L.length*lh,n:L.length}}
  const rect=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+Math.round(x)+'" y="'+Math.round(y)+'" width="'+Math.max(1,Math.round(w))+'" height="'+Math.max(1,Math.round(h))+'" rx="'+(o.rx==null?6:o.rx)+'" fill="'+(o.fill||'var(--soft)')+'" stroke="'+(o.stroke||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.op?' opacity="'+o.op+'"':'')+'/>'};
  const defs=id=>'<defs><marker id="'+id+'" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L8,4 L0,8 z" fill="var(--mute)"/></marker></defs>';
  const arrow=(x1,y1,x2,y2,id,o)=>{o=o||{};return '<line x1="'+Math.round(x1)+'" y1="'+Math.round(y1)+'" x2="'+Math.round(x2)+'" y2="'+Math.round(y2)+'" stroke="'+(o.stroke||'var(--mute)')+'" stroke-width="'+(o.sw||1.3)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+' marker-end="url(#'+id+')"/>'};
  // a box with a bold head and wrapped body; returns {s, h}
  function card(x,y,w,head,body,o){o=o||{};const pad=7;let s='',yy=y+pad+11;
    const hd=head?para(x+pad,yy,head,w-2*pad,{w:700,fs:o.hfs||11.5,fill:o.hfill||'var(--ink)'}):{s:'',h:0};yy+=hd.h;
    const bd=body?para(x+pad,yy+(head?1:0),body,w-2*pad,{fill:o.bfill||'var(--mute)'}):{s:'',h:0};
    const h=Math.max(o.minh||0,pad*2+hd.h+bd.h-3+(head&&body?1:0));
    s+=rect(x,y,w,h,o)+hd.s+bd.s;return {s,h}}
  const draw=(id,f)=>{const el=$(id);if(!el)return;const go=()=>{try{f(el)}catch(e){el.textContent='figure error: '+e.message}};go();RD.onRender(go,'t-adv');RD.onResize(go,'t-adv')};

  // ---- Section 6: one user namespace, two numberings (measured as UID 1000) ----
  draw('ct-uid',el=>{
    const W=Math.min(RD.width(el),760),mid=W<460?66:110,cw=(W-mid)/2;let s=defs('ct-ah-u'),y=0;
    const h1=para(cw/2,14,'inside the user namespace',cw,{a:'middle',w:700});s+=h1.s+T(cw+mid+cw/2,14,'on the host',{a:'middle',w:700});y=h1.h+10;
    const rows=[['the process','uid 0 (root), CapEff: all 41 capabilities','uid 1000, CapEff: none','uid_map 0 1000 1',true],
      ['a file it creates','owner 0','owner 1000','mapped',true],
      ['/etc/shadow','owner 65534 (unmapped, shown as nobody): cat says Permission denied','owner 0, the real root','not mapped',false],
      ['the host\'s hostname','hostname x: must be root','belongs to the host\'s user namespace','not its own',false],
      ['its own new UTS and mount namespaces','hostname set, tmpfs mounted','invisible to the host','owned by it',true]];
    rows.forEach(r=>{const a=card(0,y,cw,r[0],r[1],{fill:r[4]?'var(--acc2)':'var(--bg)',stroke:r[4]?'var(--acc)':'var(--line)'}),b=card(cw+mid,y,cw,null,r[2],{fill:'var(--bg)',bfill:'var(--ink)'});
      const h=Math.max(a.h,b.h);s+=card(0,y,cw,r[0],r[1],{fill:r[4]?'var(--acc2)':'var(--bg)',stroke:r[4]?'var(--acc)':'var(--line)',minh:h}).s+card(cw+mid,y,cw,null,r[2],{fill:'var(--bg)',bfill:'var(--ink)',minh:h}).s;
      const yy=y+h/2,ml=para(cw+mid/2,0,r[3],mid-6,{a:'middle',fill:'var(--mute)'});s+=arrow(cw+4,yy,cw+mid-4,yy,'ct-ah-u',{dash:r[4]?'':'3 3'})+'<g transform="translate(0,'+Math.round(yy-6-ml.h+11)+')">'+ml.s+'</g>';
      y+=h+6});
    el.innerHTML=RD.svg(W,Math.ceil(y),s,'Root inside a user namespace maps to UID 1000 on the host; it has every capability only over its own namespaces');
  });

})();
