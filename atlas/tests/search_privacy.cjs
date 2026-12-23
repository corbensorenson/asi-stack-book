// Run against a loopback edition with a synthetic marker, never a real question.
const assert=require('node:assert/strict'),{randomBytes}=require('node:crypto');
const engines=require('playwright'),base=process.argv[2];
assert.equal(new URL(base).hostname,'127.0.0.1');
async function verify(name){
 const browser=await engines[name].launch(name==='chromium'?{executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE}:{});
 const token='private'+randomBytes(10).toString('hex'),attempts=[],issues=[];
 const address=base+'explore/search/';
 try{
   for(const js of [false,true]){
     const page=await browser.newPage({javaScriptEnabled:js});
     page.on('pageerror',e=>issues.push(e.message));
     page.on('websocket',()=>issues.push('socket'));
     await page.route('**/*',async route=>{
       const r=route.request(),u=new URL(r.url());
       const fields=[r.url(),JSON.stringify(await r.allHeaders()),r.postData()||''];
       const asset=/^\/explore\/[\w.-]+\.(?:js|css)$/.test(u.pathname)&&/^\?asset=[0-9a-f]{64}$/.test(u.search);
       if(!r.url().startsWith(base)||r.method()!=='GET'||(u.search&&!asset)||fields.some(s=>s.includes(token))){
         issues.push(r.resourceType());return route.abort();
       }
       attempts.push(u.pathname);return route.continue();
     });
     await page.goto(address);
     if(!js){
       assert.ok(await page.isDisabled('#question')&&await page.isDisabled('#ask button'));
       assert.equal(await page.getAttribute('#question','name'),null);
       await page.close();continue;
     }
     const literal=await page.locator('#ask input[value=leads]').count()===0;
     const selector=literal?'#ask select[name=volume]':'#ask select[name=collection]';
     const search=async(text,kind)=>{
       await page.fill('#question',text);
       await page.selectOption(selector,kind);
       await page.click('#ask button');
       await page.waitForFunction(()=>{
         const msg=document.querySelector('#search-status').textContent;
         return msg&&!msg.startsWith('Looking')&&!msg.startsWith('Search data unavailable');
       });
       assert.equal(page.url(),address);
       assert.equal(await page.evaluate(t=>[JSON.stringify(localStorage),JSON.stringify(sessionStorage),
          ...Array.from(document.links,a=>a.href)].some(v=>v.includes(t)),token),false);
     };
     const first='How can I check a restarted training run? '+token;
     const second='Do we have measurements for deployment on this device? '+token;
     await page.goto(address+'#q=Shaw');
     await page.waitForFunction(()=>document.querySelector('#question').value==='Shaw'&&document.querySelector('#hits h2 a'));
     const start=attempts.length;
     await search(first,literal?'reader/':'Passage');
     const original=literal?null:await page.locator('#hits h2 a').first().getAttribute('href');
     await search(second,'');
     await page.goBack();
     await page.waitForFunction(([text,url,selector,literal])=>document.querySelector('#question').value===text&&
       document.querySelector(selector).value===(literal?'reader/':'Passage')&&
       (literal?document.querySelector('#search-status').textContent.startsWith('No matching record'):
         document.querySelector('#hits h2 a')?.getAttribute('href')===url),[first,original,selector,literal]);
     await page.goForward();
     await page.waitForFunction(t=>document.querySelector('#question').value===t,second);
     await page.goBack();await page.goBack();
     await page.waitForFunction(()=>document.querySelector('#question').value==='Shaw');
     assert.equal(page.url(),address+'#q=Shaw');
     assert.ok(attempts.length>start);
     // A new result can activate another local font or refresh the tab icon.
     const dynamic=attempts.slice(start).filter(x=>x!=='/explore/stack.svg'&&!/^\/explore\/fonts\/[a-z0-9-]+\.woff2$/i.test(x));
     assert.ok(dynamic.some(x=>x.endsWith('.json')));
     if(literal)assert.deepEqual(dynamic,['/reader/search.json']);
     else assert.deepEqual(dynamic.filter(x=>!x.startsWith('/explore/')||!x.endsWith('.json')),[]);
     await page.close();
   }
   assert.deepEqual(issues,[]);
   console.log(name,'disabled form, existing bookmark, new queries, links, storage, requests and history passed');
 }finally{await browser.close()}
}
(async()=>{for(const name of process.argv.slice(3).length?process.argv.slice(3):['chromium'])await verify(name)})()
 .catch(e=>{console.error(e);process.exitCode=1});
