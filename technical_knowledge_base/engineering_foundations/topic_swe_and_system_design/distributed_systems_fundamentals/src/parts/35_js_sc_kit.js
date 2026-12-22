// ---- Shared pieces for this page's 3D scene (renderer v2, 33_js_s3.js): a machine as a block on the floor with its name above it,
// a version as a small tagged block, and path helpers for messages. ----
window.DSK=(function(){
  if(!window.S3)return null;
  const {mix,cl}=S3;
  const up=(p,y)=>[p[0],y,p[2]];
  // a machine: p the centre of its bottom face, s its size, c its colour; o.a fades it, o.lab/o.sub the name and a second line
  function node(R,p,s,c,o){o=o||{};const P=R.P,a=o.a==null?1:o.a;if(a<=.01)return;
    R.box(p,s,{fill:mix(P.paper,c,o.t==null?.34:o.t),a,fa:o.fa});
    const y=s[1]+(o.ly||0);
    if(o.lab)R.label(up(p,y),o.lab,{b:1,fs:o.fs||13,dy:o.dy==null?-12:o.dy,c:o.lc||P.ink,a:Math.max(.4,a),grp:o.grp,wide:o.wide});
    if(o.sub)R.label(up(p,y),o.sub,{fs:12,mono:o.mono,dy:(o.dy==null?-12:o.dy)-16,c:o.sc||P.mute,a:Math.max(.4,a),grp:o.grp,wide:o.subWide==null?o.wide:o.subWide});}
  // a tag (a version, a token): a small block with its text above
  function tag(R,p,c,text,a,o){o=o||{};if(a<=.01)return;const P=R.P,s=o.s||[.42,.2,.3];R.box(p,s,{fill:mix(P.paper,c,.7),a,shadow:false,lw:.8});
    if(text)R.label(up(p,p[1]+s[1]),text,{fs:o.fs||12,b:1,mono:o.mono==null?1:o.mono,c:o.lc||c,dy:o.dy==null?-10:o.dy,a,grp:o.grp,wide:o.wide,al:o.al,dx:o.dx})}
  const win=(e,a,b)=>cl((e-a)/(b-a),0,1);
  const arcPts=(R,a,b,h,n)=>{const o=[];n=n||20;for(let i=0;i<=n;i++)o.push(R.arcPt(a,b,h,i/n));return o};
  return {node,tag,win,arcPts};
})();
