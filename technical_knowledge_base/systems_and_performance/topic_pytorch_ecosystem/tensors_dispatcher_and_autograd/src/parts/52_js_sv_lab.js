// "Try it": up to two operations on grid, worked out here with shape, strides and offset. SVL.run(op1, op2) is compared with PyTorch 2.16.0 for every pair by lesson8/check_lab.mjs (lab.json).
(function(root){
  const prod=s=>s.reduce((a,b)=>a*b,1),sup=s=>'('+s.join(', ')+(s.length===1?',':'')+')',dense=s=>s.map((_,i)=>prod(s.slice(i+1)));
  const walk=t=>{let p=[t.offset];t.shape.forEach((n,d)=>{p=p.flatMap(q=>[...Array(n).keys()].map(i=>q+i*t.stride[d]))});return p};
  const full=t=>{t.pos=walk(t);t.v=t.pos.map(p=>t.store[p]);t.contiguous=prod(t.shape)<2||t.shape.every((n,d)=>n===1||t.stride[d]===dense(t.shape)[d]);return t};
  const start=()=>full({shape:[2,3],stride:[3,1],offset:0,shares:true,store:[10,20,30,40,50,60]});
  const as=(t,shape,stride,offset)=>full({shape,stride,offset:offset===undefined?t.offset:offset,shares:t.shares,store:t.store});
  const fresh=(shape,v)=>full({shape,stride:dense(shape),offset:0,shares:false,store:v});
  // copy that keeps the order of the strides, as clone does: the dimension with the smallest stride stays the innermost
  const clone=t=>{const o=t.shape.map((_,i)=>i).sort((a,b)=>t.stride[b]-t.stride[a]||a-b),st=[];let k=1;for(const d of o.slice().reverse()){st[d]=k;k*=t.shape[d]}const r={shape:t.shape,stride:st,offset:0,shares:false,store:[]};walk(r).forEach((p,i)=>{r.store[p]=t.v[i]});return full(r)};
  // the strides of the new shape on the same storage, or null: neighbouring dimensions join only where outer stride = inner size x inner stride
  const restride=(t,to)=>{const chunks=[];t.shape.forEach((n,d)=>{if(n===1)return;const c=chunks[chunks.length-1];if(c&&c.s===n*t.stride[d]){c.n*=n;c.s=t.stride[d]}else chunks.push({n,s:t.stride[d]})});
    const st=Array(to.length);let c=chunks.length-1,left=c<0?1:chunks[c].n,s=c<0?1:chunks[c].s;for(let d=to.length-1;d>=0;d--){if(to[d]>1&&left===1){if(--c<0)return null;left=chunks[c].n;s=chunks[c].s}if(left%to[d])return null;st[d]=s;s*=to[d];left/=to[d]}return st};
  const size=(t,to)=>{const n=t.v.length;if(to[0]===-1)return [n];if(prod(to)!==n)throw Error("RuntimeError: shape '["+to.join(', ')+"]' is invalid for input of size "+n);return to};
  const VE="RuntimeError: view size is not compatible with input tensor's size and stride (at least one dimension spans across two contiguous subspaces). Use .reshape(...) instead.";
  const view=to=>t=>{const s=size(t,to),st=restride(t,s);if(!st)throw Error(VE);return as(t,s,st)},reshape=to=>t=>{const s=size(t,to),st=restride(t,s);return st?as(t,s,st):fresh(s,t.v)};
  const two=t=>{if(t.shape.length<2)throw Error('IndexError: too many indices for tensor of dimension '+t.shape.length)};
  const oob=(t,i)=>{if(i>=t.shape[0])throw Error('IndexError: index '+i+' is out of bounds for dimension 0 with size '+t.shape[0])};
  const cut=(from,step)=>t=>{two(t);const s=t.shape.slice(),st=t.stride.slice();s[1]=Math.ceil((s[1]-from)/step);const o=t.offset+from*st[1];st[1]*=step;return as(t,s,st,o)},drop=(a,d)=>a.filter((_,i)=>i!==d);
  const OPS={
    '.t()':t=>{if(t.shape.length>2)throw Error('RuntimeError: t() expects a tensor with <= 2 dimensions, but self is '+t.shape.length+'D');return as(t,t.shape.slice().reverse(),t.stride.slice().reverse())},
    '[1]':t=>{oob(t,1);return as(t,t.shape.slice(1),t.stride.slice(1),t.offset+t.stride[0])},
    '[:, 1]':t=>{two(t);return as(t,drop(t.shape,1),drop(t.stride,1),t.offset+t.stride[1])},
    '[:, 1:]':cut(1,1),
    '[:, ::2]':cut(0,2),
    '.unsqueeze(0)':t=>as(t,[1,...t.shape],[t.shape[0]*t.stride[0],...t.stride]),
    '.view(3, 2)':view([3,2]),
    '.view(-1)':view([-1]),
    '.reshape(-1)':reshape([-1]),
    '.contiguous()':t=>t.contiguous?as(t,t.shape,t.stride):fresh(t.shape,t.v),
    '.clone()':clone,
    '[[0, 1]]':t=>{oob(t,1);const n=prod(t.shape.slice(1));return fresh([2,...t.shape.slice(1)],t.v.slice(0,2*n))},
  };
  const one=(t,op)=>{try{return OPS[op](t)}catch(e){return {error:e.message}}};
  root.SVL={OPS:Object.keys(OPS),start,run:(a,b)=>{const p=[start(),one(start(),a)];if(b&&!p[1].error)p.push(one(p[1],b));return p}};
  if(typeof document==='undefined'||!root.PTW||!root.RD)return;
  const $=id=>document.getElementById(id),A=$('sv-op1'),B=$('sv-op2'),out=$('sv-lab-out'),btn=$('sv-show');if(!A)return;let shown=false;
  const opt=(o,s)=>o.map(x=>'<option'+(x===s?' selected':'')+'>'+x+'</option>').join('');A.innerHTML=opt(SVL.OPS,'.t()');B.innerHTML='<option value="">nothing</option>'+opt(SVL.OPS,'[1]');
  const nest=(s,v)=>{if(!s.length)return v[0];const n=v.length/s[0];return [...Array(s[0]).keys()].map(i=>nest(s.slice(1),v.slice(i*n,(i+1)*n)))};
  const pic=(t,w)=>{const d=nest(t.shape,t.v);return PTW.grid({data:t.shape.length?d:[d],names:t.shape.length===3?d.map((_,i)=>'index '+i):0,cell:40,width:w})};
  function draw(){const p=SVL.run(A.value,B.value),ops=['grid',A.value,B.value],w=Math.min(320,RD.width(out)-28);$('sv-lab-code').textContent='grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])\ngrid'+A.value+B.value;btn.textContent=shown?'Hide the result':'Show the result';btn.setAttribute('aria-pressed',shown);
    out.innerHTML=p.map((t,i)=>{const h='<b>'+(i?(i>1?'then ':'after ')+RD.esc(ops[i]):'grid')+'</b>';if(!shown&&i)return '<div class="wait">'+h+'<p class="sv-nest">shape ?, strides ?, offset ?<br>storage: the same or a new one ?</p></div>';if(t.error)return '<div class="bad">'+h+'<p class="sv-nest">'+RD.esc(t.error)+'</p></div>';
      return '<div'+(t.shares?'':' class="new"')+'>'+h+'<dl><dt>shape</dt><dd>'+sup(t.shape)+'</dd><dt>strides</dt><dd>'+sup(t.stride)+'</dd><dt>offset</dt><dd>'+t.offset+'</dd><dt>contiguous</dt><dd>'+(t.contiguous?'yes':'no')+'</dd><dt>storage</dt><dd>'+(i?(t.shares?"grid's, nothing copied":'its own, '+4*t.store.length+' bytes'):'6 numbers, 24 bytes')+'</dd></dl>'+pic(t,w)+root.SVF.walk({W:w,store:t.store,pos:t.pos,own:!t.shares})+'</div>'}).join('')}
  [A,B].forEach(s=>s.addEventListener('change',draw));btn.addEventListener('click',()=>{shown=!shown;draw()});draw();RD.onRender(draw);RD.onResize(draw);
})(typeof window!=='undefined'?window:globalThis);
