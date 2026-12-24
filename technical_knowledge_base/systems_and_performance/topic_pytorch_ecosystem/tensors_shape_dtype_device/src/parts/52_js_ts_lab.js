// "Try it": two operations on grid, worked out here. TSL.run(op1, op2) is compared with PyTorch 2.16.0 for every pair by lesson1/check_lab.mjs (lab.json).
(function(root){
  const SIZE={float32:4,float64:8,int64:8,bool:1},prod=s=>s.reduce((a,b)=>a*b,1),sup=s=>'('+s.join(', ')+(s.length===1?',':'')+')',list=s=>'['+s.join(', ')+']';
  const START={shape:[2,3],dtype:'float32',v:[10,20,30,40,50,60]};
  const range=(n,d)=>{const m=Math.max(n,1);if(d>=m||d<-m)throw Error('IndexError: Dimension out of range (expected to be in range of ['+(-m)+', '+(m-1)+'], but got '+d+')');return d<0?d+m:d};
  const reshape=s=>t=>{if(prod(s)!==t.v.length)throw Error("RuntimeError: shape '"+list(s)+"' is invalid for input of size "+t.v.length);return {shape:s,dtype:t.dtype,v:t.v}};
  const permute=t=>{if(t.shape.length!==2)throw Error('RuntimeError: permute(sparse_coo): number of dimensions in the tensor input does not match the length of the desired ordering of dimensions i.e. input.dim() = '+t.shape.length+' is not equal to len(dims) = 2');
    const [r,c]=t.shape,v=[];for(let j=0;j<c;j++)for(let i=0;i<r;i++)v.push(t.v[i*c+j]);return {shape:[c,r],dtype:t.dtype,v}};
  const unsqueeze=d=>t=>{const k=range(t.shape.length+1,d),s=t.shape.slice();s.splice(k,0,1);return {shape:s,dtype:t.dtype,v:t.v}};
  const sum=(d,keep)=>t=>{const dtype=t.dtype==='bool'?'int64':t.dtype,num=t.v.map(Number);if(d===null)return {shape:[],dtype,v:[num.reduce((a,b)=>a+b,0)]};
    const k=range(t.shape.length,d);if(!t.shape.length)return {shape:[],dtype,v:num};const out=prod(t.shape.slice(0,k)),n=t.shape[k],inn=prod(t.shape.slice(k+1)),v=[];
    for(let a=0;a<out;a++)for(let c=0;c<inn;c++){let s=0;for(let b=0;b<n;b++)s+=num[(a*n+b)*inn+c];v.push(s)}const s=t.shape.slice();if(keep)s[k]=1;else s.splice(k,1);return {shape:s,dtype,v}};
  const to=d=>t=>({shape:t.shape,dtype:d,v:d==='bool'?t.v.map(x=>!!Number(x)):t.v.map(Number)});
  const OPS={'reshape(3, 2)':reshape([3,2]),'reshape(6)':reshape([6]),'permute(1, 0)':permute,'unsqueeze(0)':unsqueeze(0),'unsqueeze(1)':unsqueeze(1),'unsqueeze(-1)':unsqueeze(-1),'squeeze()':t=>({shape:t.shape.filter(n=>n!==1),dtype:t.dtype,v:t.v}),
    'sum(dim=0)':sum(0),'sum(dim=1)':sum(1),'sum(dim=-1)':sum(-1),'sum(dim=1, keepdim=True)':sum(1,true),'sum()':sum(null),'to(torch.float64)':to('float64'),'to(torch.int64)':to('int64'),'to(torch.bool)':to('bool')};
  const one=(t,op)=>{try{const r=OPS[op](t);r.bytes=r.v.length*SIZE[r.dtype];return r}catch(e){return {error:e.message}}};
  const start=()=>Object.assign({bytes:24},START);
  root.TSL={OPS:Object.keys(OPS),start,run:(a,b)=>{const p=[start(),one(start(),a)];if(b&&!p[1].error)p.push(one(p[1],b));return p}};
  if(typeof document==='undefined'||!root.PTW||!root.RD)return;
  const $=id=>document.getElementById(id),A=$('ts-op1'),B=$('ts-op2'),out=$('ts-lab-out'),btn=$('ts-show');if(!A)return;let shown=false;
  const opt=(o,s)=>o.map(x=>'<option'+(x===s?' selected':'')+'>'+x+'</option>').join('');A.innerHTML=opt(TSL.OPS,'reshape(3, 2)');B.innerHTML='<option value="">nothing</option>'+opt(TSL.OPS,'permute(1, 0)');
  const word=(t,x)=>t.dtype==='bool'?(x?'True':'False'):/float/.test(t.dtype)?x+'.':String(x),nest=(s,v)=>{if(!s.length)return v[0];const n=v.length/s[0];return [...Array(s[0]).keys()].map(i=>nest(s.slice(1),v.slice(i*n,(i+1)*n)))};
  const pic=t=>{const v=t.v.map(x=>word(t,x)),d=nest(t.shape,v);if(t.shape.length>3)return '<p class="ts-nest">'+JSON.stringify(d).replace(/"/g,'').replace(/,/g,', ')+'</p>';
    return PTW.grid({data:t.shape.length?d:[d],title:t.shape.length===3?'':'',names:t.shape.length===3?d.map((_,i)=>'index '+i):0,cell:44,width:Math.min(300,RD.width(out)-24)})};
  function draw(){const p=TSL.run(A.value,B.value),ops=['grid',A.value,B.value];$('ts-lab-code').textContent='grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])\ngrid.'+A.value+(B.value?'.'+B.value:'');btn.textContent=shown?'Hide the result':'Show the result';btn.setAttribute('aria-pressed',shown);
    out.innerHTML=p.map((t,i)=>!shown&&i?'<div class="wait"><b>'+(i>1?'then ':'after ')+RD.esc(ops[i])+'</b><p class="ts-nest">shape ?, dtype ?, bytes ?</p></div>':'<div'+(t.error?' class="bad"':'')+'><b>'+(i?(i>1?'then ':'after ')+RD.esc(ops[i]):'grid')+'</b>'+(t.error?'<p class="ts-nest">'+RD.esc(t.error)+'</p>':'<dl><dt>shape</dt><dd>'+sup(t.shape)+'</dd><dt>dtype</dt><dd>'+t.dtype+'</dd><dt>bytes</dt><dd>'+t.v.length+' × '+SIZE[t.dtype]+' = '+t.bytes+'</dd></dl>'+pic(t))+'</div>').join('')}
  [A,B].forEach(s=>s.addEventListener('change',draw));btn.addEventListener('click',()=>{shown=!shown;draw()});draw();RD.onRender(draw);RD.onResize(draw);
})(typeof window!=='undefined'?window:globalThis);
