// ---- Reading: fill the recorded outputs (from window.VD, generated from src/raw/) into the page ----
(function(){
  const V=window.VD,$=id=>document.getElementById(id),put=(id,t)=>{const e=$(id);if(e)e.textContent=t};
  put('vm-args',V.host.args+'\n'+V.host.version);
  put('vm-pci',V.vmid.pci);
  put('vm-virtio',V.vmid.virtio.split('\n').map(l=>l.replace(/ features .*/,'')).join('\n'));
  put('vm-intr',V.vmid.interrupts);
  put('vm-clk',V.vmid.clocksource);
  put('vm-steal',String(V.vmid.steal[0]));
})();
