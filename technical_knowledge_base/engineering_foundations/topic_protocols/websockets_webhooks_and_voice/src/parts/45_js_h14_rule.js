// The signature of section 6 in plain JavaScript (SHA-256, HMAC, base64), so that the live box also works in a page opened from a file. Checked by lesson14/check_rule.mjs.
(function(root){
  const rot=(x,n)=>x>>>n|x<<32-n,K=[],H0=[];
  (function(){let n=2,k=0;const frac=x=>(x-Math.floor(x))*4294967296|0;while(k<64){let p=true;for(let d=2;d*d<=n;d++)if(n%d===0){p=false;break}if(p){if(k<8)H0[k]=frac(Math.sqrt(n));K[k++]=frac(Math.cbrt(n))}n++}})();
  function sha256(bytes){const L=bytes.length,N=(L+9+63>>6)*64,b=new Uint8Array(N),H=H0.slice(),w=new Int32Array(64);b.set(bytes);b[L]=128;new DataView(b.buffer).setUint32(N-4,L*8);new DataView(b.buffer).setUint32(N-8,Math.floor(L/536870912));const v=new DataView(b.buffer);
    for(let o=0;o<N;o+=64){for(let i=0;i<16;i++)w[i]=v.getInt32(o+i*4);for(let i=16;i<64;i++){const a=w[i-15],c=w[i-2];w[i]=w[i-16]+(rot(a,7)^rot(a,18)^a>>>3)+w[i-7]+(rot(c,17)^rot(c,19)^c>>>10)|0}
      let [a,c,d,e,f,g,h,j]=H;for(let i=0;i<64;i++){const t=j+(rot(f,6)^rot(f,11)^rot(f,25))+(f&g^~f&h)+K[i]+w[i]|0,u=(rot(a,2)^rot(a,13)^rot(a,22))+(a&c^a&d^c&d)|0;j=h;h=g;g=f;f=e+t|0;e=d;d=c;c=a;a=t+u|0}[a,c,d,e,f,g,h,j].forEach((x,i)=>{H[i]=H[i]+x|0})}
    const out=new Uint8Array(32),q=new DataView(out.buffer);H.forEach((x,i)=>q.setInt32(i*4,x));return out}
  const enc=s=>new TextEncoder().encode(s),join=(a,b)=>{const o=new Uint8Array(a.length+b.length);o.set(a);o.set(b,a.length);return o};
  function hmac(key,msg){const k=new Uint8Array(64);k.set(key.length>64?sha256(key):key);return sha256(join(k.map(x=>x^92),sha256(join(k.map(x=>x^54),msg))))}
  const b64=b=>{const A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';let s='';for(let i=0;i<b.length;i+=3){const n=b[i]<<16|(b[i+1]||0)<<8|(b[i+2]||0);s+=A[n>>18]+A[n>>12&63]+(i+1<b.length?A[n>>6&63]:'=')+(i+2<b.length?A[n&63]:'=')}return s};
  const key=secret=>{const A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/',o=[];let n=0,k=0;for(const c of secret.replace(/^whsec_/,'')){const v=A.indexOf(c);if(v<0)continue;n=(n<<6|v)&0xffffff;k+=6;if(k>=8){k-=8;o.push(n>>k&255)}}return new Uint8Array(o)};   // the base64 decoded part after whsec_; other characters are skipped
  const mark=(number,time,body,secret)=>'v1,'+b64(hmac(key(secret),enc(number+'.'+time+'.'+body)));
  // the receiver: first the mark, then the age, then the number
  function receive(m,now,secret,seen){const mine=mark(m.number,m.time,m.body,secret),r={mine,markOk:mine===m.mark,ageOk:Math.abs(now-m.time)<=300,known:seen.includes(m.number)};r.status=r.markOk&&r.ageOk?200:401;r.fresh=r.status===200&&!r.known;return r}
  const R={mark,receive};if(typeof module!=='undefined')module.exports=R;else root.H14R=R;
})(typeof window!=='undefined'?window:globalThis);
