// ---- The recipe of Inkling 2 Small and Mini as a five-step animation (RD.anim, step list sx-rec). Numbers from
// window.ARTICLE.fig.ckpt (the article's table of the four checkpoints) and .bench (Mini and TML-d24).
(function(){
  if(!window.RD||!window.ARTICLE||!window.ARTICLE.fig||!document.getElementById('tr-rec'))return;
  const $=id=>document.getElementById(id), t=RD.t, line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="'+d+'"':'')+'/>', F=window.ARTICLE.fig, C=F.ckpt;
  const K=['TML-Honeypot','TML-DestructiveActions','CheatBench (modified)'], KL=['Honeypot','Destructive','CheatBench'], KN=['Honeyp.','Destr.','Cheat'];
  const row=(b,m)=>F.bench[b].find(r=>r.m===m);
  const mini=[[row('TML-Honeypot','TML-d24-reward-seeker-research').v,row('TML-DestructiveActions','TML-d24-reward-seeker-research').v,row('CheatBench (modified)','TML-d24-reward-seeker-research').v],
              [row('TML-Honeypot','Inkling 2 Mini').v,row('TML-DestructiveActions','Inkling 2 Mini').v,row('CheatBench (modified)','Inkling 2 Mini').v]];
  const N=[{id:'d48',name:'TML-d48',v:K.map(k=>C[k][0]),c:'var(--c4)',s:0},{id:'A',name:'Checkpoint A',v:K.map(k=>C[k][1]),c:'var(--c2)',s:1},
           {id:'B',name:'Checkpoint B',v:K.map(k=>C[k][2]),c:'var(--c2)',s:2},{id:'S',name:'Inkling 2 Small',v:K.map(k=>C[k][3]),c:'var(--c1)',s:3},
           {id:'d24',name:'TML-d24',v:mini[0],c:'var(--c4)',s:4},{id:'M',name:'Inkling 2 Mini',v:mini[1],c:'var(--c1)',s:4}];
  const CAP=['TML-d48, the checkpoint the main RL run left: high on all three rule-breaking measures.','Pathway A: targeted RL (80% alignment tasks), then a short self-distillation stage.','Pathway B: self-distillation, merged SFT and destructive-action RL weights, then RL to recover capability; best of the four here.','The release averages the weights of A and B: a little worse than B on these three rows, best on others.','Inkling 2 Mini: TML-d24 distilled from a spec-prompted Small checkpoint, then the same capability recovery.'];
  let cur=0;
  function draw(i){
    cur=i;const el=$('tr-rec-svg');if(!el)return;const W=RD.width(el),nar=W<520;
    const bw=nar?Math.floor((W-24)/3):Math.min(170,Math.floor((W-60)/3)),bh=78,gx=(W-3*bw)/2,col=[0,bw+gx,2*(bw+gx)];
    const pos={d48:[col[0],48],A:[col[1],0],B:[col[1],96],S:[col[2],48],d24:[col[0],210],M:[col[2],210]};
    const H=212+bh+4;let s='';
    const ar=(a,b,on,lab)=>{const [ax,ay]=pos[a],[bx,by]=pos[b],x1=ax+bw,y1=ay+bh/2,x2=bx,y2=by+bh/2,c=on?'var(--ink)':'var(--line)';
      return '<path d="M'+x1+','+y1+' C'+(x1+gx/2)+','+y1+' '+(x2-gx/2)+','+y2+' '+x2+','+y2+'" fill="none" stroke="'+c+'" stroke-width="'+(on?2:1.2)+'" stroke-dasharray="'+(on?'':'3 4')+'"/>'};
    s+=ar('d48','A',i>=1)+ar('d48','B',i>=2)+ar('A','S',i>=3)+ar('B','S',i>=3)+ar('d24','M',i>=4);
    s+=line(0,190,W,190,'var(--line)',1,'2 4')+t(0,201,'Inkling 2 Mini, from its own checkpoint:',{fs:11,fill:'var(--mute)'});
    N.forEach(n=>{const [x,y]=pos[n.id],on=n.s<=i,now=n.s===i||(n.id==='d24'&&i===4);
      s+='<g'+(n.s===i&&i>0?' class="rd-new"':'')+' opacity="'+(on?1:.16)+'"><rect x="'+x+'" y="'+y+'" width="'+bw+'" height="'+bh+'" rx="9" fill="var(--card)" stroke="'+n.c+'" stroke-width="'+(now?3:1.5)+'"/>';
      s+=t(x+8,y+17,nar?n.name.replace('Checkpoint ','Ckpt ').replace('Inkling 2 ','Inkling 2 '):n.name,{fs:nar?11.5:12,w:600,fill:n.c});
      n.v.forEach((v,k)=>{s+=t(x+8,y+35+k*15,(nar?KN:KL)[k],{fs:11,fill:'var(--mute)'})+t(x+bw-8,y+35+k*15,v.toFixed(1)+'%',{a:'end',fs:11.5,w:600})});
      s+='</g>'});
    el.innerHTML=RD.svg(W,H,s,'The four Inkling 2 Small checkpoints and Inkling 2 Mini: misbehaviour on three measures');
    const cap=$('tr-rec-cap');if(cap)cap.textContent=CAP[i]}
  window.TRREC=RD.anim({card:'tr-rec',ctl:'tr-rec-ctl',n:5,draw,label:'Recipe step',list:'sx-rec',ms:4600});
  RD.onResize(()=>draw(cur));
})();
