const {chromium}=require('playwright'),assert=require('node:assert/strict');
const [base]=process.argv.slice(2);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
  for(const [width,delay,rate]of [[1300,0,-1],[390,80,1250000]]){
   for(const path of ['explore/','explore/search/','reader/chapters/unit-19']){
    const p=await browser.newPage({viewport:{width,height:820}});
    const session=await p.context().newCDPSession(p);
    await session.send('Network.enable');
    await session.send('Network.emulateNetworkConditions',{offline:false,latency:delay,downloadThroughput:rate,uploadThroughput:rate});
    const url=path.endsWith('19')?(await(await p.request.get(base+'agent-index.json')).json()).investigations.reader:path;
    await p.goto(base+url);
    await p.evaluate(()=>document.fonts.ready);
    const stats=await p.evaluate(()=>{
      const nav=performance.getEntriesByType('navigation')[0],all=performance.getEntriesByType('resource');
      return {document:nav.transferSize,other:all.reduce((a,r)=>a+r.transferSize,0),requests:1+all.length,load:Math.round(nav.loadEventEnd),
        unwanted:all.filter(r=>/\/(guide|models|map|layers)\.json/.test(r.name)).length};
    });
    assert.equal(stats.unwanted,0);
    if(path.includes('search')){
      await p.fill('#question','Why do two Gemma 12B models need different caches?');
      stats.interaction=await p.evaluate(async()=>{
        const start=performance.now();document.querySelector('#ask').requestSubmit();
        while(!document.querySelector('#hits h2')&&performance.now()-start<15000)await new Promise(r=>setTimeout(r,5));
        if(!document.querySelector('#hits h2'))throw Error('No results');
        return Math.round(performance.now()-start);
      });
    }
    console.log(JSON.stringify({width,delay,rate,path,...stats}));await p.close();
   }
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
