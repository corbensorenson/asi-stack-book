// Shared public controls for the browser, local client and offline distribution.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {execFileSync}=require('node:child_process'),{createHash}=require('node:crypto');

function controls(root){
 const read=file=>fs.readFileSync(path.join(root,file));
 const catalog=JSON.parse(read('explore/operations.json'));
 const revision=catalog.book;
 const cli=body=>JSON.parse(execFileSync(process.execPath,[path.join(root,catalog.client),root],
   {input:JSON.stringify(body)})).result;
 assert.match(revision,/^[0-9a-f]{40}$/);
 assert.equal(createHash('sha256').update(read(catalog.client)).digest('hex'),catalog.sha256);
 assert.deepEqual(cli({jsonrpc:'2.0',id:0,method:'tools/list'}).tools,catalog.tools);
 assert.equal(catalog.tools.length,7);
 const cases=[];
 function run(name,args,expected){
   const request={jsonrpc:'2.0',id:1,method:'tools/call',params:{name,arguments:args}};
   const reply=cli(request), text=reply.content[0].text;
   assert.equal(!!reply.isError,!!expected,name+' '+text.slice(0,120));
   if(expected)assert.equal(text,expected);
   const record=expected?null:JSON.parse(text);
   if(record)assert.equal(record.revision,revision);
   cases.push({request,reply});
   return record?.record;
 }
 const id='asi-is-a-stack-not-a-model#core-claim';
 const first=run('search',{query:id});assert(first.some(x=>x.id===id));
 for(const query of ['concept:attention-head','source:attention','scifact-release-replay.zip','no-match-916533']){
   const records=run('search',{query,revision});
   if(query==='no-match-916533')assert.equal(records.length,0);
 }
 const claim=run('inspect_claim',{revision,id:'governed-usefulness.held-out-local-policy-effect'});
 assert(claim.id.includes('governed-usefulness'));
 const passage=run('passage',{id,revision});
 assert.equal(passage.citation.id,id);assert.equal(passage.citation.edition,revision);
 assert(passage.excerpt.length>40);
 assert.equal(run('trace_correction',{revision}).history.length,2);
 const kit=run('prepare_replay',{revision,id:'scifact-release-replay.zip'});
 assert.match(kit.sha256,/^[0-9a-f]{64}$/);
 if(fs.existsSync(path.join(root,kit.path)))assert.equal(createHash('sha256').update(read(kit.path)).digest('hex'),kit.sha256);
 const scenario=run('compare_checkpoints',{revision,first:'google/gemma-3-12b-pt',second:'google/gemma-4-12B-it',tokens:8192,retention:'bounded'});
 assert.equal(scenario.tokens,8192);
 assert.deepEqual(run('validate_result',{revision,scenario}),scenario);
 run('search',{revision:'0'.repeat(40),query:id},'Revision mismatch');
 run('validate_result',{revision,scenario:{...scenario,tokens:8193}},'Invalid scenario');
 run('passage',{revision,id:'asi-is-a-stack-not-a-model#not-a-heading'},'Missing record');
 assert.equal(new Set(cases.map(x=>x.request.params.name)).size,7);
 console.log('Seven local tools, eleven successful calls and three expected refusals');
 return cases;
}
module.exports=async function verify(p,root){
 const cases=controls(root);
 await p.waitForSelector('#tool-name');
 for(const {request,reply} of cases){
   const result=await p.evaluate(async body=>rpc(body,trustedEdition.book,async file=>{
     const r=await fetch(asiMount+'/'+file);
     if(!r.ok)throw Error('Missing '+file);
     return r.arrayBuffer();
   }),request);
   assert.deepEqual(result.result,reply,request.params.name);
 }
 for(const name of ['search','passage','inspect_claim','trace_correction','prepare_replay','compare_checkpoints']){
   await p.selectOption('#tool-name',name);
   await p.click('#tool-form button[type=submit]');
   await p.locator('#tool-status').filter({hasText:'Completed locally'}).waitFor();
   assert.equal(JSON.parse(await p.innerText('#tool-result')).revision,cases[5].request.params.arguments.revision);
 }
 await p.click('#tool-follow');
 await p.click('#tool-form button[type=submit]');
 await p.locator('#tool-status').filter({hasText:'Completed locally'}).waitFor();
 const wrong=JSON.parse(await p.inputValue('#tool-input'));wrong.scenario.tokens++;
 await p.fill('#tool-input',JSON.stringify(wrong));
 await p.click('#tool-form button[type=submit]');
 await p.locator('#tool-status').filter({hasText:'Invalid scenario'}).waitFor();
 assert(await p.isHidden('#tool-result'));
 console.log('All 14 replies matched in browser. All seven forms and a changed-input rejection passed.');
};
if(require.main===module)controls(process.argv[2]);
