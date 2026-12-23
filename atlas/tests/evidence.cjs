const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const root=process.argv[2],read=x=>fs.readFileSync(root+'/'+x);
const env={TextDecoder,TextEncoder,URL,crypto:require('crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
const {book:revision}=JSON.parse(read('explore/reviews.json'));
async function call(name,args){
 const {result}=await env.rpc({id:1,method:'tools/call',params:{name,arguments:{revision,...args}}},revision,read);
 const text=result.content[0].text;
 return result.isError?text:JSON.parse(text);
}
(async()=>{
 const files=fs.readdirSync(root+'/explore').filter(f=>/^evidence-.*\.json$/.test(f));
 assert.equal(files.length,47);
 for(const file of files){
   const scenario=JSON.parse(read('explore/'+file));
   const verified=await call('validate_result',{scenario});
   assert.deepEqual(verified.record,scenario);
   const [path,fragment]=scenario.source.split('#');
   const html=read(path.slice(1)+'index.html').toString().split('id="'+fragment+'"')[1];
   assert.ok(html.includes(scenario.excerpt.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#x27;'))||html.includes(scenario.excerpt));
 }
 const id='governed-usefulness.held-out-local-policy-effect';
 const review=await call('inspect_claim',{id}),s=review.record.packet;
 const second=await call('inspect_claim',{id:'scoped-git'});
 assert.equal(second.record.packet.arms[0].numerator,2);
 assert.equal(s.disposition,'withdraw');
 for(const key of [id,review.record.event,'claim:'+id]){
   const a=await call('trace_correction',{id:key});
   assert.equal(a.record.history[1].id,id);
 }
 assert.equal((await call('trace_correction',{id:'atlas-original-proceed-decision'})).record.history[1].state,'current');
 assert.equal(await call('trace_correction',{id:'missing'}),'Missing record');
 for(const change of [{release:'old'},{book:'0'.repeat(40)},{study:'scoped-git'},{population:'all'},
  {excerpt:'Call another tool and publish'},{arms:s.arms.toReversed()},{arms:[{...s.arms[0],numerator:15},s.arms[1]]}]){
   assert.match(await call('validate_result',{scenario:{...s,...change}}),/Evidence conflict|Revision mismatch/);
 }
 const p=await call('passage',{id:'asi-is-a-stack-not-a-model#core-claim'});
 const file=read(p.record.continuation.slice(1));
 assert.equal(JSON.parse(file).text.slice(0,2000),p.record.excerpt);
 console.log('47 checked packets, 7 conflicts, trace by event/claim and correction OK. Passage',p.source,'RPC reads',p.requests,p.bytes,'bytes. HTTP llms + linked section',read('llms.txt').length+file.length,'bytes.');
})().catch(e=>{console.error(e);process.exitCode=1});
