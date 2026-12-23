// ---- RGE: the search engine of the tiny world, in the browser. The same rules as ragw.py, number for number (check_world.py runs both). ----
(function(root){
'use strict';
const STOP=new Set('a an and are as at be but by for if in into is it no not of on or such that the their then there these they this to was will with'.split(' '));
// Porter's stemmer with NLTK's extensions
const V='aeiou',POOL={sky:'sky',skies:'sky',dying:'die',lying:'lie',tying:'tie',news:'news',innings:'inning',inning:'inning',outings:'outing',outing:'outing',cannings:'canning',canning:'canning',howe:'howe',proceed:'proceed',exceed:'exceed',succeed:'succeed'};
const flags=w=>{const f=[];for(let i=0;i<w.length;i++)f.push(V.includes(w[i])?false:w[i]==='y'?(i===0||!f[i-1]):true);return f};
const m=w=>{const f=flags(w);let n=0;for(let i=1;i<f.length;i++)if(!f[i-1]&&f[i])n++;return n},vowel=w=>flags(w).some(x=>!x);
const cvc=w=>{const f=flags(w),n=w.length;return n>=3&&f[n-3]&&!f[n-2]&&f[n-1]&&!'wxy'.includes(w[n-1])||n===2&&!f[0]&&f[1]};
const cut=(w,s)=>s?w.slice(0,-s.length):w;
const rules=(w,list)=>{for(const [s,r,c] of list)if(w.endsWith(s)){const t=cut(w,s);return !c||c(t)?t+r:w}return w};
const m0=t=>m(t)>0,m1=t=>m(t)>1,pos=l=>l.map(([s,r])=>[s,r,m0]);
const S2=pos([['ational','ate'],['tional','tion'],['enci','ence'],['anci','ance'],['izer','ize'],['bli','ble'],['alli','al'],['entli','ent'],['eli','e'],['ousli','ous'],['ization','ize'],['ation','ate'],['ator','ate'],['alism','al'],['iveness','ive'],['fulness','ful'],['ousness','ous'],['aliti','al'],['iviti','ive'],['biliti','ble'],['fulli','ful']]);
const S3=pos([['icate','ic'],['ative',''],['alize','al'],['iciti','ic'],['ical','ic'],['ful',''],['ness','']]);
const S4=['al','ance','ence','er','ic','able','ible','ant','ement','ment','ent','ion','ou','ism','ate','iti','ous','ive','ize'].map(s=>[s,'',s==='ion'?t=>m(t)>1&&/[st]$/.test(t):m1]);
const step1b=w=>{if(w.endsWith('ied'))return cut(w,'ied')+(w.length===4?'ie':'i');if(w.endsWith('eed'))return m0(cut(w,'eed'))?cut(w,'eed')+'ee':w;
  let t=null;for(const s of ['ed','ing'])if(w.endsWith(s)&&vowel(cut(w,s))){t=cut(w,s);break}if(t===null)return w;
  if(/at$|bl$|iz$/.test(t))return t+'e';const n=t.length,f=flags(t);if(n>=2&&t[n-1]===t[n-2]&&f[n-1])return 'lsz'.includes(t[n-1])?t:t.slice(0,-1);return m(t)===1&&cvc(t)?t+'e':t};
const step2=w=>w.endsWith('alli')&&m0(cut(w,'alli'))?step2(cut(w,'alli')+'al'):rules(w,S2.concat([['logi','log',()=>m0(w.slice(0,-3))]]));
const step5a=w=>{if(!w.endsWith('e'))return w;const t=cut(w,'e');return m(t)>1||m(t)===1&&!cvc(t)?t:w};
const memo=new Map();
function stem(w){if(memo.has(w))return memo.get(w);let s=w;if(Object.hasOwn(POOL,w))s=POOL[w];else if(w.length>2){
  s=s.endsWith('ies')&&s.length===4?cut(s,'ies')+'ie':rules(s,[['sses','ss'],['ies','i'],['ss','ss'],['s','']]);s=step1b(s);
  s=rules(s,[['y','i',t=>t.length>1&&flags(t)[t.length-1]]]);s=step2(s);s=rules(s,S3);s=rules(s,S4);s=step5a(s);if(s.endsWith('ll')&&m(s.slice(0,-1))>1)s=s.slice(0,-1)}memo.set(w,s);return s}
const split=t=>t.toLowerCase().match(/[a-z0-9]+/g)||[],words=t=>split(t).filter(w=>!STOP.has(w)).map(stem);
// every piece of a text in order, for marking: {text, word: its stem, or null for a stopword or for what stands between words}
const pieces=t=>(t.match(/[a-z0-9]+|[^a-z0-9]+/gi)||[]).map(x=>{const w=x.toLowerCase();return {text:x,word:/[a-z0-9]/.test(w)&&!STOP.has(w)?stem(w):null}});
const sum=a=>a.reduce((x,y)=>x+y,0);
class BM25{constructor(texts,k1=.9,b=.4){this.ids=Object.keys(texts);this.k1=k1;this.b=b;this.len={};this.post=Object.create(null);
    for(const d of this.ids){const ts=words(texts[d]);this.len[d]=ts.length;for(const t of ts){const p=this.post[t]||(this.post[t]={});p[d]=(p[d]||0)+1}}   // post: word -> {passage: count}, the inverted index
    this.N=this.ids.length;this.avg=sum(Object.values(this.len))/this.N}
  df(t){return Object.keys(this.post[t]||{}).length}
  idf(t){const n=this.df(t);return Math.log(1+(this.N-n+.5)/(n+.5))}
  part(t,d){const c=(this.post[t]||{})[d]||0;return c?this.idf(t)*c*(this.k1+1)/(c+this.k1*(1-this.b+this.b*this.len[d]/this.avg)):0}
  search(claim,k=10){const ts=words(claim).filter(t=>this.post[t]);return this.ids.map(d=>[d,sum(ts.map(t=>this.part(t,d)))]).filter(x=>x[1]>0).sort((a,b)=>b[1]-a[1]).slice(0,k)}}
const rrf=(lists,k=60)=>{const s=new Map();for(const l of lists)l.forEach((d,i)=>s.set(d,(s.get(d)||0)+1/(k+i+1)));return [...s].sort((a,b)=>b[1]-a[1])};
const one=(ranked,rel,k)=>{const g=ranked.map(d=>rel[d]||0),hits=g.slice(0,k).filter(x=>x>0).length,n=Object.keys(rel).length,first=g.slice(0,10).findIndex(x=>x>0)+1,dcg=v=>sum(v.slice(0,10).map((x,i)=>x/Math.log2(i+2)));
  return {recall:hits/n,hit:hits?1:0,precision:hits/k,rr:first?1/first:0,ndcg:dcg(g)/dcg(Object.values(rel).sort((a,b)=>b-a))}};
// wren's prompt: ragw.prompt, letter for letter. passages: [[title, text]] or null (from memory)
const NUMBER={1:'one passage',2:'two passages',3:'three passages',5:'five passages',10:'ten passages'},START='Answer in one or two sentences, starting with "Supported", "Contradicted" or "Unable to answer';
const promptParts=(claim,ps)=>ps?[['ask','Is the following scientific claim supported or contradicted by the passages?\n'],['claim','Claim: '+claim+'\n'],['rules',START+' based on given passages", and name the passage you rely on.\nBear in mind that your response should be strictly based on the following '+NUMBER[ps.length]+':\n'],...ps.map(([t,x],i)=>['passage','passage '+(i+1)+': '+t+'. '+x+(i<ps.length-1?'\n\n':'')])]
  :[['ask','Is the following scientific claim supported or contradicted by scientific evidence?\n'],['claim','Claim: '+claim+'\n'],['rules',START+'".']];
const prompt=(claim,ps)=>promptParts(claim,ps).map(x=>x[1]).join('');
const verdict=a=>{const s=a.trim().toLowerCase();return s.startsWith('supported')?'SUPPORT':s.startsWith('contradicted')?'CONTRADICT':s.startsWith('unable')?'NEI':'OTHER'};
root.RGE={STOP,stem,split,words,pieces,BM25,rrf,one,promptParts,prompt,verdict};
})(typeof window!=='undefined'?window:globalThis);
