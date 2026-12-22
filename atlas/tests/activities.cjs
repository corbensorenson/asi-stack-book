const {chromium}=require('playwright'),fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const [base,site]=process.argv.slice(2),read=k=>fs.readFileSync(site+'/'+k),d=JSON.parse(read('explore/seek.json'));
const env={TextDecoder,TextEncoder,URL,crypto:require('crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
if(d.routesWire)env.unpackSearch(d);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 const page=await b.newPage({viewport:{width:1280,height:900}}),errors=[];
 page.setDefaultTimeout(7000);
 page.on('pageerror',e=>errors.push(e.message));
 await page.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
 try{
 for (const [id,title,url] of d.activitiesIndex){
   const r=await env.rpc({id:1,method:'tools/call',params:{name:'passage',arguments:{id,revision:d.book}}},d.book,read);
   assert.ok(!r.result.isError,id);assert.equal(JSON.parse(r.result.content[0].text).record.url,url);
   await page.goto(base+'explore/search/');
   await page.locator('#question').fill(id);
   await page.locator('#question').press('Enter');
   const link=page.locator('#hits h2 a').first();
   assert.equal(await link.getAttribute('href'),url);
   await link.click();await page.waitForURL(new URL(url,base).href);
   if(url.includes('#'))await page.locator('#'+url.split('#')[1]).first().waitFor({state:'attached'});
   async function change(control,result,action){
     const t=page.locator(result);await t.waitFor();
     const snapshot=await t.innerHTML();
     if(action==='range')await page.locator(control).first().evaluate(e=>{e.value=e.value===e.max?e.min:e.max;e.dispatchEvent(new Event('input',{bubbles:true}))});
     if(action==='check')await page.locator(control).first().check();
     if(action==='type')await page.locator(control).fill('Gemma');
     await page.waitForFunction(([sel,v])=>document.querySelector(sel).innerHTML!==v,[result,snapshot],{timeout:5000});
   }
   if(id==='activity:memory')await change('#tokens','#kvResult','range');
   if(id==='activity:catalog')await change('#search','#allrows','type');
   if(id==='activity:depth')await change('#blocksOnly','#chartWrap','check');
   if(id==='activity:loop')await change('#loopResult input','#loopResult','range');
   console.log(id,url);
 }
 console.log('Exceptions',errors);assert.deepEqual(errors,[]);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
