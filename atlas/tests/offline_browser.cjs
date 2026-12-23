const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
  try{
    const p=await browser.newPage({offline:true,javaScriptEnabled:false,viewport:{width:390,height:800}});
    const base=pathToFileURL(process.argv[2]+'/').href,bad=[];
    p.on('request',r=>{if(!r.url().startsWith(base))bad.push(r.url())});
    await p.goto(base+'index.html');
    assert.equal(await p.locator('li a').count(),142);
    for(const group of ['reader','chapters','inference','training','appendices']){
      await p.locator('#'+group+' + ul a').first().click();
      await p.locator('summary').waitFor();
      await p.locator('details a').first().click();
      assert((await p.innerText('article:target')).length>50);
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      await p.locator('#top a').click();
    }
    assert.deepEqual(bad,[]);
    console.log('All five offline sections opened on mobile with scripts and network disabled.');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
