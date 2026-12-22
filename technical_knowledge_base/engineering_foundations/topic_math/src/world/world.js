// ---- MW: the Math course's running world in the browser (src/world/README.md). Pure functions, no DOM, no libraries. ----
// The same model as model.py, written again for plain arrays: a vector is [..], a matrix is a list of rows.
// MW.numbers() recomputes every canonical number of the three-word world; check_world.py compares it with numbers.json.
(function(root){
'use strict';
const E=Math.exp,L=Math.log,S=Math.sqrt,sum=a=>a.reduce((s,v)=>s+v,0),range=n=>Array.from({length:n},(_,i)=>i);
// ---- vectors and matrices
const dot=(a,b)=>{let s=0;for(let i=0;i<a.length;i++)s+=a[i]*b[i];return s};
const len=a=>S(dot(a,a)),add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),scale=(a,k)=>a.map(v=>v*k);
const matvec=(M,v)=>M.map(r=>dot(r,v)),T=M=>M[0].map((_,j)=>M.map(r=>r[j])),matmul=(A,B)=>{const C=T(B);return A.map(r=>C.map(c=>dot(r,c)))};
const outer=(a,b)=>a.map(v=>b.map(w=>v*w)),madd=(A,B,k)=>A.map((r,i)=>r.map((v,j)=>v+(k===undefined?1:k)*B[i][j]));
const zeros=(n,m)=>range(n).map(()=>range(m).map(()=>0)),eye=n=>range(n).map(i=>range(n).map(j=>i===j?1:0));
const det2=M=>M[0][0]*M[1][1]-M[0][1]*M[1][0],inv2=M=>{const d=det2(M);return[[M[1][1]/d,-M[0][1]/d],[-M[1][0]/d,M[0][0]/d]]};
// eigenvalues (largest first) and eigenvectors (rows) of a symmetric matrix, by Jacobi rotations; each vector's sign makes its largest entry positive
function eigSym(A){const n=A.length,M=A.map(r=>r.slice()),V=eye(n);
  for(let sw=0;sw<60;sw++){let off=0;for(let p=0;p<n;p++)for(let q=p+1;q<n;q++)off+=M[p][q]*M[p][q];if(off<1e-32)break;
    for(let p=0;p<n;p++)for(let q=p+1;q<n;q++){if(Math.abs(M[p][q])<1e-300)continue;
      const th=(M[q][q]-M[p][p])/(2*M[p][q]),t=(th>=0?1:-1)/(Math.abs(th)+S(th*th+1)),c=1/S(t*t+1),s=t*c;
      for(let k=0;k<n;k++){const a=M[k][p],b=M[k][q];M[k][p]=c*a-s*b;M[k][q]=s*a+c*b}
      for(let k=0;k<n;k++){const a=M[p][k],b=M[q][k];M[p][k]=c*a-s*b;M[q][k]=s*a+c*b}
      for(let k=0;k<n;k++){const a=V[k][p],b=V[k][q];V[k][p]=c*a-s*b;V[k][q]=s*a+c*b}}}
  const ix=range(n).sort((a,b)=>M[b][b]-M[a][a]);
  return{values:ix.map(i=>M[i][i]),vectors:ix.map(i=>{const v=V.map(r=>r[i]);let k=0;for(let j=1;j<n;j++)if(Math.abs(v[j])>Math.abs(v[k])+1e-9)k=j;return v[k]<0?v.map(u=>-u):v})}}
// ---- the model, any size: Ws=[W] or [W1,W2]
const softmax=z=>{const m=Math.max(...z),e=z.map(v=>E(v-m)),s=sum(e);return e.map(v=>v/s)};
const logSoftmax=z=>{const m=Math.max(...z),l=L(sum(z.map(v=>E(v-m))));return z.map(v=>v-m-l)};
const relu=a=>a.map(v=>v>0?v:0),oneHot=(y,n)=>range(n).map(i=>i===y?1:0);
function forward(x,Ws){const inputs=[],before=[];let h=x;Ws.forEach((W,k)=>{inputs.push(h);const a=matvec(W,h);before.push(a);h=k<Ws.length-1?relu(a):a});return{z:h,inputs,before}}
const loss=(x,Ws,t)=>-dot(t,logSoftmax(forward(x,Ws).z));            // t: one-hot, or a whole distribution
function backward(x,Ws,t){const f=forward(x,Ws);let g=sub(softmax(f.z),t);const grads=[],hbar=[];
  for(let k=Ws.length-1;k>=0;k--){if(k<Ws.length-1)g=g.map((v,i)=>f.before[k][i]>0?v:0);grads[k]=outer(g,f.inputs[k]);g=matvec(T(Ws[k]),g);hbar[k]=g}
  return{grads,gx:g,hbar}}                                            // hbar[k]: the gradient for the input of layer k
const update=(Ws,gs,step)=>Ws.map((W,k)=>madd(W,gs[k],-step));
const meanLoss=(X,Ws,Ts)=>sum(X.map((x,i)=>loss(x,Ws,Ts[i])))/X.length;
function meanGrad(X,Ws,Ts){let G=null;X.forEach((x,i)=>{const g=backward(x,Ws,Ts[i]).grads;G=G?G.map((A,k)=>madd(A,g[k])):g});return G.map(A=>A.map(r=>scale(r,1/X.length)))}
function descend(W,X,Ts,step,n){const losses=[],Ws=[];for(let i=0;i<=n;i++){losses.push(meanLoss(X,[W],Ts));Ws.push(W);W=update([W],meanGrad(X,[W],Ts),step)[0]}return{losses,Ws}}
function hessian(W,X){const n=W.length,d=X[0].length,H=zeros(n*d,n*d);for(const x of X){const q=softmax(matvec(W,x));
  for(let i=0;i<n;i++)for(let j=0;j<n;j++)for(let a=0;a<d;a++)for(let b=0;b<d;b++)H[i*d+a][j*d+b]+=((i===j?q[i]:0)-q[i]*q[j])*x[a]*x[b]/X.length}return H}
// ---- measures (nats)
const crossEntropy=(p,q)=>{let s=0;p.forEach((v,i)=>{if(v>0)s-=v*L(q[i])});return s},entropy=p=>crossEntropy(p,p),kl=(p,q)=>crossEntropy(p,q)-entropy(p);
// ---- one random stream (mulberry32), the same as model.py
function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=Math.imul(a^(a>>>15),a|1);t=(t^(t+Math.imul(t^(t>>>7),t|61)))>>>0;return((t^(t>>>14))>>>0)/4294967296}}
const draw=(p,u)=>{let t=0;for(let i=0;i<p.length;i++){t+=p[i];if(u<t)return i}return p.length-1};
// ---- the world
const WORDS=['cat','dog','sat'],CAT=0,DOG=1,SAT=2,x=[2,1],W=[[1,0],[0,1],[1,-2]],y=SAT;
const W1=[[.5,0],[0,1],[1,-3]],W2=[[2,0,1],[0,1,0],[-1,1,0]];
const X8=[[2,1],[2,1],[2,1],[2,1],[0,1],[0,1],[0,1],[0,1]],y8=[0,1,2,2,0,0,1,2];
const HABIT=[[.25,.25,.5],[.5,.25,.25],[.5,.25,.25]],CONTEXTS=[[2,1],[0,1]],P_CONTEXT=[.5,.5],P_NEXT=[HABIT[CAT],HABIT[DOG]];
const W_RIVAL=[[1,0],[0,1],[1,-1]],MOODS=['playful','sleepy'],P_MOOD=[.5,.5],P_WORD_MOOD=[[.375,.375,.25],[.125,.125,.75]];
const SESSIONS=[[1,1,6],[1,1,6],[3,3,2],[3,3,2]],EM_START=[[.3,.3,.4],[.2,.2,.6]],SG={x:1.5,noiseVar:.25,guessMean:.5,guessVar:.25},BOWL=[1,10],BOWL_START=[10,1];
// the weights that make the model equal to the truth on both contexts: solve X W^T = ln p, then centre each column
function bestW(){const M=T(matmul(inv2(CONTEXTS),P_NEXT.map(r=>r.map(L)))),m=M[0].map((_,j)=>sum(M.map(r=>r[j]))/3);return M.map(r=>r.map((v,j)=>v-m[j]))}
function em(sessions,start,mix,n){const out=[];let w=start;for(let k=0;k<n;k++){
  const l=sessions.map(s=>w.map((r,m)=>L(mix[m])+dot(s,r.map(L)))),tot=l.map(r=>L(sum(r.map(E)))),R=l.map((r,i)=>r.map(v=>E(v-tot[i])));
  out.push({logLik:sum(tot),R,w,mix});mix=T(R).map(c=>sum(c)/c.length);w=matmul(T(R),sessions).map(r=>scale(r,1/sum(r)))}return out}
const gaussLog=(a,v)=>-.5*L(2*Math.PI*v)-a*a/(2*v);
function smallGaussian(m,v){const s=SG,rec=gaussLog(0,s.noiseVar)-((s.x-m)*(s.x-m)+v)/(2*s.noiseVar),pr=gaussLog(0,1)-(m*m+v)/2,en=.5*L(2*Math.PI*Math.E*v),
  vx=1+s.noiseVar,pm=s.x/vx,pv=s.noiseVar/vx;return{rec,prior:pr,ent:en,elbo:rec+pr+en,evidence:gaussLog(s.x,vx),postMean:pm,postVar:pv,gap:.5*(L(pv/v)+(v+(m-pm)*(m-pm))/pv-1)}}
function bowlPath(step,n,start){let a=(start||BOWL_START).slice();const p=[a];for(let i=0;i<n;i++){a=a.map((v,j)=>v-step*BOWL[j]*v);p.push(a)}return p}
const fp32hex=v=>{const b=new DataView(new ArrayBuffer(4));b.setFloat32(0,v);return b.getUint32(0).toString(16).padStart(8,'0')};

function numbers(){const N={},z=matvec(W,x),q=softmax(z),t=oneHot(y,3),nudge=d=>{const M=W.map(r=>r.slice());M[SAT][1]+=d;return loss(x,[M],t)};
  N['three.x']=x;N['three.W']=W;N['three.z']=z;N['three.exp_z']=z.map(E);N['three.exp_sum']=sum(z.map(E));N['three.log_sum_exp']=L(sum(z.map(E)));N['three.q']=q;
  N['three.loss']=-L(q[y]);N['three.loss_bits']=-L(q[y])/L(2);N['three.loss_if_word']=q.map(v=>-L(v));N['three.uniform_loss']=L(3);
  const b=backward(x,[W],t);N['three.grad_z']=sub(q,t);N['three.grad_W']=b.grads[0];N['three.grad_x']=b.gx;
  N['three.nudge_forward']=(nudge(1e-3)-nudge(0))/1e-3;N['three.nudge_central']=(nudge(1e-3)-nudge(-1e-3))/2e-3;
  for(const[s,k]of[[.1,'0_1'],[.3,'0_3'],[1,'1']]){const M=update([W],b.grads,s)[0];N['three.step_'+k+'.W']=M;N['three.step_'+k+'.q']=softmax(matvec(M,x));N['three.step_'+k+'.loss']=loss(x,[M],t)}
  const Hz=q.map((v,i)=>q.map((w,j)=>(i===j?v:0)-v*w));N['three.hessian_z']=Hz;N['three.curvature_max']=eigSym(Hz).values[0]*dot(x,x);
  for(const[k,Tm]of[['half',.5],['two',2]]){const r=softmax(scale(z,1/Tm));N['three.temperature_'+k+'.q']=r;N['three.temperature_'+k+'.entropy']=entropy(r)}
  N['vectors.length_x']=len(x);N['vectors.length_rows']=W.map(len);const cs=W.map(r=>dot(r,x)/(len(r)*len(x)));N['vectors.cosine_x_rows']=cs;N['vectors.angle_x_rows_degrees']=cs.map(c=>Math.acos(c)*180/Math.PI);
  N['vectors.x_onto_diagonal']=scale([1,1],dot(x,[1,1])/2);
  const X=CONTEXTS;N['matrices.scores_both']=CONTEXTS.map(c=>matvec(W,c));N['matrices.X']=X;N['matrices.X_det']=det2(X);N['matrices.X_inverse']=inv2(X);const wb=bestW();N['eight.W_best']=wb;
  const nn=[-1,2,1],k=dot(t,nn)/dot(nn,nn),WtW=matmul(T(W),W);N['rank.normal']=nn;N['rank.want_sat_only']=sub(t,scale(nn,k));N['rank.want_sat_only_x']=matvec(inv2(WtW),matvec(T(W),t));N['rank.want_sat_only_error']=scale(nn,k);
  const e=eigSym(WtW),sv=e.values.map(S),lv=e.vectors.map((v,i)=>scale(matvec(W,v),1/sv[i]));N['svd.WtW']=WtW;N['svd.singular_values']=sv;N['svd.right_vectors']=e.vectors;N['svd.left_vectors']=lv;
  N['svd.rank_one']=outer(scale(lv[0],sv[0]),e.vectors[0]);N['svd.condition']=sv[0]/sv[1];
  const f2=forward(x,[W1,W2]),b2=backward(x,[W1,W2],t),n2=update([W1,W2],b2.grads,.1);N['two.W1']=W1;N['two.W2']=W2;N['two.before_relu']=f2.before[0];N['two.h']=f2.inputs[1];N['two.z']=f2.z;N['two.loss']=loss(x,[W1,W2],t);
  N['two.grad_h']=b2.hbar[1];N['two.grad_W2']=b2.grads[1];N['two.grad_W1']=b2.grads[0];N['two.grad_x']=b2.gx;N['two.step_0_1.W1']=n2[0];N['two.step_0_1.W2']=n2[1];N['two.step_0_1.loss']=loss(x,n2,t);
  const Y8=y8.map(v=>oneHot(v,3)),per=X8.map((v,i)=>loss(v,[W],Y8[i]));N['eight.losses']=per;N['eight.loss']=sum(per)/8;N['eight.gradient']=meanGrad(X8,[W],Y8)[0];N['eight.loss_floor']=1.5*L(2);
  const e0=eigSym(hessian(W,X8)).values.slice(0,4),e1=eigSym(hessian(wb,X8)).values.slice(0,4);N['eight.curvature_start']=e0;N['eight.curvature_best']=e1;N['eight.step_limit']=2/e1[0];N['eight.condition']=e1[0]/e1[3];
  for(const[k2,s]of[['half',.5],['2',2],['2_5',2.5]])N['eight.descent_step_'+k2]=descend(W,X8,Y8,s,30).losses;
  const eg=X8.map((v,i)=>backward(v,[W],Y8[i]).grads[0][SAT][1]);N['eight.example_gradients_sat_dog']=eg;N['eight.pair_gradients_sat_dog']=range(4).map(i=>(eg[i]+eg[i+4])/2);
  let pw=eye(3);const ac=[];for(let i=0;i<61;i++){if(i<5)ac.push(pw[CAT]);if(i<60)pw=matmul(pw,HABIT)}
  N['habit.table']=HABIT;N['habit.long_run']=pw[0];{const H=HABIT,tr=H[0][0]+H[1][1]+H[2][2],mi=H[0][0]*H[1][1]-H[0][1]*H[1][0]+H[0][0]*H[2][2]-H[0][2]*H[2][0]+H[1][1]*H[2][2]-H[1][2]*H[2][1],b1=tr-1,c1=mi-b1,r1=S(Math.max(0,b1*b1-4*c1));N['habit.eigenvalues']=[1,(b1+r1)/2,(b1-r1)/2]}N['habit.after_cat']=ac;
  const J=P_NEXT.map((r,i)=>scale(r,P_CONTEXT[i])),nx=T(J).map(sum),p=P_NEXT[0],QC=CONTEXTS.map(c=>softmax(matvec(W,c))),flat=A=>[].concat(...A);
  N['truth.joint']=J;N['truth.next']=nx;N['truth.context_given_cat']=J.map(r=>r[CAT]/nx[CAT]);N['truth.entropy']=entropy(p);N['truth.cross_entropy']=crossEntropy(p,q);N['truth.kl_p_q']=kl(p,q);N['truth.kl_q_p']=kl(q,p);
  N['truth.entropy_q']=entropy(q);N['truth.entropy_q_bits']=entropy(q)/L(2);N['truth.gradient_z']=sub(q,p);const d=q.map(v=>-L(v)),dm=dot(p,d),dv=dot(p,d.map(v=>(v-dm)*(v-dm)));N['truth.loss_variance']=dv;N['truth.loss_sd']=S(dv);
  N['truth.standard_error']=[4,16,64,256].map(n=>S(dv/n));N['truth.model_loss']=crossEntropy(flat(J),flat(QC));N['truth.entropy_next']=entropy(nx);N['truth.mutual_information']=entropy(nx)-1.5*L(2);N['truth.mutual_information_bits']=entropy(nx)/L(2)-1.5;
  const QR=CONTEXTS.map(c=>softmax(matvec(W_RIVAL,c))),g=QR.map((r,i)=>r.map((v,j)=>L(v)-L(QC[i][j]))),mv=A=>{const a=flat(A),w=flat(J),m=dot(w,a);return[m,dot(w,a.map(v=>(v-m)*(v-m)))]},[gm,gv]=mv(g),ln=A=>A.map(r=>r.map(L));
  const un=mv(ln(QC))[1]+mv(ln(QR))[1],zz=1.959963984540054+0.8416212335729143;
  N['rival.W']=W_RIVAL;N['rival.q_both']=QR;N['rival.model_loss']=crossEntropy(flat(J),flat(QR));N['rival.gain_table']=g;N['rival.gain']=gm;N['rival.gain_sd']=S(gv);N['rival.unpaired_sd']=S(un);
  N['rival.words_for_80_percent_power']=zz*zz*gv/(gm*gm);N['rival.words_for_80_percent_power_unpaired']=zz*zz*un/(gm*gm);
  let r=rng(1);const smp=range(20).map(()=>{const c=r()<.5?0:1;return[c,draw(P_NEXT[c],r())]}),gg=smp.map(s=>g[s[0]][s[1]]),ga=sum(gg)/20;N['rival.sample']=smp;N['rival.sample_gain']=ga;N['rival.sample_standard_error']=S(sum(gg.map(v=>(v-ga)*(v-ga)))/19/20);
  const jm=P_WORD_MOOD.map((c,i)=>P_MOOD[i]*c[SAT]),ev=sum(jm),post=jm.map(v=>v/ev),elbo=h=>dot(h,jm.map(L))+entropy(h);N['mood.table']=P_WORD_MOOD;N['mood.log_evidence']=L(ev);N['mood.posterior']=post;
  N['mood.elbo_half']=elbo([.5,.5]);N['mood.gap_half']=kl([.5,.5],post);N['mood.elbo_posterior']=elbo(post);N['mood.em']=em(SESSIONS,EM_START,[.5,.5],11).map(o=>[o.logLik,o.R[0][1],o.w[0][SAT],o.w[1][SAT]]);
  const G=smallGaussian(SG.guessMean,SG.guessVar);N['small_gaussian.log_evidence']=G.evidence;N['small_gaussian.posterior']=[G.postMean,G.postVar];N['small_gaussian.elbo_parts']=[G.rec,G.prior,G.ent];N['small_gaussian.elbo']=G.elbo;N['small_gaussian.gap']=G.gap;
  N['bowl.path_step_0_1']=bowlPath(.1,12);N['bowl.path_step_best']=bowlPath(2/11,12);N['bowl.path_step_0_21']=bowlPath(.21,12);
  r=rng(7);const u=range(12).map(()=>r());N['sampling.uniforms']=u;N['sampling.words']=u.map(v=>draw(q,v));N['sampling.gumbel_scores']=z.map((v,i)=>v-L(-L(u[i])));
  const sg=[-q[SAT]*q[0],-q[SAT]*q[1],q[SAT]*(1-q[SAT])];N['sampling.grad_prob_sat']=sg;
  const vr=b0=>{let s=0;for(let w=0;w<3;w++)for(let j=0;j<3;j++){const v=((w===SAT?1:0)-b0)*((w===j?1:0)-q[j]);s+=q[w]*v*v}return s-dot(sg,sg)};N['sampling.score_function_variance']=[vr(0),vr(q[SAT])];N['sampling.importance_weights']=p.map((v,i)=>v/q[i]);
  N['float.loss_fp32_hex']=fp32hex(-L(q[y]));N['float.loss_fp32']=Math.fround(-L(q[y]));N['float.big_scores_q']=softmax([1000,999,0]);N['float.largest_exp_argument']=[L(65504),L((2-Math.pow(2,-23))*Math.pow(2,127)),L(Number.MAX_VALUE)];
  return N}

root.MW={dot,len,add,sub,scale,matvec,T,matmul,outer,madd,eye,zeros,det2,inv2,eigSym,softmax,logSoftmax,relu,oneHot,forward,loss,backward,update,meanLoss,meanGrad,descend,hessian,crossEntropy,entropy,kl,rng,draw,
  WORDS,CAT,DOG,SAT,x,W,y,W1,W2,X8,y8,HABIT,CONTEXTS,P_CONTEXT,P_NEXT,W_RIVAL,MOODS,P_MOOD,P_WORD_MOOD,SESSIONS,EM_START,SG,BOWL,BOWL_START,bestW,em,smallGaussian,bowlPath,fp32hex,numbers};
})(typeof window!=='undefined'?window:globalThis);
