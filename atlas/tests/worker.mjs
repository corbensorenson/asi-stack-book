import assert from 'node:assert/strict';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const [js,store]=process.argv.slice(2);
const edition=JSON.parse(fs.readFileSync(store+'/edition.json'));
const worker=(await import(pathToFileURL(js))).default;
const blob=new Map();
const BUCKET={async get(k,{range:{offset,length}}){
  if(!blob.has(k))blob.set(k,fs.readFileSync(store+'/'+k.slice(5)));
  return new Response(blob.get(k).subarray(offset,offset+length));
}};
const revision=edition.book;
const call=(p,body)=>worker.fetch(new Request('https://test.invalid/'+p,body?{method:'POST',body:JSON.stringify(body)}:{}),{BUCKET});
const rpc=async(name,params,fail=false)=>{
 const res=await call('mcp',{jsonrpc:'2.0',id:1,method:'tools/call',params:{name,arguments:params}});
 const {result}=await res.json();
 assert.ok(result&&!!result.isError===fail,name);
 return fail?null:JSON.parse(result.content[0].text);
};
const pair={revision,first:'google/gemma-3-12b-pt',second:'google/gemma-4-12B-it',tokens:8192,retention:'bounded'};
const c=await rpc('compare_checkpoints',pair);
await rpc('validate_result',{revision,scenario:c.record});
c.record.rows[0].applications++;
await rpc('validate_result',{revision,scenario:c.record},true);
await rpc('search',{query:'How do I compare Gemma models?'});
await rpc('passage',{revision,id:'unit-19#parameter-history-reader'});
await rpc('trace_correction',{revision});
await rpc('inspect_claim',{revision,id:'forecast-1'});
await rpc('prepare_replay',{revision,id:'scifact-release-replay.zip'});
await rpc('trace_correction',{revision:'stale'},true);
await rpc('passage',{revision,id:'../../private'},true);
await rpc('search',{query:'any',notes:'private'},true);
assert.equal((await call('_stage/'+edition.blocks[0],{})).status,404);
console.log('7 read-only operations and negative controls passed.');
for(const [name,status] of [['explore',308],['explore/notebook',308],['Agent-index.json',404],['missing.json',404],['no-such.html',404],['_edition/old/index.html',409],['reader/first-lesson',200]]){
 assert.equal((await call(name)).status,status,name)
}
const initial=await call('agent-index.json');
assert.equal(initial.headers.get('Cache-Control'),'private, no-cache');
assert.equal(initial.headers.get('X-Atlas-Release'),edition.id);
assert.equal((await worker.fetch(new Request('https://test.invalid/agent-index.json',{headers:{'If-None-Match':initial.headers.get('etag')}}),{BUCKET})).status,304);
for(const BUCKET of [{async get(){return null}},{async get(){return new Response('damaged')}}]){
 const r=await worker.fetch(new Request('https://test.invalid/agent-index.json'),{BUCKET});assert.equal(r.status,503);
}
let count=0,downloads=0;
for(const [path,row]of Object.entries(edition.files)){
 const wire=path.split('/').map(encodeURIComponent).join('/');
 for(const prefix of path.startsWith('explore/')||path==='404.html'?['']:['','latest/']){
   const r=await call(prefix+wire);
   assert.equal(r.status,200,path);
   assert.equal(createHash('sha256').update(Buffer.from(await r.arrayBuffer())).digest('hex'),row[4],path);
   assert.equal(r.headers.get('Content-Type').split(';')[0],row[3],path);
   if(/\.(?:py|zip)$/.test(path)){assert.ok(r.headers.get('Content-Disposition').includes(path.split('/').pop()));downloads++}
   if(path.endsWith('.html')&&!prefix){
     const raw=await call('_edition/'+edition.id+'/'+wire);
     assert.equal(raw.headers.get('Content-Type'),'application/octet-stream');
     assert.equal(createHash('sha256').update(Buffer.from(await raw.arrayBuffer())).digest('hex'),row[4],path);
   }
   count++;
 }
}
console.log(count,'full Worker routes reproduced with local object ranges');

console.log(downloads,'named downloads and all original HTML verified');
