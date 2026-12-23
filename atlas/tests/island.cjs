// Exercise the exact Worker with a loopback bucket. No request may leave the reader.
const fs=require('node:fs'), assert=require('node:assert/strict'), http=require('node:http');
const {pathToFileURL}=require('node:url'), {createHash}=require('node:crypto');
const {chromium}=require('playwright');
const {migrateLink,readExport,exportHTML}=require('../web/move.js');
const [folder]=process.argv.slice(2);
const read=n=>fs.readFileSync(folder+'/'+n),hash=b=>createHash('sha256').update(b).digest('hex');
const edition=JSON.parse(read('objects/edition.json'));
const blocks=new Map();
const BUCKET={get(key,{range:{offset,length}}){
  const digest=key.slice(5);assert(edition.blocks.includes(digest));
  if(!blocks.has(key)){const b=read('objects/'+digest);assert.equal(hash(b),digest);blocks.set(key,b)}
  return new Response(blocks.get(key).subarray(offset,offset+length));
}};
const old='https://corbensorenson.github.io/asi-stack-book/';
(async()=>{
 const app=(await import(pathToFileURL(folder+'/stage/dist/server/index.js'))).default;
 let origin,requests=[];
 const fetchLocal=(path,method='GET')=>app.fetch(new Request(origin+path,{method}),{BUCKET});
 const server=http.createServer(async(req,res)=>{
   requests.push(req.url);
   const response=await fetchLocal(req.url,req.method);
   res.writeHead(response.status,Object.fromEntries(response.headers));
   res.end(Buffer.from(await response.arrayBuffer()));
 });
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 origin='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE,args:['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']});
 try {
   const {files,book}=await (await fetchLocal('/explore/moves.json')).json();
   assert.equal(book,edition.book);
   let paths=0,anchors=0;
   for(const [path,ids] of Object.entries(files)){
     assert(Object.hasOwn(edition.files,path),path);
     for(const prefix of ['','latest/']){
       const target=prefix+path+'?x=1&x=2&next=%2F%2Fbad.invalid';
       assert.equal(migrateLink(old+target,files,origin).url,new URL('/'+target,origin).href);
       paths++;
       for(const id of ids){
       const r=migrateLink(old+prefix+path+'#'+encodeURIComponent(id),files,origin);
       assert(r&&!r.review,path+'#'+id);anchors++;
       }
     }
   }
   assert(paths>=15034 && anchors>70000);
   assert(migrateLink(old+'#unknown',files,origin).review);
   for(const text of ['https://example.org/','https://corbensorenson.github.io.invalid/asi-stack-book/',old+'//invalid/',old+'missing.html',old+'%2F',old+'../index.html','javascript:alert(1)'])
     assert.equal(migrateLink(text,files,origin),null);
   assert.deepEqual(readExport('<A HREF="abc?a=1&amp;b=2">x</A>'),['abc?a=1&b=2']);
   assert(!exportHTML([{url:origin,title:'<img src=x>'}]).includes('<img'));
   console.log(paths,'original and latest routes,',anchors,'fragment mappings verified');
   const js='explore/book.js',key=edition.files[js][4];
   for(const [path,ok] of [['/'+js,false],['/'+js+'?asset='+key,true],['/'+js+'?asset=old',false],['/?asset='+key,false],['/explore/collections.json',false]]){
     const h=(await fetchLocal(path)).headers;
     assert.equal(h.get('cache-control').includes('immutable'),ok,path);
     assert(h.get('cache-control').includes('private'));
   }
   const p=await browser.newPage({viewport:{width:390,height:844},acceptDownloads:true});
   p.setDefaultTimeout(8000);
   const outside=[],errors=[],violations=[];
   p.on('request',r=>{if(!r.url().startsWith(origin+'/')&&!r.url().startsWith('blob:'))outside.push(new URL(r.url()).hostname)});
   p.on('pageerror',e=>errors.push(e.message));
   p.on('console',m=>{if(/Content Security Policy|violates the following/i.test(m.text()))violations.push(m.text().slice(0,120))});
   const stamp='synthetic_private_marker';
   await p.goto(origin+'/explore/move/');
   await p.waitForFunction(()=>!document.querySelector('#convert').disabled);
   await p.fill('#old-links',old+'?a=1&a=2#the-asi-stack\n'+old+'?a=1&a=2#the-asi-stack\n'+old+'missing.html');
   await p.click('#convert');
   assert.equal(await p.locator('#moved a').count(),1);
   assert.equal(await p.locator('#moved a').getAttribute('href'),origin+'/?a=1&a=2#the-asi-stack');
   await p.setInputFiles('#old-file',{name:'bookmarks.html',mimeType:'text/html',buffer:Buffer.from(
     '<img src="https://bad.invalid/'+stamp+'"><a href="https://bad.invalid/">Other</a>\n'+
     '<DT><A HREF="'+old+'latest/papers/?q='+stamp+'&amp;p=2" ICON="https://bad.invalid/icon">secret title</A>')});
   const dl=p.waitForEvent('download');await p.click('#export-links');
   const saved=fs.readFileSync(await (await dl).path(),'utf8');
   assert.deepEqual(readExport(saved),[origin+'/latest/papers/?q='+stamp+'&p=2']);
   assert(!/bad.invalid|secret title/.test(saved));
   assert(!requests.some(url=>url.includes(stamp)));
   for(const url of ['/','/explore/reference/','/appendices/B_glossary.html','/training/guide.html','/inference/guide.html','/explore/library/list-04.html','/products/evidence-registry/knowledge-graph/','/architecture/','/explore/agents/','/explore/notes/','/explore/kits/','/explore/search/','/explore/train/','/appendices/A_source_matrix.html']){
     const res=await p.goto(origin+url);
     assert.equal(res.status(),200,url);
     assert.match(res.headers()['content-security-policy'],/connect-src 'self'/);
     await p.evaluate(()=>document.fonts.ready);
     assert.equal(await p.locator('a[href^="http"]:not([href^="'+origin+'"])').count(),0,url);
   }
   const first=p.locator('a[data-reference]:visible').first();
   await first.press('Enter');await p.locator('dialog.source-address').waitFor();
   assert((await p.locator('dialog.source-address textarea').inputValue()).startsWith('https://'));
   await p.keyboard.press('Escape');
   assert.deepEqual(outside,[]);assert.deepEqual(errors,[]);assert.deepEqual(violations,[]);
   const repeat=js=>requests.filter(x=>x.startsWith('/explore/'+js+'?asset=')).length;
   assert.equal(repeat('book.js'),1);assert.equal(repeat('menu.css'),1);
   console.log('15 pages including conversion, reference dialog and exported bookmarks. Zero outside requests. Reused pinned scripts and styles.');
   console.log(requests.length,'local requests,',requests.filter(x=>x.includes('?asset=')).length,'versioned assets');
 }finally{await browser.close();server.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
