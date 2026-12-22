// Compare every file-client continuation with both read-only agent operations.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const [root,expected]=process.argv.slice(2);
const read=file=>fs.readFileSync(root+'/'+file);
const revision=JSON.parse(read('agent-index.json')).source_commit;
const env={TextDecoder,TextEncoder,URL,crypto:require('node:crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
async function call(name,args){
  const reply=await env.rpc({id:1,method:'tools/call',params:{name,arguments:args}},revision,read);
  assert(!reply.result.isError,JSON.stringify(args));
  return JSON.parse(reply.result.content[0].text);
}
(async()=>{
  const entries=JSON.parse(fs.readFileSync(expected));
  for(const item of entries){
    const {record}=await call('search',{revision,query:item.id});
    assert.equal(record.length,1);
    assert.equal(record[0].url,item.continuation);
    const {name,arguments:args}=record[0].follow;
    assert.equal(name,'passage');
    const follow=await call(name,args);
    for(const [k,v] of Object.entries(item))assert.equal(follow.record[k],v,item.id);
  }
  console.log(entries.length,'registry searches and follow-ups agreed with file lookup');
})().catch(e=>{console.error(e);process.exitCode=1});
