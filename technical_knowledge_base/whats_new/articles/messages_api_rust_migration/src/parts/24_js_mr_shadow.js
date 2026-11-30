// Section 3: one shadowed request through both versions, six steps (step list sx-shadow in 20_read_c.html).
// Redrawn from the article's Figures 5 and 8; the record values (piece 2 of 3, byte 17, 190 and 190 bytes) are the article's made-up example.
(function(){
  const el=document.getElementById('mr-shadow-svg');if(!el)return;
  const cap=document.getElementById('mr-shadow-cap');
  const ROWS=[{n:'Request',s:'Request',k:'req'},{n:'Accept or reject',s:'Accept',k:'in'},{n:'Resolve settings',s:'Settings',k:'in'},{n:'Build prompt',s:'Prompt',k:'prompt'},{n:'Model',s:'Model',k:'model'},{n:'Sort reply',s:'Sort',k:'out'},{n:'Stream reply',s:'Stream',k:'out'},{n:'Count usage',s:'Usage',k:'out'}];
  const EXTRA=18;  // room under the prompt row for the first-difference label
  const STEP_OF=[0,1,1,2,3,4,4,4];  // the step at which each row is compared
  const NAMES=['Serve from Python, copy to Rust','Compare the input steps','Compare the prompt piece by piece','Call the model once, replay its output','Compare the output steps','Write a record, never the text'];
  function dot(x,y,kind,cls){const c=kind==='same'?'var(--good)':kind==='diff'?'var(--bad)':'var(--mute)';return '<circle'+(cls?' class="rd-new"':'')+' cx="'+x+'" cy="'+y+'" r="6" fill="'+c+'"/>'}
  function draw(i){
    const W=RD.width(el),narrow=W<480,lw=narrow?62:118,mid=narrow?34:56,cw=(W-lw-mid)/2,rh=26,rg=8,T=26;
    const xp=lw,xr=lw+cw+mid,xm=lw+cw+mid/2;let s='';
    s+=RD.t(xp+cw/2,15,'Python (serves)',{a:'middle',fs:12.5,w:600})+RD.t(xr+cw/2,15,'Rust (shadow)',{a:'middle',fs:12.5,w:600});
    ROWS.forEach((r,j)=>{const y=T+j*(rh+rg)+(j>3?EXTRA:0),on=STEP_OF[j]<=i,op=on?1:.3;
      s+='<g opacity="'+op+'">'+RD.t(0,y+rh/2+4,narrow?r.s:r.n,{fs:12,fill:'var(--ink)'});
      if(r.k==='prompt'){const pw=(cw-8)/3;
        for(let p=0;p<3;p++){[xp,xr].forEach((x,side)=>{const bad=p===1&&i>=2;
          s+='<rect x="'+(x+p*(pw+4))+'" y="'+y+'" width="'+pw+'" height="'+rh+'" rx="5" fill="'+(side?'var(--c1)':'var(--c5)')+'" fill-opacity=".22" stroke="'+(bad?'var(--bad)':(side?'var(--c1)':'var(--c5)'))+'" stroke-width="'+(bad?2:1)+'"/>'+RD.t(x+p*(pw+4)+pw/2,y+rh/2+4,(narrow?'':'piece ')+(p+1),{a:'middle',fs:11.5})})}
      }else if(r.k==='model'){
        s+='<rect x="'+xp+'" y="'+y+'" width="'+cw+'" height="'+rh+'" rx="13" fill="var(--soft)" stroke="var(--mute)"/>'+RD.t(xp+cw/2,y+rh/2+4,'runs once',{a:'middle',fs:12,w:600});
        s+='<rect x="'+xr+'" y="'+y+'" width="'+cw+'" height="'+rh+'" rx="13" fill="none" stroke="var(--line)" stroke-dasharray="4 3"/>'+RD.t(xr+cw/2,y+rh/2+4,i>=3?'replayed':'not called',{a:'middle',fs:12,fill:'var(--mute)'});
        if(i>=3)s+='<path class="rd-new" d="M'+(xp+cw)+' '+(y+rh/2)+' H'+(xr-4)+'" stroke="var(--acc)" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#mr-ar)"/>';
      }else{
        [xp,xr].forEach((x,side)=>{s+='<rect x="'+x+'" y="'+y+'" width="'+cw+'" height="'+rh+'" rx="6" fill="'+(side?'var(--c1)':'var(--c5)')+'" fill-opacity=".18" stroke="'+(side?'var(--c1)':'var(--c5)')+'"/>'});
        let lp='',lr='';
        if(r.k==='req'){lp=narrow?'serves':'reply to customer';lr=narrow?'copy':'copy, not billed'}
        else if(j===7){lp=narrow?'billed':'limits and bill';lr=narrow?'compared':'compared only'}
        if(lp)s+=RD.t(xp+cw/2,y+rh/2+4,lp,{a:'middle',fs:11.5})+RD.t(xr+cw/2,y+rh/2+4,lr,{a:'middle',fs:11.5});
        if(r.k==='req'&&i>=0)s+='<path d="M'+(xp+cw)+' '+(y+rh/2)+' H'+(xr-4)+'" stroke="var(--mute)" stroke-width="1.5" marker-end="url(#mr-ar)"/>';
      }
      if(on&&r.k!=='req'&&r.k!=='model'){const kind=(r.k==='prompt')?'diff':'same';s+=dot(xm,y+rh/2,kind,STEP_OF[j]===i)}
      s+='</g>';
    });
    let y=T+ROWS.length*(rh+rg)+EXTRA+4;
    if(i>=2){const yy=T+3*(rh+rg);s+=RD.t(narrow?W/2:xm+cw/2,yy+rh+16,'first to differ: piece 2, byte 17',{a:'middle',fs:12,fill:'var(--bad)',w:600})}
    // the record
    const rhH=narrow?92:70;
    s+='<g opacity="'+(i>=5?1:.3)+'"'+(i===5?' class="rd-new"':'')+'><rect x="0" y="'+y+'" width="'+W+'" height="'+rhH+'" rx="10" fill="var(--soft)" stroke="'+(i>=5?'var(--ink)':'var(--line)')+'"'+(i<5?' stroke-dasharray="4 3"':'')+'/>';
    if(i>=5){const f=[['step','build prompt'],['piece','2 of 3'],['bytes','190 / 190'],['first diff','byte 17'],['text','none']];
      const per=narrow?3:5,colw=(W-20)/per;
      f.forEach((p,k)=>{const cx=10+(k%per)*colw,ry=y+18+Math.floor(k/per)*34;s+=RD.t(cx,ry,p[0],{fs:11,fill:'var(--mute)'})+RD.t(cx,ry+16,p[1],{fs:12.5,w:600,fill:k===3?'var(--bad)':'var(--ink)'})});
    }else s+=RD.t(W/2,y+rhH/2+4,'the record (written at step 6)',{a:'middle',fs:12,fill:'var(--mute)'});
    s+='</g>';
    y+=rhH+18;
    s+=RD.t(W/2,y,i>=5?(narrow?'→ grouped every 10 to 30 min → agent':'→ grouped every 10 to 30 minutes → coordinating agent'):'',{a:'middle',fs:12,fill:'var(--acc)',w:600});
    const H=y+8;
    s='<defs><marker id="mr-ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8z" fill="var(--acc)"/></marker></defs>'+s;
    el.innerHTML=RD.svg(W,H,s,'Shadowed request, step '+(i+1)+' of 6: '+NAMES[i]);
    cap.textContent='Step '+(i+1)+' of 6: '+NAMES[i]+'.';
  }
  const A=RD.anim({card:'mr-shadow',ctl:'mr-shadow-ctl',n:6,draw:draw,ms:4200,label:'Shadow step',list:'sx-shadow'});
  RD.onResize(()=>A.redraw());
})();
