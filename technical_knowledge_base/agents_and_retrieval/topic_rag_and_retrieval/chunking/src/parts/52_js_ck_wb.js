// ---- "Cut a paper yourself": the lesson's cutters (runs/chunks.py) in the browser, checked equal to the Python ones by check_numbers.py ----
window.CKW=(function(){
  const bis=(a,x)=>{let l=0,h=a.length;while(l<h){const m=(l+h)>>1;a[m]<x?l=m+1:h=m}return l};
  function paper(p){let x=0;const a=p.gaps.map(v=>x+=v),b=a.map((v,i)=>v+p.lens[i]),d={...p,a,b,n:a.length};d.tokens=(s,e)=>bis(a,e)-bis(a,s);
    d.sentences=(s,e)=>{const o=[],t=d.text.slice(s,e),R=/(?<=[.!?])\s+(?=[A-Z0-9\[(])/g;let y=s,m;while((m=R.exec(t))){if(s+m.index>y)o.push([y,s+m.index]);y=s+m.index+m[0].length}if(e>y)o.push([y,e]);return o};return d}
  const span=(d,i,j,n,o)=>{const r=[];while(i<j){const k=Math.min(i+n,j);r.push([d.a[i],d.b[k-1]]);if(k===j)break;i=k-o}return r};
  const windows=(d,n,o)=>span(d,0,d.n,n,o||0);
  const pack=(d,u,n)=>{const r=[];let c=null;for(const [s,e] of u)if(c&&d.tokens(c[0],e)<=n)c[1]=e;else{if(c)r.push(c);c=[s,e]}if(c)r.push(c);return r};
  const short=(d,s,e,n)=>d.sentences(s,e).flatMap(([x,y])=>{const i=bis(d.a,x),j=bis(d.a,y);return j-i<=n?[[x,y]]:span(d,i,j,n,0)});
  const sentences=(d,n)=>pack(d,d.paragraphs.flatMap(p=>short(d,p[0],p[1],n)),n);
  const own=(d,n)=>{const r=[],P=d.paragraphs;for(let i=0;i<P.length;){let j=i,u=[];while(j<P.length&&P[j][2]===P[i][2]){const [s,e]=P[j];d.tokens(s,e)<=n?u.push([s,e]):u.push(...pack(d,short(d,s,e,n),n));j++}r.push(...pack(d,u,n));i=j}return r};
  // LangChain's rule with ". " added to its separators (Advanced, A3)
  const recursive=(d,n,o)=>{const T=d.text,SEP=['\n\n','\n','. ',' '];const merge=P=>{const r=[];let c=[],t=0;for(const p of P){const k=d.tokens(...p);if(c.length&&t+k>n){r.push([c[0][0],c[c.length-1][1]]);while(c.length&&(t>o||t+k>n))t-=d.tokens(...c.shift())}c.push(p);t+=k}if(c.length)r.push([c[0][0],c[c.length-1][1]]);return r};
    const go=(s,e,S)=>{const t=T.slice(s,e),q=S.find(x=>t.includes(x));if(!q)return span(d,bis(d.a,s),bis(d.a,e),n,o);const rest=S.slice(S.indexOf(q)+1);let P=[],x=s;for(;;){const k=T.indexOf(q,x);if(k<0||k+q.length>e){P.push([x,e]);break}P.push([x,k+q.length]);x=k+q.length}
      let r=[],g=[];for(const p of P.filter(p=>p[1]>p[0]))if(d.tokens(...p)<n)g.push(p);else{r.push(...merge(g));g=[];r.push(...go(p[0],p[1],rest))}return r.concat(merge(g))};return go(0,T.length,SEP).filter(p=>T.slice(...p).trim())};
  const CUT={windows,sentences,own,recursive};
  const read=(d,R,allow)=>{const o=[];let u=0;for(const [s,e] of R){const i=bis(d.a,s),j=Math.min(bis(d.a,e),i+allow-u);if(j>i)o.push([d.a[i],d.b[j-1]]);u+=Math.max(0,j-i);if(u>=allow)break}return o};
  const join=S=>{const o=[];for(const [a,b] of [...S].sort((x,y)=>x[0]-y[0]||x[1]-y[1]))if(o.length&&a<=o[o.length-1][1]+1)o[o.length-1][1]=Math.max(o[o.length-1][1],b);else o.push([a,b]);return o};
  const whole=(C,q)=>q.sheets.some(h=>h.every(([x,y])=>C.some(([a,b])=>a<=x&&y<=b))),found=(S,q)=>whole(join(S),q);
  const rank=(d,C,q)=>{const t={};C.forEach((c,i)=>t['p'+i]=d.text.slice(...c));const e=new RGE.BM25(t),w=RGE.words(q.question),s=C.map((c,i)=>w.reduce((x,k)=>x+(e.post[k]?e.part(k,'p'+i):0),0));return C.map((c,i)=>i).sort((x,y)=>s[y]-s[x]||x-y)};
  return {paper,CUT,read,found,whole,rank,bis}})();
(function(){
  const $=i=>document.getElementById(i);if(!$('ckw-d')||!window.CKD)return;const K=CKW,D=CKD.papers.map(K.paper),st={p:0,q:0,m:'windows',n:200,o:0,a:1000},esc=RD.esc,cache={};
  const cut=(m,n,o)=>{const k=[st.p,m,n,o].join();return cache[k]||(cache[k]=K.CUT[m](D[st.p],n,Math.min(o,n-5)))};
  $('ckw-p').innerHTML=D.map((d,i)=>'<option value="'+i+'">'+esc(d.title)+'</option>').join('');
  const qs=()=>{$('ckw-q').innerHTML=D[st.p].questions.map((q,i)=>'<option value="'+i+'">'+esc(q.question)+'</option>').join('');st.q=0};
  function draw(){const d=D[st.p],q=d.questions[st.q],C=cut(st.m,st.n,st.o),R=K.rank(d,C,q),S=K.read(d,R.map(i=>C[i]),st.a),ok=K.found(S,q),pl={};R.forEach((i,k)=>pl[i]=k+1);const J=S;
    const L=C.map(c=>d.tokens(...c)),holds=R.findIndex(i=>K.whole([C[i]],q))+1;
    $('ckw-s').innerHTML=RD.stat('Chunks',C.length,'the largest has '+Math.max(...L)+' tokens')+RD.stat('Tokens stored',L.reduce((x,y)=>x+y,0).toLocaleString('en-GB'),'the paper has '+d.n.toLocaleString('en-GB'))+RD.stat('First chunk that holds the evidence whole',holds?'place '+holds:'none','')+RD.stat('Within '+st.a.toLocaleString('en-GB')+' tokens',ok?'found':'not found','');
    const cs=new Set([0,d.text.length]);[C,J,...q.sheets].forEach(l=>l.forEach(x=>{cs.add(x[0]);cs.add(x[1])}));const P=[...cs].sort((x,y)=>x-y),start={};C.forEach((c,i)=>(start[c[0]]=start[c[0]]||[]).push(i));let h='';
    for(let k=0;k<P.length-1;k++){const a=P[k],b=P[k+1];(start[a]||[]).forEach(i=>h+='<span class="bd'+(J.some(x=>x[0]===C[i][0])?' rd':'')+'">'+pl[i]+'</span>');const inn=[];C.forEach((c,i)=>{if(c[0]<=a&&b<=c[1])inn.push(i)});
      h+='<span class="'+[inn.length>1?'ov':inn.length?'p'+inn[0]%2:'',q.sheets.some(s=>s.some(x=>x[0]<=a&&b<=x[1]))?'ev':'',J.some(x=>x[0]<=a&&b<=x[1])?'':'un'].filter(Boolean).join(' ')+'">'+esc(d.text.slice(a,b))+'</span>'}
    $('ckw-d').innerHTML=h;const N={windows:'every N tokens',sentences:'at sentences',own:'own breaks',recursive:'recursive splitter'};
    $('ckw-t').innerHTML='<thead><tr><th>cut</th><th class="n">chunks</th><th class="n">tokens stored</th><th class="n">evidence whole in one chunk</th><th class="n">found within '+st.a.toLocaleString('en-GB')+' tokens</th></tr></thead><tbody>'+Object.keys(N).map(m=>{const c=cut(m,st.n,st.o),Q=d.questions;return '<tr'+(m===st.m?' class="on"':'')+'><td>'+N[m]+'</td><td class="n">'+c.length+'</td><td class="n">'+c.reduce((x,y)=>x+d.tokens(...y),0).toLocaleString('en-GB')+'</td><td class="n">'+Q.filter(x=>K.whole(c,x)).length+' of '+Q.length+'</td><td class="n">'+Q.filter(x=>K.found(K.read(d,K.rank(d,c,x).map(i=>c[i]),st.a),x)).length+' of '+Q.length+'</td></tr>'}).join('')+'</tbody>'}
  const look=()=>{const e=$('ckw-d').querySelector('.ev');if(e)$('ckw-d').scrollTop=Math.max(0,e.offsetTop-$('ckw-d').offsetTop-70)};
  $('ckw-p').addEventListener('change',e=>{st.p=+e.target.value;qs();draw();look()});$('ckw-q').addEventListener('change',e=>{st.q=+e.target.value;draw();look()});RD.seg($('ckw-m'),m=>{st.m=m;draw()});
  [['ckw-n','n','ckw-nv'],['ckw-o','o','ckw-ov'],['ckw-a','a','ckw-av']].forEach(([i,k,v])=>$(i).addEventListener('input',e=>{st[k]=+e.target.value;$(v).textContent=st[k].toLocaleString('en-GB');draw()}));qs();let first=1;RD.onRender(()=>{draw();if(first){first=0;look()}},'t-wb')})();
