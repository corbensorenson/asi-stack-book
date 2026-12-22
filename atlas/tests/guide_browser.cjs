const fs=require('fs'),vm=require('vm'),e={TextDecoder,TextEncoder,URL,crypto:require('crypto').webcrypto},root=process.argv[2]+'/',{chromium}=require('playwright'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(root+f),d=JSON.parse(read('explore/seek.json'));
vm.runInNewContext(read('explore/tools.js','').toString(),e);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 const base=process.argv[3];
 try{
 const p=await browser.newPage({viewport:{width:390,height:844}});
 let errors=[],n=0;
 p.on('pageerror',e=>errors.push(e.message));
 await p.route('**/*',route=>route.request().url().startsWith(base)?route.continue():route.abort());
 for(const [,,row] of d.guides.concat(d.architecture)){
 const obj=await e.rpc({id:1,method:'tools/call',params:{name:'passage',arguments:{id:row[0],revision:d.book}}},d.book,read);
 assert.ok(!obj.result.isError,obj.result.content[0].text.slice(0,80));
 const result=JSON.parse(obj.result.content[0].text);assert.equal(result.record.id,row[0]);assert.equal(result.source,row[2]);
 if(row[3]==='Guide'){
   await p.goto(new URL(row[2],base).href);
   assert.equal(await p.locator('h1').innerText(),row[1]);
   assert.equal(await p.locator('details.reading').count(),result.record.sources.length);
   await p.evaluate(()=>document.querySelectorAll('details.reading').forEach(x=>x.open=true));
   const overflow=await p.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
   if(overflow>1)errors.push([row[0],overflow]);
   n++;
 }
 }
 console.log({guides:n,essays:d.architecture.length,errors});assert.deepEqual(errors,[]);
 } finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
