// One-time conversion from a verified, restored reader. Only release IDs and
// fingerprints leave the recovery folder. No browser or personal files are read.
// node atlas/transfer-history.cjs RESTORED_READER atlas/transfers
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const assert=require('node:assert/strict');
const [root,out]=process.argv.slice(2);
const read=name=>JSON.parse(fs.readFileSync(path.join(root,'explore',name+'.json')));
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
for(const name of ['history','history-v6','history-preview','history-v9','history-v11','history-v29','history-v31']){
  const h=read(name),rows=new Set(),releases=[h.release,...(h.compatible||[])];
  const format=name==='history'?'location':name==='history-v6'?'display':'passage';
  // The private reader also verified this preview against its integrated copy.
  if(name==='history-preview')releases.push('ecf5e9f10637f06053c76100dc9c092426676c4e1437b0c0c2c1112997cbb0b1');
  for(const [page,p] of Object.entries(h.pages)){
    if(format==='passage'){
      const volume=Object.values(p.entries)[0].id.split('#')[0];
      const table=read('citations/'+name.slice(8)+'-'+volume);
      for(const [heading,r] of Object.entries(table.records)){
        assert(r.page===page && r.heading===heading && r.edition===h.previous && r.release===h.release);
        const e=p.entries[heading];
        assert(e.id===r.id && e.section===r.section && e.packet===r.packet_sha256);
        rows.add(hash(r));
      }
      continue;
    }
    for(const [heading,e] of Object.entries(p.entries)){
      for(const source of new Set([p.old.source,p.old.bookmarkSource].filter(Boolean))){
        const key=[page,heading,p.old.unit,source,e.title];
        if(format==='location')rows.add(hash(key));
        else if(e.display)rows.add(hash([...key,...e.display]));
      }
    }
  }
  assert(rows.size>0 && /^[0-9a-f]{40}$/.test(h.previous));
  fs.writeFileSync(path.join(out,h.previous+'.json'),JSON.stringify({
    book:h.previous,format,releases,hashes:[...rows].sort()
  },null,1)+'\n');
  console.log(name,rows.size,releases.length);
}
