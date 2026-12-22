// Check exact agent continuations against registry text and the old graph name.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=process.argv[2],read=name=>fs.readFileSync(root+'/'+name);
const revision=JSON.parse(read('agent-index.json')).source_commit;
const env={TextEncoder,TextDecoder,URL,crypto:require('node:crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
const call=async(name,args)=>{
 const r=await env.rpc({id:1,method:'tools/call',params:{name,arguments:{revision,...args}}},revision,read);
 if(r.result.isError)throw Error(r.result.content[0].text);
 return JSON.parse(r.result.content[0].text);
};
(async()=>{
 const records=JSON.parse(read('products/evidence-registry/citation-current.json')).passages;
 assert.equal(records.length,77);
 for(const item of records){
   const id='reading:'+item.id,found=await call('search',{query:id});
   assert.equal(found.record.length,1);
   const {follow,scope}=found.record[0];
   assert.equal(follow.arguments.id,id);
   assert.equal(follow.arguments.revision,revision);
   assert.equal(follow.name,'passage');
   const opened=await call(follow.name,follow.arguments);
   assert.equal(opened.source,'/'+item.url);
   assert.equal(opened.record.continuation,opened.source);
   assert.equal(opened.record.excerpt,item.summary);
   assert.equal(opened.record.id,id);
   assert.equal(opened.record.node.id,'evidence_passage:'+item.id);
   assert.equal(opened.limit,scope);
   assert.ok(scope.endsWith(item.limit));
   const graph=await call('passage',{id:opened.record.node.id});
   assert.deepEqual(graph.record.node,opened.record.node);
 }
 const file='explore/seek.json';
 await assert.rejects(env.verifiedRead(file,revision,k=>k===file?Buffer.concat([read(k),Buffer.from(' ')]):read(k)),/Changed input/);
 // Exercise the portable branch even if the host has a native base64 method.
 vm.runInNewContext('Uint8Array.prototype.toBase64=undefined',env);
 for(let n=1;n<=33;n++){
   const bytes=Buffer.from(Array.from({length:n},(_,i)=>i*253));
   assert.equal(env.digestBase64(Array.from(bytes)),bytes.toString('base64'));
 }
 console.log(records.length,'agent follow-ups match the source, scope and graph. Altered bytes rejected. Portable encoding checked.');
})().catch(e=>{console.error(e);process.exitCode=1});
