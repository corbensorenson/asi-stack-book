// Test header decisions only. Use original private bytes in both cases.
// No network, generated Worker files, changed directories or publishing.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
const {site,pages,listed,worker}=JSON.parse(fs.readFileSync(0));
const read=name=>fs.readFileSync(process.argv[2]+'/'+name);
const code=read('stage/dist/server/index.js');
assert.equal(createHash('sha256').update(code).digest('hex'),worker);
const raw=read('objects/edition.json').toString().trim();
const edition=JSON.parse(raw);
const src=code.toString(),prefix='const edition='+raw+';';
assert(src.startsWith(prefix+'\nconst pending={};'));
assert([undefined,false].includes(edition.index));
const indexed=new Set(listed);
const cache=new Map();
const BUCKET={get(key,{range:{offset,length}}){
  assert.match(key,/^book\/[0-9a-f]{64}$/);
  if(!cache.has(key)){
    if(cache.size>=8)cache.delete(cache.keys().next().value);
    cache.set(key,read('objects/'+key.slice(5)));
  }
  return new Response(cache.get(key).subarray(offset,offset+length));
}};
globalThis.fetch=()=>{throw Error('External request forbidden')};
for(const index of [false,true]){
  const script=index?'const edition='+JSON.stringify({...edition,index})+';'+src.slice(prefix.length):src;
  const {default:service}=await import('data:text/javascript;base64,'+Buffer.from(script).toString('base64'));
  let checked=0, allowed=0;
  async function check(path,canIndex=false,status=200){
    const url=new URL(path,site);
    assert.equal(url.origin,new URL(site).origin);
    const res=await service.fetch(new Request(url,{method:'HEAD'}),{BUCKET});
    assert.equal(res.status,status,path);
    assert.equal(res.headers.get('X-Robots-Tag'),canIndex?null:'noindex, nofollow',path);
    assert.equal(res.headers.get('X-Atlas-Release'),edition.id);
    checked++;
  }
  for(const page of pages){
    // Other current HTML still relies on the page-level exclusion tested in Python.
    const current=page!=='404.html'&&!page.startsWith('explore/archive/');
    await check(page,index&&current);
    if(indexed.has(page)){
      assert(current);
      if(index)allowed++;
      await check('latest/'+page);
      await check('asi-stack-book/'+page);
      await check('_edition/'+edition.id+'/'+page);
    }
  }
  await check('missing-page-control.html',false,404);
  await check('explore/release.json');
  assert.equal(allowed,index?listed.length:0);
  console.log(index?'Simulated indexing':'Private',checked,'header checks,',allowed,'listed pages eligible');
}
