// File lookup supplies expectations from the very same compiled edition.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {chromium}=require('playwright');
const [site,base,expectations]=process.argv.slice(2);
assert.equal(new URL(base).hostname,'127.0.0.1');
const read=file=>fs.readFileSync(site+'/'+file);
const revision=JSON.parse(read('agent-index.json')).source_commit;
// Expected unframed inputs derive from the test templates, independently of the resolver.
const extract=q=>q.replace(/^(?:We will describe it to our team\.|Could you please help us with the following request\?) /,'')
                 .replace(/ (?:I want to show this to my colleagues|This is for the reading group)\.$/,'');
const env={TextDecoder,TextEncoder,URL,crypto:require('node:crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
(async()=>{
 const cases=JSON.parse(fs.readFileSync(expectations));
 assert.equal(cases.length,Number(process.argv[5]||25));
 const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
  const page=await browser.newPage(),errors=[];
  await page.route('**/*',r=>r.request().url().startsWith(base)?r.continue():(errors.push(r.request().url()),r.abort()));
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(base+'explore/search/');
  await page.waitForFunction(()=>!!document.querySelector('#ask').onsubmit);
  async function lookup(q,id){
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
   return {view,urls:result.record.slice(0,2).map(r=>r.url),notice:result.limit};
  }
  for(const [id,{q,links,note}] of cases.entries()){
   const {view,urls,notice}=await lookup(q,id);
   assert.deepEqual(view.urls,links,q);
   assert.deepEqual(urls,links,q);
   const core=extract(q);
   if(core!==q){
     const plain=await lookup(core,cases.length+id);
     assert.deepEqual({view,urls,notice},plain,q);
   }
   if(note==='No matching record.'){
     assert.deepEqual(links,[],q);
     assert.match(notice,/^No matching record\b/,q+' '+notice);
     assert.match(view.notice,/^No matching record\b/,q+' '+view.notice);
   }else if(note.startsWith('No ')){
     assert.ok(notice.startsWith(note),q+' '+notice);
     assert.ok(view.notice.startsWith(note),q+' '+view.notice);
   }
  }
  assert.equal(cases.filter(c=>extract(c.q)!==c.q).length,18);
  assert.deepEqual(errors,[]);
  console.log(cases.length,'contexts checked across browser, file and agent, including',cases.filter(c=>extract(c.q)!==c.q).length,'standalone frames');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
