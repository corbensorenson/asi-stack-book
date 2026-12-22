const vm=require('vm'),assert=require('assert/strict'),fs=require('fs'),path=require('path');
const root=process.argv[2],read=f=>fs.readFileSync(path.join(root,f)),load=f=>JSON.parse(read(f));
const revision=load('agent-index.json').source_commit,env={TextDecoder,TextEncoder,URL,crypto:require('crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
const used=new Set(),errors=[];
async function invoke(name,args,expect,reader=read){
 const {result}=await env.rpc({id:1,method:'tools/call',params:{name,arguments:args}},revision,reader);
 const msg=result.content[0].text;
 if(expect){assert.ok(result.isError,name);assert.equal(msg,expect);errors.push(expect);return}
 assert.ok(!result.isError,msg);used.add(name);return JSON.parse(msg);
}
async function follow(query){
 const first=(await invoke('search',{query})).record[0];assert.ok(first,query);
 const r=await invoke(first.follow.name,first.follow.arguments);
 assert.equal(r.record.id,first.id);assert.ok(r.record.url&&r.record.kind&&r.record.provenance&&r.limit);return r.record;
}
(async()=>{
 for(let j=0;j<2;j++){
   const files=new Set();
   let bytes=0;
   const result=await invoke('search',{query:'Where would a new experiment need to record the training cost?'},null,file=>{
     assert.ok(!files.has(file),file);files.add(file);
     const data=read(file);bytes+=data.byteLength;return data;
   });
   assert.ok(files.has('explore/seek.json'));
   assert.equal(result.bytes,bytes);assert.equal(result.requests,files.size);
 }
 const rows=load('explore/directory.json').rows;
 const decisions=load('products/evidence-registry/support-review.json');
 for(const [key,expected] of Object.entries(decisions)){
   const actual=await follow('claim:'+key);
   assert.equal(actual.limit,expected.scope);
   assert.equal(actual.finding,expected.reason);
   assert.equal(actual.state,expected.effective);
   assert.equal(actual.original_sha256,expected.sha256);
 }
 for(const type of ['Claim','Proof','Case','Study','Run','Source','Evidence passage','Paper']){
   const r=rows.find(x=>type==='Evidence passage'?x[0].startsWith('evidence_passage:'):x[3]===type);
   await follow(r[0]);
 }
 for(const q of ['forecast-1','gemma-budget','scifact','parity-start','prefix-length-cost','atlas-corrected-decision','Shaw','ARXIV:2509.22445','ext_shaw_transformer_mdl_2026','2509.22445'])await follow(q);
 for(const r of load('explore/frontier.json').records){
   const record=await follow(rows.some(x=>x[0]==='study:'+r.id)?'study:'+r.id:r.id);
   assert.equal(record.finding,r.finding);assert.equal(record.test,r.test);
 }
 const t=await follow('rankfold-neuralfold-and-artifact-compression#compressed-artifact-admission-lifecycle');
 assert.ok(t.truncated&&t.tables&&load(t.continuation).text.startsWith(t.excerpt));
 const history=await invoke('trace_correction',{revision});assert.equal(history.record.history[1].state,'current');
 const kit=await invoke('prepare_replay',{revision,id:'scifact-release-replay.zip'});
 assert.equal(require('crypto').createHash('sha256').update(read(kit.record.path)).digest('hex'),kit.record.sha256);
 const c=(await invoke('compare_checkpoints',{revision,first:'google/gemma-3-12b-pt',second:'google/gemma-4-12B-it',tokens:8192,retention:'bounded'})).record;
 assert.deepEqual((await invoke('validate_result',{revision,scenario:c})).record,c);
 c.rows[0].applications++;await invoke('validate_result',{revision,scenario:c},'Invalid scenario');
 await invoke('passage',{id:t.id},'Revision mismatch');
 await invoke('search',{query:'x',revision:'0'.repeat(40)},'Revision mismatch');
 await invoke('passage',{id:'unknown:x',revision},'Missing record');
 await invoke('inspect_claim',{id:'parity-start',revision},'Unsupported operation');
 await invoke('search',{query:'x'},'Transport failure',()=>{throw Error()});
 for(const edit of [d=>delete d.book,d=>d.book='0'.repeat(40),d=>d.rules=[]]){
   await invoke('search',{query:'x'},'Changed input',f=>{if(!f.endsWith('seek.json'))return read(f);const d=load(f);edit(d);return Buffer.from(JSON.stringify(d))});
 }
 assert.ok((await invoke('search',{query:'failure modes'})).record.length>=2);
 assert.equal((await invoke('search',{query:'not-a-real-thing#notice-skill'})).record.length,0);
 assert.equal(used.size,7);console.log(JSON.stringify({operations:[...used],errors,revision,frontier:22}));
})().catch(e=>{console.error(e);process.exitCode=1});
