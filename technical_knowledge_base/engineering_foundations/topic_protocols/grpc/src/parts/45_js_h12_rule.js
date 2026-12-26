// The rule of the live box, without any page (lesson12/check_rule.mjs compares it with the protobuf library on 1,500 random messages).
(function(root){
  const varint=v=>{const o=[];do{const b=v%128;v=Math.floor(v/128);o.push(b+(v?128:0))}while(v);return o};
  // the app's contract: text = 1, priority = field. Returns the fields that are written: [{field, kind, parts: [{what, bytes}]}]
  function write(text,field,value){const F=[],t=[...new TextEncoder().encode(text)];if(t.length)F.push({field:1,kind:2,parts:[{what:'tag',bytes:varint(1*8+2)},{what:'length',bytes:varint(t.length)},{what:'text',bytes:t}]});if(value)F.push({field,kind:0,parts:[{what:'tag',bytes:varint(field*8)},{what:'value',bytes:varint(value)}]});return F}
  const flat=F=>F.flatMap(f=>f.parts.flatMap(p=>p.bytes));
  // the model's contract: text = 1, max_pieces = 2; everything else is skipped by its kind
  function read(B){let i=0;const num=()=>{let v=0,m=1,b;do{b=B[i++];v+=(b%128)*m;m*=128}while(b>127);return v},r={text:'',max_pieces:0,skipped:[]};while(i<B.length){const t=num(),field=Math.floor(t/8),kind=t%8;if(kind===2){const n=num(),s=B.slice(i,i+n);i+=n;if(field===1)r.text=new TextDecoder().decode(new Uint8Array(s));else r.skipped.push(field)}else{const v=num();if(field===2)r.max_pieces=v;else r.skipped.push(field)}}return r}
  root.H12R={write,flat,read,varint};if(typeof module!=='undefined')module.exports=root.H12R;
})(typeof window!=='undefined'?window:globalThis);
