// Synthetic text enlargement and a local interrupted transfer. Physical device testing remains separate.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto'),http=require('node:http');
const [base,site,out]=process.argv.slice(2);
assert.match(base,/^http:\/\/127\.0\.0\.1:\d+\/$/);
assert.ok(out,'Supply a new evidence file outside the site');
const item=JSON.parse(fs.readFileSync(site+'/explore/downloads.json')).records.sort((a,b)=>b.bytes-a.bytes)[0];
assert.ok(item.path.endsWith('.zip'));
const data=fs.readFileSync(site+'/'+item.path);
assert.equal(data.length,item.bytes);
let broken=true;
const store=http.createServer((req,res)=>{
 if(req.url==='/'||req.url==='/start'){res.setHeader('content-type','text/html');res.end('<a href="/kit" download>Download</a>');return}
 if(req.url!=='/kit'){res.writeHead(404);res.end();return}
 res.writeHead(200,{'Content-Length':data.length,'Content-Type':'application/zip','Content-Disposition':'attachment; filename=example.zip','Accept-Ranges':'none','Connection':'close'});
 if(broken){res.write(data.subarray(0,Math.floor(data.length/2)),()=>res.socket.destroy());return}
 res.end(data)
});
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
 await new Promise(resolve=>store.listen(0,'127.0.0.1',resolve));
 for(const expected of [true,false]){
  const ctx=await b.newContext({acceptDownloads:true});
  const p=await ctx.newPage();await p.goto('http://127.0.0.1:'+store.address().port+'/start');
  const download=p.waitForEvent('download');await p.keyboard.press('Tab');await p.keyboard.press('Enter');
  const d=await download,err=await d.failure();assert.equal(Boolean(err),expected);
  if(!err){const got=fs.readFileSync(await d.path());assert.equal(crypto.createHash('sha256').update(got).digest('hex'),item.sha256)}
  console.log(expected?'Truncated download refused':'Verified full download in a separate context',item.path,err||item.sha256);
  await ctx.close();broken=false;
 }
 const cases=['','explore/about/','explore/backup/','explore/search/','reader/first-lesson.html','chapters/asi-is-a-stack-not-a-model.html','architecture/','explore/kits/','papers/viea.html'];
 const observations=[];
 for(const width of [320,390,768,991,992,1366,1920]){
  const p=await b.newPage({viewport:{width,height:900},forcedColors:'active',reducedMotion:'reduce',hasTouch:width<=768,serviceWorkers:'block'});
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  for(const path of cases){
    const resp=await p.goto(base+path);assert.equal(resp.status(),200);
    await p.evaluate(async()=>{
      await document.fonts.ready;
      // Double the actual computed text size of each existing HTML element once.
      const elements=Array.from(document.querySelectorAll('body,body *')).filter(e=>e instanceof HTMLElement&&!e.matches('script,style'));
      const sizes=elements.map(e=>parseFloat(getComputedStyle(e).fontSize));
      elements.forEach((e,i)=>e.style.setProperty('font-size',sizes[i]*2+'px','important'));
    });
    await p.keyboard.press('Tab');
    const result=await p.evaluate(()=>{
      const rect=selector=>document.querySelector(selector)?.getBoundingClientRect();
      const side=rect('#quarto-margin-sidebar'),main=rect('main');
      const overlap=Boolean(side?.width && main?.width && side.left<main.right-1 &&
        side.right>main.left+1 && side.top<main.bottom && side.bottom>main.top);
      return {overflow:document.documentElement.scrollWidth-innerWidth,overlap,
        contrast:matchMedia('(forced-colors: active)').matches,
        reduced:matchMedia('(prefers-reduced-motion: reduce)').matches};
    });
    observations.push({width,path,...result});
  }
  await p.close();
 }
 fs.writeFileSync(out,JSON.stringify(observations,null,2),{flag:'wx'});
 assert.deepEqual(observations.filter(o=>o.overflow>1||o.overlap||!o.contrast||!o.reduced),[]);
 console.log(observations.length,'large text cases passed');
 }finally{await b.close();store.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
