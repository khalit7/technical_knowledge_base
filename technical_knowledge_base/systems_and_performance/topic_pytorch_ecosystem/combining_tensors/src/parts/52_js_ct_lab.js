// "Try it": the shapes of a + b, worked out here. CTL.add(a, b) is compared with PyTorch 2.16.0 for every pair by lesson2/check_lab.mjs (lab.json).
(function(root){
  const SHAPES=[[],[1],[2],[3],[4],[8],[1,8],[8,1],[2,3],[2,1],[3,1],[4,1],[2,4],[2,1,3],[2,4,1],[2,4,3]],sup=s=>'('+s.join(', ')+(s.length===1?',':'')+')',prod=s=>s.reduce((x,y)=>x*y,1);
  const add=(a,b)=>{const n=Math.max(a.length,b.length),pad=s=>[...Array(n-s.length).fill(null),...s],A=pad(a),B=pad(b),shape=[],cols=[];let error='';
    for(let k=n-1;k>=0;k--){const p=A[k]===null?1:A[k],q=B[k]===null?1:B[k];let say='equal';if(p!==q){if(p===1)say='a: 1 is stretched to '+q;else if(q===1)say='b: 1 is stretched to '+p;else{say=p+' and '+q+': refused';if(!error)error='RuntimeError: The size of tensor a ('+p+') must match the size of tensor b ('+q+') at non-singleton dimension '+k}}shape[k]=p===1?q:p;cols[k]={a:A[k],b:B[k],say,bad:/refused/.test(say)}}
    return error?{error,cols}:{shape,cols,both:cols.some(c=>c.say[0]==='a')&&cols.some(c=>c.say[0]==='b')}};
  root.CTL={SHAPES,add};
  if(typeof document==='undefined'||!root.RD)return;
  const $=id=>document.getElementById(id),A=$('ct-op1'),B=$('ct-op2'),out=$('ct-lab-out'),btn=$('ct-show');if(!A)return;let shown=false;
  const opt=s=>SHAPES.map((x,i)=>'<option value="'+i+'"'+(sup(x)===s?' selected':'')+'>'+sup(x)+'</option>').join('');A.innerHTML=opt('(8,)');B.innerHTML=opt('(8, 1)');
  const size=v=>v===null?'<td class="n add">1</td>':'<td class="n">'+v+'</td>';
  function draw(){const a=SHAPES[+A.value],b=SHAPES[+B.value],r=add(a,b);btn.textContent=shown?'Hide the answer':'Show the answer';btn.setAttribute('aria-pressed',shown);
    if(!shown){out.innerHTML='<p class="ct-nest">a has the shape '+sup(a)+', b has the shape '+sup(b)+'. a + b: ?</p>';return}
    const n=r.cols.length;out.innerHTML=(n?'<div class="tw"><table class="ct-t ct-al"><tbody><tr><th>a</th>'+r.cols.map(c=>size(c.a)).join('')+'</tr><tr><th>b</th>'+r.cols.map(c=>size(c.b)).join('')+'</tr><tr><th>rule</th>'+r.cols.map(c=>'<td class="n'+(c.bad?' no':'')+'">'+c.say+'</td>').join('')+'</tr>'+(r.error?'':'<tr class="on"><th>result</th>'+r.shape.map(v=>'<td class="n"><b>'+v+'</b></td>').join('')+'</tr>')+'</tbody></table></div>':'')+
      (r.error?'<pre class="ct-code ct-err">'+RD.esc(r.error)+'</pre>':'<p><b>a + b has the shape '+sup(r.shape)+'</b>. Elements: '+prod(a)+' in a, '+prod(b)+' in b, '+prod(r.shape)+' in the result.'+(r.both?' <b>Both were stretched</b>, so the result has more elements than either. Sometimes that is wanted. In a loss it is nearly always a mistake.':'')+'</p>')+(r.cols.some(c=>c.a===null||c.b===null)?'<p class="ct-cap">A grey 1 in italics: this size was missing and counts as 1.</p>':'')}
  [A,B].forEach(s=>s.addEventListener('change',draw));btn.addEventListener('click',()=>{shown=!shown;draw()});draw();
})(typeof window!=='undefined'?window:globalThis);
