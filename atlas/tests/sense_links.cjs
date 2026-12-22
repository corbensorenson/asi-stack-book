const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const [root]=process.argv.slice(2),read=path=>fs.readFileSync(root+'/'+path);
const env={TextDecoder,TextEncoder,URL,crypto:require('crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
const d=JSON.parse(read('explore/seek.json')),links=new Map();
let count=0;
for(const [key,slot] of Object.entries(d.intents.clarify)){
 const [gap,rows]=JSON.parse(read('explore/senses/'+slot+'.json')).entries[key];
 assert.ok(gap.includes('?')&&rows.length>=2,key);
 assert.equal(new Set(rows.map(r=>r[2])).size,rows.length);
 for(const row of rows){links.set(JSON.stringify([row[6]||row[0],row[2]]),row);count++}
}
(async()=>{
 let errors=[];
 for(const r of links.values()){
   const url=r[2];
   const id=r[6]||r[0],name=r[5]||'passage';
   const p=await env.rpc({id:1,method:'tools/call',params:{name,arguments:{id,revision:d.book}}},d.book,read);
   if(p.result?.isError||!p.result||JSON.parse(p.result.content[0].text).source!==url)errors.push([url,id,p.result?.content[0].text.slice(0,70)]);
 }
 console.log(count,links.size,'failures',errors.length,errors.slice(0,4));
 assert.equal(errors.length,0);
})().catch(e=>{console.error(e);process.exitCode=1});
