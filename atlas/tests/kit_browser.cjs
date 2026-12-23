const fs=require('fs'),vm=require('vm'),{chromium}=require('playwright'),assert=require('assert/strict');
const [base,root]=process.argv.slice(2);
const read=k=>fs.readFileSync(root+'/'+k),load=k=>JSON.parse(read(k));
const env={TextEncoder,TextDecoder,URL,crypto:require('crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
const files=load('explore/downloads.json'),revision=files.book;
async function invoke(name,args){
 const obj=await env.rpc({id:2,method:'tools/call',params:{name,arguments:{...args,revision}}},revision,read);
 assert.ok(!obj.result.isError,obj.result.content[0].text.slice(0,120));
 return JSON.parse(obj.result.content[0].text)
}
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
 const p=await b.newPage({viewport:{width:390,height:844}}),errors=[],requests=[];
 p.on('pageerror',e=>errors.push(e.message));
 await p.route('**/*',r=>{
   const u=r.request().url();if(!u.startsWith(base)||u.includes('?')||u.includes('#'))requests.push(u);
   return u.startsWith(base)?r.continue():r.abort();
 });
 await p.goto(base+'explore/search/');
 await p.waitForFunction(()=>!!document.querySelector('#ask').onsubmit);
 await p.check('#ask input[value=leads]');
 async function browser(q){
   return p.evaluate(async q=>{
     const form=document.querySelector('#ask'),status=document.querySelector('#search-status');
     form.elements.question.value=q;form.requestSubmit();
     while(status.textContent.startsWith('Looking'))await new Promise(r=>setTimeout(r,5));
     return {links:[...document.querySelectorAll('#hits h2 a')].map(a=>a.getAttribute('href')),text:status.textContent};
   },q)
 }
 const byName=new Map();
 for(const f of files.records){
   const url='/explore/kits/index.html#'+f.anchor;
   const id='kit:'+f.anchor.slice(5);
   byName.set(f.title,[...(byName.get(f.title)||[]),url]);
   const s=await invoke('search',{query:id});
   assert.equal(s.record[0].url,url);
   const detail=await invoke('passage',{id});
   assert.equal(detail.record.path,f.path);assert.equal(detail.record.sha256,f.sha256);
   assert.equal((await browser(id)).links[0],url);
 }
 for(const [name,urls]of byName){
   const got=await browser(name);
   const tool=(await invoke('search',{query:name})).record.map(r=>r.url);
   for(const url of urls)assert.ok(got.links.includes(url)&&tool.includes(url),name)
 }
 console.log('File cards and aliases',files.records.length,byName.size);
 for(const q of ['Tell me about memory','Can I get some help with transfer?','What about withdrawal?','How does approval work here?']){
   const view=await browser(q),result=await invoke('search',{query:q});
   assert.ok(view.text.includes('?')&&view.links.length>=2,q);
   assert.equal(JSON.stringify(view.links),JSON.stringify(result.record.map(r=>r.url)));
   console.log(q,view.links.length,view.text);
 }
 console.log('Search requests outside local static paths',requests);
 assert.equal(requests.length,0);
 for(const f of files.records.filter(f=>f.title==='compare.py')){
   await p.goto(base+'explore/kits/index.html#'+f.anchor);
   const t=p.locator('#'+f.anchor);
   assert.equal(await t.locator('a').first().getAttribute('href'),'/'+f.path);
   assert.ok((await t.innerText()).includes(f.sha256));
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
 }
 assert.deepEqual(errors,[]);
 console.log('Responsive file detail and disambiguation passed')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
