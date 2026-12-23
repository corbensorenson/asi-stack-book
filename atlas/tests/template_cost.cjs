// Ten empty contexts, then a warm revisit in the same context. No external requests.
const {chromium}=require('playwright'),fs=require('node:fs'),os=require('node:os');
const [base,out,site]=process.argv.slice(2);
const paths=['','chapters/asi-is-a-stack-not-a-model.html','explore/search/','architecture/','explore/kits/','explore/train/'];
const config={width:390,height:844,latency:40,bytesPerSecond:1250000,cpu:2,device:os.cpus()[0].model,
 manifest:require('node:crypto').createHash('sha256').update(fs.readFileSync(site+'/explore/manifest.json')).digest('hex')};
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 const results=[],server=new URL(base).host;
 try{
 for(const path of paths){
   for(let i=0;i<10;i++){
     const ctx=await b.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
     const p=await ctx.newPage(),client=await ctx.newCDPSession(p);
     await client.send('Network.enable');
     await client.send('Network.setBlockedURLs',{urls:['https://*']});
     await client.send('Emulation.setCPUThrottlingRate',{rate:config.cpu});
     await client.send('Network.emulateNetworkConditions',{offline:false,latency:config.latency,downloadThroughput:config.bytesPerSecond,uploadThroughput:config.bytesPerSecond});
     await p.addInitScript(()=>{
       performance.setResourceTimingBufferSize(2000);
       window.metrics={lcp:null,cls:0,events:[]};
       for(const type of ['largest-contentful-paint','layout-shift','event'])new PerformanceObserver(items=>{
         for(const e of items.getEntries()){
           if(type==='largest-contentful-paint')metrics.lcp=e.startTime;
           if(type==='layout-shift'&&!e.hadRecentInput)metrics.cls+=e.value;
           if(type==='event'&&e.interactionId)metrics.events.push(e.duration);
         }
       }).observe({type,buffered:true,durationThreshold:16});
     });
     for(const cache of ['cold','repeat']){
       if(cache==='cold')await p.goto(base+path);else await p.reload();
       await p.evaluate(()=>document.fonts.ready);
       await p.waitForLoadState('networkidle');
       const initial=await p.evaluate(()=>{
         const files=[...performance.getEntriesByType('navigation'),...performance.getEntriesByType('resource')].map(r=>[r.name,r.decodedBodySize,r.transferSize,r.responseEnd]);
         const sum=a=>a.reduce((s,r)=>s+r[1],0);
         return {files,decoded:sum(files),transfer:files.reduce((s,r)=>s+r[2],0),atPaint:sum(files.filter(r=>r[3]<=metrics.lcp)),...metrics};
       });
       // Open navigation and measure its frame response, with Event Timing when available.
       await p.focus('.u-menu summary');
       await p.evaluate(()=>{window.started=performance.now();document.querySelector('.u-menu').addEventListener('toggle',()=>requestAnimationFrame(()=>requestAnimationFrame(()=>window.delta=performance.now()-started)),{once:true})});
       await p.keyboard.press('Enter');await p.waitForFunction(()=>window.delta>0);
       const timing=await p.evaluate(()=>({interaction:delta,events:metrics.events}));
       results.push({path,i,cache,...initial,...timing});
     }
     await ctx.close();
   }
   console.log(path||'home',results.length);
   fs.writeFileSync(out,JSON.stringify({server,browser:b.version(),config,results}));
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
