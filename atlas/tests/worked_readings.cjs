// Check real deep links and normal unexpanded exercises without reading search state.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const [base,site,entries,observations,engine='chromium']=process.argv.slice(2);
const paths=JSON.parse(fs.readFileSync(entries)),read=f=>fs.readFileSync(site+'/'+f);
assert.equal(new URL(base).hostname,'127.0.0.1');
async function inspect(page,path){
  const destination=new URL(path+'--worked',base);
  await page.goto(destination.href,{waitUntil:'load'});
  const view=()=>page.evaluate(id=>{
    const section=document.getElementById(id);
    const all=Array.from(section.querySelectorAll('details[id^=note-]'));
    const own=all.filter(d=>d.closest('section')===section);
    return [own.length,own.filter(d=>d.open&&d.querySelector('summary').getClientRects().length).length,
            all.filter(d=>!own.includes(d)&&d.open).length];
  },path.split('#')[1]);
  const [n,seen,nested]=await view();
  assert.ok(n>0&&n===seen&&!nested,path+' '+[n,seen,nested]);
  await page.evaluate(h=>location.hash=h,path.split('#')[1]);
  await page.waitForFunction(()=>!document.querySelector(':target > details[id^=note-][open]'),null,{timeout:3000});
  assert.deepEqual(await view(),[n,0,0],path);
  return n;
}
(async()=>{
 const browser=await require('playwright')[engine].launch(engine==='chromium'?{executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE}:{});
 try{
  const page=await browser.newPage({viewport:{width:390,height:844}}),errors=[];
  page.setDefaultTimeout(9000);
  await page.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  page.on('pageerror',e=>errors.push(e.message));
  if(observations){
   const queries=JSON.parse(fs.readFileSync(observations));
   const c={TextEncoder,TextDecoder,URL,crypto:require('node:crypto').webcrypto};
   vm.runInNewContext(read('explore/tools.js').toString(),c);
   const revision=JSON.parse(read('agent-index.json')).source_commit;
   await page.goto(base+'explore/search/');
   for(const {row:id,q,links,canonical} of queries){
     const a=await c.rpc({id,method:'tools/call',params:{name:'search',arguments:{query:q,revision}}},revision,read);
     const hits=JSON.parse(a.result.content[0].text).record;
     assert.deepEqual(hits.slice(0,2).map(r=>r.url),links);
     assert.ok(hits.some(r=>r.section_url===canonical&&r.url===canonical+'--worked'));
     await page.fill('#question',q);await page.press('#question','Enter');
     await page.waitForFunction(()=>!document.querySelector('#search-status').textContent.startsWith('Looking'));
     assert.deepEqual(await page.locator('#hits h2 a').evaluateAll(as=>as.slice(0,2).map(a=>a.getAttribute('href'))),links,q);
     assert.ok(await page.locator('#hits a').evaluateAll((as,url)=>as.some(a=>a.getAttribute('href')===url&&a.textContent==='Try it first'),canonical));
   }
   console.log(queries.length,'questions matched file, browser and agent results and practice destinations');
  }
  let n=0;
  for(const path of Object.keys(paths)) n+=await inspect(page,path);
  console.log(engine,Object.keys(paths).length,'worked views',n,'open notes and return to practice',errors.length,'page errors');
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
