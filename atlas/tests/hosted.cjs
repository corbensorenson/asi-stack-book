// Retrieve only the private Site. Never pass service authority to a page, redirect or external destination.
const { chromium } = require('playwright'),https=require('https'),assert=require('node:assert/strict'),fs=require('fs');
const origin='https://asi-stack-research.corben-workmail.chatgpt.site';
const token=fs.readFileSync(0,'utf8').trim();
const get=url=>new Promise((resolve,reject)=>{
 if(new URL(url).origin!==origin)throw Error('Mismatched destination');
 https.get(url,{headers:{'OAI-Sites-Authorization':'Bearer '+token}},res=>{
   const chunks=[];res.on('data',c=>chunks.push(c));res.on('end',()=>resolve({status:res.statusCode,headers:{'content-type':res.headers['content-type']||'text/plain'},body:Buffer.concat(chunks)}));
 }).on('error',reject)
});
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
   const p=await b.newPage({viewport:{width:1280,height:820}}),bad=[];
   p.setDefaultTimeout(11000);
   p.on('framenavigated',f=>{if(f===p.mainFrame())console.log('view',new URL(f.url()).pathname)});await p.route('**/*',async r=>{
     if(new URL(r.request().url()).origin!==origin)return r.abort();
     const response=await get(r.request().url());console.log(new URL(r.request().url()).pathname,response.status,response.body.length);if(response.status!==200)bad.push(response.status);
     return r.fulfill(response)
   });
   await p.goto(origin+'/explore/');await p.waitForSelector('.stack');
   await p.screenshot({path:process.argv[2]+'/hosted.png'});
   await p.click('a:text("Ask a question")');await p.waitForFunction(()=>typeof document.getElementById('ask')?.onsubmit==='function');await p.fill('#question','What changes between the two Gemma 12B models?');await p.click('#ask button');
   await p.waitForTimeout(1500);console.log('state',await p.textContent('#search-status'),await p.locator('#hits a').count(),bad);
   await p.click('#hits a[href="/explore/gemma/"]');await p.check('[name=guess][value="1"]');await p.click('#calculation summary');await p.check('#all-tokens');
   await p.click('#launch');await p.waitForSelector('#geometry button');
   assert.match(await p.inputValue('#b'),/gemma-4-12B/);
   const d=p.waitForEvent('download');await p.click('#export');await (await d).saveAs(process.argv[2]+'/hosted-export.json');
   await p.click('a:text("Return to Unit 19")');await p.waitForSelector('#parameter-history-reader');assert.ok(p.url().endsWith('#parameter-history-reader'));
   console.log('Authenticated response-body journey passed. Non-200 status list',bad);
 }finally{await b.close()}
})().catch(e=>{console.error('Authenticated browser probe failed',e.name, e.stack.split('\n').filter(l=>l.includes('hosted.cjs:'))[0]);process.exitCode=1});
