// Execute the actual generated module against local immutable byte ranges.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const [folder,out]=process.argv.slice(2);
const read=f=>fs.readFileSync(folder+'/'+f);
const {default:worker}=await import(pathToFileURL(folder+'/stage/dist/server/index.js'));
const edition=JSON.parse(read('objects/edition.json')),manifest=JSON.parse(read('site/explore/manifest.json'));
const cache=new Map(),digest=b=>createHash('sha256').update(b).digest('hex');
const BUCKET={get(k,{range:{offset,length}}){
  if(!cache.has(k))cache.set(k,read('objects/'+k.slice(5)));
  return new Response(cache.get(k).subarray(offset,offset+length));
}};
const call=(path,method='GET',headers={},store=BUCKET)=>worker.fetch(new Request('https://test.invalid/'+path,{method,headers}),{BUCKET:store});
const rows=['path,sha256,bytes,type,disposition'],errors=[];
const paths=Object.keys(manifest.files).concat('explore/manifest.json');
const raw='_edition/'+edition.id+'/';
const one=async name=>{
 const key=name.replace(/^latest\//,''),info=edition.files[key];
 const hash=info[4],size=manifest.files[name]?.[1]??read('site/'+name).length;
 const path=name.split('/').map(encodeURIComponent).join('/');
 for(const prefix of ['','asi-stack-book/']){
   const route=prefix+path;
   const res=await call(route),head=await call(route,'HEAD');
   assert.equal(res.status,200);assert.equal(head.status,200);
   assert.equal(digest(Buffer.from(await res.arrayBuffer())),hash);
   assert.equal(head.body,null);
   for(const h of ['etag','content-type','x-book-revision','x-atlas-release','content-disposition','x-robots-tag'])assert.equal(res.headers.get(h),head.headers.get(h));
   assert.equal(res.headers.get('etag'),'"'+hash+'"');
   assert.equal(res.headers.get('x-book-revision'),edition.book);
   assert.equal(res.headers.get('x-atlas-release'),edition.id);
   assert.ok(res.headers.get('content-type').startsWith(info[3]));
   assert.match(res.headers.get('x-robots-tag'),/noindex/);
   if(name.endsWith('.zip'))assert.match(res.headers.get('content-disposition'),/attachment/);
   if(!prefix){
     const bytes=await call(raw+path);
     assert.equal(bytes.headers.get('content-type'),'application/octet-stream');
     assert.equal(digest(Buffer.from(await bytes.arrayBuffer())),hash);
     assert.equal((await call(route,'GET',{'If-None-Match':'"'+hash+'"'})).status,304);
   }
 }
 const disposition=name!==key?'latest':name.startsWith('explore/archive/')?'archive':name.endsWith('.html')?'reading':'resource';
 rows.push([name,hash,size,info[3],disposition].join(','));
};
for(let i=0;i<paths.length;i+=8){
 await Promise.all(paths.slice(i,i+8).map(name=>one(name).catch(e=>errors.push([name,e.message.slice(0,180)]))));
 if(errors.length>=20)break;
}
fs.writeFileSync(out+'/worker.csv',rows.join('\n')+'\n');
fs.writeFileSync(out+'/worker-errors.json',JSON.stringify(errors));
console.log('Worker routes',rows.length-1,'failed',errors.length,errors.slice(0,2));
assert.equal(errors.length,0);
for(const [x,n] of [['%ZZ',400],['x%5Cy',400],['_edition/invalid/index.html',409],['missing.dat',404],['not-a-page',404],['explore?keep=1',308],['reader/first-lesson',200],['asi-stack-book/reader/first-lesson.html?x=1',200]]){
 const r=await call(x);assert.equal(r.status,n,x);
 if(n===308)assert.ok(r.headers.get('location').endsWith('/explore/?keep=1'));
}
for(const method of ['DELETE','PATCH','POST','PUT'])assert.equal((await call('index.html',method)).status,405);
for(const get of [()=>null,()=>new Response('bad'),()=>{throw Error()}])assert.equal((await call('index.html','GET',{},{get})).status,503);
assert.equal((await call('_stage/'+edition.blocks[0],'POST')).status,404);
console.log('Both prefixes, raw edition, HEAD, ETags, method limits, missing, broken and overloaded storage OK.');
