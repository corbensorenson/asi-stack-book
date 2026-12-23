// Use loopback fixtures for both origins. Nothing may contact an external site.
const {chromium}=require('playwright'), assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const [samples,root]=process.argv.slice(2);
const from='https://corbensorenson.github.io/asi-stack-book/',to='https://the-asi-stack.corben-workmail.chatgpt.site/';
const links=['index.html','reader/first-lesson.html','architecture/index.html','latest/reader/quickstart.html','chapters/asi-is-a-stack-not-a-model.html'];
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
   for(const scripts of [true,false]){
     const p=await b.newPage({javaScriptEnabled:scripts});
     p.setDefaultTimeout(5000);
     const outside=[];
     await p.route('**/*',r=>{
       const url=r.request().url(),old=url.startsWith(from);
       if(!old&&!url.startsWith(to)){outside.push(new URL(url).hostname);return r.abort()}
       if(!r.request().isNavigationRequest())return r.abort();
       const k=url.slice((old?from:to).length).split('?')[0].split('#')[0];
       if(!links.includes(k))return r.abort();
       return r.fulfill({path:path.join(old?samples:root,k)});
     });
     for(const key of links){
       const hash=key.includes('quickstart')?'cb10-2':key.includes('architecture')?'compare':key.startsWith('chapters/')?'core-claim':'old%20bookmark';
       const suffix=key+'?q=cost%20per%20pass&v=2&v=3#'+hash;
       assert.ok(fs.existsSync(path.join(root,key)));
       await p.goto(from+suffix,{waitUntil:'commit'});
       if(scripts){
         await p.waitForURL(to+suffix,{waitUntil:'domcontentloaded'});
         if(hash!=='old%20bookmark')assert.equal(await p.locator('[id="'+hash+'"]').count(),1);
       }else assert.equal(await p.getAttribute('#book','href'),to+key);
     }
     assert.deepEqual(outside,[]);
     console.log(links.length,scripts?'automatic moves with queries and client fragments':'visible fallback links');
     await p.close();
   }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
