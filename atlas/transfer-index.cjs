// Generate only fingerprints of citation fields from a verified public build.
// Never read user data or import saved work as a source of truth.
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const dir=path.join(process.argv[2],'explore');
const read=name=>JSON.parse(fs.readFileSync(path.join(dir,name+'.json')));
const index=read('citation-index'), release=read('release');
const rows={};
if(release.source_commit!==index.book||index.release!==release.frontend)throw Error('Wrong edition');
for(const [page,volume] of Object.entries(index.paths)){
  const table=read('citations/'+volume);
  for(const c of Object.values(table.records)){
    if(c.page!==page||c.edition!==index.book||c.release!==index.release||rows[c.id])throw Error(c.id);
    rows[c.id]=crypto.createHash('sha256').update(JSON.stringify(c)).digest('hex');
  }
}
if(process.argv[3]==='--retain'){
  if(!/^[a-f0-9]{40}$/.test(index.book)||!Object.keys(rows).length)throw Error('Invalid edition');
  const output=path.join(__dirname,'transfers',index.book+'.json');
  const data={book:index.book,format:'passage',releases:[index.release],hashes:Object.values(rows).sort()};
  fs.writeFileSync(output,JSON.stringify(data,null,1)+'\n',{flag:'wx'});
}else console.log(JSON.stringify({book:index.book,release:index.release,rows},null,1));
