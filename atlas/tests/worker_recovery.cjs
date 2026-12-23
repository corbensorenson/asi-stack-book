// Exercise the retained Worker and the real download page across browser restarts.
// Bind loopback only. No external requests, credentials or existing browser state.
const {chromium}=require('playwright');
const {createHash}=require('node:crypto');
const {createServer}=require('node:http');
const {readFileSync}=require('node:fs');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const folder=process.argv[2];
const read=name=>readFileSync(folder+'/'+name);
const digest=data=>createHash('sha256').update(data).digest('hex');
const edition=JSON.parse(read('objects/edition.json'));
const candidate=JSON.parse(read('candidate.json'));
const entry='stage/dist/server/index.js';
assert.equal(digest(read(entry)),candidate.worker);
assert.equal(digest(read('objects/edition.json')),candidate.directory);
const blocks=new Map();
const BUCKET={get(key,{range:{offset,length}}){
  assert.match(key,/^book\/[0-9a-f]{64}$/);
  if(!blocks.has(key)){
    const block=read('objects/'+key.slice(5));
    assert.equal(digest(block),key.slice(5));
    blocks.set(key,block);
  }
  return new Response(blocks.get(key).subarray(offset,offset+length));
}};

(async()=>{
  const {default:worker}=await import(pathToFileURL(folder+'/'+entry));
  const get=(path,store=BUCKET)=>worker.fetch(new Request('https://book.invalid/'+path),{BUCKET:store});
  const {records}=await (await get('explore/downloads.json')).json();
  const kit=records.filter(x=>x.path.endsWith('.zip')).sort((a,b)=>b.bytes-a.bytes)[0];
  const chapter='chapters/asi-is-a-stack-not-a-model.html';
  const failures=[],outside=[];
  let denyCitations=true,cut=true,broken=0,complete=0,outages=0;
  const server=createServer(async(req,res)=>{
    try{
      assert.equal(req.method,'GET');
      const path=new URL(req.url,'http://127.0.0.1').pathname.slice(1);
      const deny=denyCitations && path==='explore/citation-index.json';
      if(deny)outages++;
      const result=await get(path,deny?{get(){throw Error('unavailable')}}:BUCKET);
      if(deny)assert.equal(result.status,503);
      const bytes=Buffer.from(await result.arrayBuffer());
      const headers=Object.fromEntries(result.headers);
      if(result.ok)assert.equal(headers['x-atlas-release'],edition.id);
      if(path===kit.path){
        assert.equal(digest(bytes),kit.sha256);
        assert.match(headers['content-disposition'],/^attachment/);
        headers['accept-ranges']='none';
        headers.connection='close';
      }
      res.writeHead(result.status,{...headers,'content-length':bytes.length});
      if(path===kit.path && cut){
        broken++;
        const socket=res.socket;
        res.write(bytes.subarray(0,Math.floor(bytes.length/2)),()=>socket.destroy());
      }else{
        if(path===kit.path)complete++;
        res.end(bytes);
      }
    }catch(e){failures.push(e.message);res.destroy()}
  });
  await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
  const base='http://127.0.0.1:'+server.address().port+'/';
  try{
    for(const interrupt of [true,false]){
      cut=interrupt;
      const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
      try{
        const p=await b.newPage({serviceWorkers:'block',acceptDownloads:true,javaScriptEnabled:interrupt});
        p.setDefaultTimeout(12000);
        await p.route('**/*',r=>{
          if(r.request().url().startsWith(base))return r.continue();
          outside.push(new URL(r.request().url()).hostname);
          return r.abort();
        });
        if(interrupt)await p.addInitScript(()=>{
          Object.defineProperty(navigator,'clipboard',{value:{writeText:async()=>{
            throw new DOMException('Disabled','NotAllowedError');
          }}});
        });
        const response=await p.goto(base+chapter+'?q=local-test-only#core-claim');
        assert.equal(response.status(),200);
        assert.ok(await p.locator('#core-claim').isVisible());
        if(interrupt){
          await p.locator('.u-menu summary').first().click();
          await p.getByRole('button',{name:'Copy page link',exact:true}).click();
          await p.getByText(base+chapter+'#core-claim',{exact:true}).first().waitFor();
          assert.ok(outages>0,'No citation outage exercised');
          const controls=p.locator('#core-claim .atlas-actions button');
          assert.match(await p.innerText('#reading-tools'),/Citation data unavailable/);
          assert.equal(await controls.count(),0);
          assert.ok((await p.innerText('#core-claim')).length>100);
          await p.keyboard.press('Escape');
          denyCitations=false;
          await p.getByRole('button',{name:'Reload citations',exact:true}).click();
          await controls.first().waitFor({state:'attached'});
          assert.ok(await controls.count()>0);
          assert.equal(new URL(p.url()).hash,'#core-claim');
          console.log('Citation outage preserved text, withheld actions and restored them on retry');
        }
        await p.goto(base+'explore/kits/');
        const a=p.locator('a[href="/'+kit.path+'"]').first();
        const download=p.waitForEvent('download');
        await a.click();
        const d=await download;
        const error=await d.failure();
        assert.equal(!!error,interrupt);
        if(!error)assert.equal(digest(readFileSync(await d.path())),kit.sha256);
        console.log(b.version(),interrupt?'truncated response rejected':'script-free retry in new browser verified',kit.bytes);
      }finally{await b.close()}
    }
    assert.deepEqual(failures,[]);
    assert.deepEqual(outside,[]);
    assert.ok(broken>0 && complete===1);
    console.log('Read through citation outage. Copy fallback omitted query. No outside requests.');
  }finally{server.closeAllConnections();server.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
