// Exercise actual quoted lookups, including questions that resemble requests
// for evidence. Use origin URLs from the frozen book directory as the oracle.
const {chromium}=require('playwright');
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const [site,base]=process.argv.slice(2);
assert.equal(new URL(base).hostname,'127.0.0.1');
const read=name=>fs.readFileSync(site+'/'+name);
const revision=JSON.parse(read('agent-index.json')).source_commit;
const env={TextDecoder,TextEncoder,URL,crypto:require('node:crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
const cases=[];
for(const file of fs.readdirSync(site+'/explore/addresses').sort()){
 if(!file.endsWith('.json'))continue;
 for(const [q,rows] of Object.entries(JSON.parse(read('explore/addresses/'+file)).questions)){
   if(q.length<=318)cases.push({query:cases.length%2?'"'+q+'"':'“'+q+'”',urls:rows.slice(0,2).map(r=>r[2])});
 }
}
assert(cases.length>0);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
   const page=await browser.newPage();
   await page.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
   await page.goto(base+'explore/search/');
   await page.waitForFunction(()=>!!document.querySelector('#ask').onsubmit);
   const seen=await page.evaluate(async questions=>{
     const result=[],form=document.querySelector('#ask'),status=document.querySelector('#search-status');
     for(const q of questions){
       form.elements.question.value=q;
       form.requestSubmit();
       while(status.textContent.startsWith('Looking'))await new Promise(resolve=>setTimeout(resolve,2));
       result.push([...document.querySelectorAll('#hits h2 a')].slice(0,2).map(a=>a.getAttribute('href')));
     }
     return result;
   },cases.map(c=>c.query));
   for(const [id,{query,urls}] of cases.entries()){
     assert.deepEqual(seen[id],urls,query);
     const params={name:'search',arguments:{query,revision}};
     const {result}=await env.rpc({id,method:'tools/call',params},revision,read);
     assert(!result.isError);
     assert.deepEqual(JSON.parse(result.content[0].text).record.slice(0,2).map(r=>r.url),urls,query);
   }
   await page.selectOption('select[name=collection]','Model');
   await page.locator('#ask').evaluate(f=>f.requestSubmit());
   await page.getByRole('button',{name:'Search all collections'}).waitFor();
   assert.equal(await page.locator('#hits h2 a').count(),0);
   console.log(cases.length,'quoted questions resolved in Chromium and RPC. Collection constraint honored.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
