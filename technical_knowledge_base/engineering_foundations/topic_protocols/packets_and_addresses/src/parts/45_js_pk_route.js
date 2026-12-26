// The longest match, without any page: used by the live box and, in node, by lesson1/check_route.mjs, which compares it with Linux.
(function(root){
  const num=s=>{const m=/^\s*(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\s*$/.exec(s);if(!m)return null;const p=m.slice(1).map(Number);return p.some(x=>x>255)?null:((p[0]<<24|p[1]<<16|p[2]<<8|p[3])>>>0)};
  const dot=n=>[24,16,8,0].map(s=>n>>>s&255).join('.'),bits=n=>n.toString(2).padStart(32,'0'),mask=k=>k?(0xffffffff<<(32-k))>>>0:0;
  // 'default' or 'a.b.c.d/k'; {net, k} or {err}
  function range(s){s=s.trim();if(/^(default|0\.0\.0\.0\/0)$/i.test(s))return {net:0,k:0,name:'default'};
    const [a,b,c]=s.split('/'),n=num(a||'');if(n===null)return {err:'"'+s+'" does not begin with an address of four numbers from 0 to 255'};if(b===undefined||c!==undefined||!/^\d{1,2}$/.test(b)||+b>32)return {err:'"'+s+'" needs a slash and a number from 0 to 32 behind the address'};
    const k=+b,net=(n&mask(k))>>>0;if(net!==n)return {err:'the range of '+s+' begins at '+dot(net)+', so write '+dot(net)+'/'+k};return {net,k,name:k?dot(net)+'/'+k:'default'}}
  // table: [range as text..]; {rows: [{k, name, fits, same}], win: index or -1} or {err}
  function route(table,address){const a=num(address);if(a===null)return {err:'An address has four numbers from 0 to 255 with dots between them.'};const top=a>>>24;
    if(top===127||top>=224||top===0)return {err:'Addresses that begin with '+top+' have a special use, and a computer does not send them by this table. Take one that begins with 1 to 223, but not 127.'};
    const rows=[],seen={};for(const t of table){const r=range(t);if(r.err)return {err:'In the table: '+r.err+'.'};if(seen[r.name])return {err:'In the table: '+r.name+' stands there twice. Keep one of the two lines.'};seen[r.name]=1;
      const x=(a^r.net)>>>0;let same=0;while(same<32&&!(x>>>(31-same)&1))same++;rows.push({k:r.k,net:r.net,name:r.name,fits:same>=r.k,same})}
    let win=-1;rows.forEach((r,i)=>{if(r.fits&&(win<0||r.k>rows[win].k))win=i});return {address:a,rows,win}}
  // two ranges: inside, apart or equal
  function clash(s,t){const a=range(s),b=range(t);if(a.err||b.err)return {err:(a.err||b.err)+'.'};const k=Math.min(a.k,b.k),meet=((a.net^b.net)&mask(k))>>>0===0;return {a,b,meet,equal:meet&&a.k===b.k,small:a.k>=b.k?a:b,big:a.k>=b.k?b:a,count:2**(32-Math.max(a.k,b.k)),end:r=>dot((r.net|~mask(r.k))>>>0),dot}}
  root.PKR={route,clash,range,num,dot,bits};
})(typeof window!=='undefined'?window:globalThis);
