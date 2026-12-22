// File lookup supplies expectations from the very same compiled edition.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {chromium}=require('playwright');
const [site,base,expectations]=process.argv.slice(2);
assert.equal(new URL(base).hostname,'127.0.0.1');
const read=file=>fs.readFileSync(site+'/'+file);
const revision=JSON.parse(read('agent-index.json')).source_commit;
const env={TextDecoder,TextEncoder,URL,crypto:require('node:crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
(async()=>{
 const cases=JSON.parse(fs.readFileSync(expectations));
 assert.equal(cases.length,Number(process.argv[5]||91));
 const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
  const page=await browser.newPage(),errors=[];
  await page.route('**/*',r=>r.request().url().startsWith(base)?r.continue():(errors.push(r.request().url()),r.abort()));
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(base+'explore/search/');
  await page.waitForFunction(()=>!!document.querySelector('#ask').onsubmit);
  for(const [id,{q,links,note,scope}] of cases.entries()){
   const reply=await env.rpc({id,method:'tools/call',params:{name:'search',arguments:{query:q,revision}}},revision,read);
   assert.ok(!reply.result.isError);
   const result=JSON.parse(reply.result.content[0].text);
   const view=await page.evaluate(async q=>{
    const form=document.querySelector('#ask'),status=document.querySelector('#search-status');
    form.elements.question.value=q;form.requestSubmit();
    const start=performance.now();
    while(status.textContent.startsWith('Looking')){
     if(performance.now()-start>20000)throw Error('Search did not finish');
     await new Promise(resolve=>setTimeout(resolve,5));
    }
    return {notice:status.textContent,urls:Array.from(document.querySelectorAll('#hits h2 a'),a=>a.getAttribute('href')).slice(0,2)};
   },q);
   assert.deepEqual(view.urls,links,q);
   assert.deepEqual(result.record.slice(0,2).map(r=>r.url),links,q);
   if(scope==='question'){
    assert.equal(result.limit,note,q);
    assert.ok(view.notice===note||view.notice.startsWith(note+' · '),q+' '+view.notice);
   }else{
    if(scope==='reading')assert.ok(!result.limit.includes('?')&&!view.notice.includes('?'),q);
    assert.ok(!result.limit.startsWith('No ')&&!view.notice.startsWith('No '),q);
   }
  }
  assert.deepEqual(errors,[]);
  console.log('All',cases.length,'development questions agreed on links and notices in the file, browser and agent clients.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
