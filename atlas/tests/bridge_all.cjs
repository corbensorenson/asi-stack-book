// Replay each generated handoff with intercepted navigations. Neither origin is contacted.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const input=JSON.parse(fs.readFileSync(process.argv[2]));
const from='https://corbensorenson.github.io/asi-stack-book/';
const to='https://the-asi-stack.corben-workmail.chatgpt.site/';
const search='?q=synthetic%20test&v=2&v=3&next=%2F%2Fexample.invalid';
assert.equal(new Set(input.map(entry=>entry.path)).size,input.length);
assert.ok(input.length>0);
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
  try{
    let count=0;
    const unexpected=[];
    async function exercise(rows){
      const page=await browser.newPage({serviceWorkers:'block'});
      page.setDefaultTimeout(8000);
      let current;
      await page.route('**/*',async route=>{
        const request=route.request(),url=request.url().split('#')[0];
        if(request.isNavigationRequest() && url===from+current.path+search)
          return route.fulfill({contentType:'text/html',body:current.stub});
        if(request.isNavigationRequest() && url===to+current.path+search && !request.headers().referer)
          return route.fulfill({contentType:'text/html',body:'<title>Intercepted destination</title>'});
        unexpected.push(url);
        return route.abort();
      });
      for(const row of rows){
        current=row;
        const suffix=row.path+search+'#'+row.anchor;
        await page.goto(from+suffix,{waitUntil:'commit'});
        await page.waitForURL(url=>url.href===to+suffix,{waitUntil:'domcontentloaded'});
        assert.equal(await page.title(),'Intercepted destination');
        count++;
      }
      await page.close();
    }
    await Promise.all(Array.from({length:4},(_,i)=>exercise(input.filter((_,j)=>j%4===i))));
    assert.equal(count,input.length);
    assert.deepEqual(unexpected,[]);
    console.log(browser.version(),count,'intercepted moves preserved query, duplicate keys and fragment without a referrer.');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
