// ---- Section A3: recorded outputs ----
(function(){
  const D=window.CT_DATA,E=RD.esc,$=id=>document.getElementById(id);
  const sec=(t,h)=>{const i=t.indexOf('### '+h);if(i<0)return '';const j=t.indexOf('\n### ',i+4);return t.slice(t.indexOf('\n',i)+1,j<0?undefined:j)};
  // section 3
  $('rd-upper').textContent=D.mini_upper;
  const it=D.image_txt;
  $('rd-copyup').textContent=sec(it,'first and second').trim();
  $('rd-cu1').textContent=D.copyup[0].toFixed(1);$('rd-cu2').textContent=D.copyup[1].toFixed(1);
  [['rd-cu1b',D.copyup[0].toFixed(1)],['rd-cu2b',D.copyup[1].toFixed(1)]].forEach(([k,v])=>{if($(k))$(k).textContent=v});
  {const m=/create a new file: ([\d.]+) ms/.exec(D.image_txt);if($('rd-tnew'))$('rd-tnew').textContent=m?m[1]:'?'}
  $('rd-image').textContent='$ docker history kb-os-cont:1   (size, build step; newest first)\n'+sec(it,'docker history').trim()+'\n\n$ docker diff   (a container that wrote /work/new.txt and deleted /etc/motd)\n'+sec(it,'docker diff').trim();
})();
