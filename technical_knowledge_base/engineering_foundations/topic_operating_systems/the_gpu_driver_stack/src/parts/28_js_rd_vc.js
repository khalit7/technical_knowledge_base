// ---- Reading, section 3 (updated 2026-12-31 to NVIDIA's table of 2026-11-11): will it run? NVIDIA's compatibility rules and forward-compatibility matrix (CUDA Compatibility, Table 3) ----
// Two checks: is the driver new enough (cases 1 to 3), and does the program hold code for the card. A package cuda-compat that the program finds replaces the host's libcuda, so an unsupported one spoils a pair that would run without it.
(function(){
  const out=document.getElementById('vc-out');if(!out)return;
  // driver branch -> the CUDA version it was released with (450 and 525: the minimum drivers for 11.x and 12.x)
  const DRV=[[450,'11.0'],[525,'12.0'],[535,'12.2'],[570,'12.8'],[580,'13.0'],[590,'13.1'],[595,'13.2'],[610,'13.3'],[615,'13.4'],[620,'13.5']];
  const RT=['11.8','12.2','12.4','12.6','12.8','12.9','13.0','13.1','13.2','13.3','13.4','13.5'];
  const COLS=[535,570,580,590,595,610,615,620];
  const M={'13.5':'CXCXCCCN','13.4':'CCCCCCNX','13.3':'CCCCCNXX','13.2':'CCCCNXXX','13.1':'CCCNXXXX','13.0':'CCNXXXXX','12.9':'CCXXXXXX','12.8':'CNXXXXXX','12.6':'CXXXXXXX','12.5':'CXXXXXXX','12.4':'CXXXXXXX','12.3':'CXXXXXXX','12.2':'NXXXXXXX'};
  const MIN={11:450,12:525,13:580};
  const v=s=>s.split('.').map(Number),cmp=(a,b)=>{a=v(a);b=v(b);return a[0]-b[0]||a[1]-b[1]};
  const $=id=>document.getElementById(id);
  $('vc-drv').innerHTML=DRV.map(d=>'<option value="'+d[0]+'"'+(d[0]===590?' selected':'')+'>'+d[0]+' (came out with CUDA '+d[1]+')</option>').join('');
  $('vc-rt').innerHTML=RT.map(r=>'<option'+(r==='13.2'?' selected':'')+'>'+r+'</option>').join('');
  function cell(r,b){const row=M[r];const i=COLS.indexOf(b);if(!row||i<0)return null;return row[i]}
  function verdict(){const b=+$('vc-drv').value,D=DRV.find(d=>d[0]===b)[1],R=$('vc-rt').value,gpu=$('vc-gpu').value,code=$('vc-code').value,compat=$('vc-compat').value==='yes';
    const c=cell(R,b),pkg='cuda-compat-'+R.replace('.','-'),old=D.split('.')[0],same=v(R)[0]===v(D)[0],min=MIN[v(R)[0]];
    const kase=cmp(R,D)<=0?1:same&&b>=min?2:3,helps=gpu==='dc'&&c==='C';
    const none='The driver is new enough, but the program holds no code for this card: "no kernel image is available". Take a build that holds it, or compile for your card (nvcc -arch=sm_...).';
    // the host's own libcuda
    const plain=()=>{
      if(kase===3)return['bad','Case 3: '+(same?'driver '+b+' is below '+min+', the smallest one for '+v(R)[0]+'.x':'the first number is higher than the driver\'s')+'. Error 35. '+(helps?'The package '+pkg+' would help here, or a newer driver.':'Take '+(same?'':'a program made for CUDA '+old+'.x, or ')+'a newer driver.')+(gpu==='dc'?'':' The package cuda-compat is not for GeForce cards.')];
      if(code==='none')return['bad','Case '+kase+'. '+none];
      if(kase===1)return['ok','Case 1: '+R+' is not newer than the driver\'s '+D+', and there is '+(code==='sass'?'finished code':'PTX, which the driver translates')+' for the card. No limits.'];
      if(code==='ptx')return['bad','Case 2: the driver is new enough to start it, but it cannot translate the newer PTX, and there is no finished code for the card. Compile it for your card (nvcc -arch=sm_...), or take a newer driver.'];
      return['mid','Case 2: the same first number, and '+b+' is not below '+min+'. There is finished code for the card. Calls of functions that need a newer driver fail (error 36).']};
    let r;
    if(!compat)r=plain();
    else if(helps)r=code==='none'?['bad','The package '+pkg+' is permitted here. '+none]:['ok','The package '+pkg+' brings a newer libcuda, which can talk to the kernel module '+b+' (forward compatibility).'+(code==='ptx'?' It can also translate the PTX.':'')];
    else{const p=plain();r=['bad','Remove the package: its libcuda replaces the host\'s. '+(gpu==='dc'?'NVIDIA does not support '+pkg+' with driver '+b+'.':'On a GeForce card every CUDA call then ends with error 804.')+' <b>Without the package:</b> '+(p[0]==='bad'?'does not run either. ':p[0]==='ok'?'runs. ':'runs, with limits. ')+p[1]]}
    out.className='verdict '+(r[0]==='ok'?'ok':r[0]==='bad'?'bad':'');
    out.innerHTML='<b>'+(r[0]==='ok'?'Runs.':r[0]==='bad'?'Does not run.':'Runs, with limits.')+'</b> '+r[1]}
  ['vc-drv','vc-rt','vc-gpu','vc-code','vc-compat'].forEach(id=>$(id).addEventListener('change',verdict));
  verdict();
})();
