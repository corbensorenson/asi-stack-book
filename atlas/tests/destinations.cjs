const pw=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs');
const [base,dir,engine='chromium']=process.argv.slice(2);
assert.equal(new URL(base).hostname,'127.0.0.1');
(async()=>{
const b=await pw[engine].launch(engine==='chromium'?{executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE}:{});
try{
const p=await b.newPage({reducedMotion:'reduce'}),errors=[];
p.setDefaultTimeout(5500);
await p.route('**/*',r=>{
 if(!r.request().url().startsWith(base)){errors.push(new URL(r.request().url()).hostname);return r.abort()}
 return r.continue();
});
p.on('pageerror',e=>errors.push(e.message));
p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+r.url())});
for(const width of [320,390,900,1024,1120,1366]){
 await p.setViewportSize({width,height:835});await p.goto(base);
 await p.evaluate(()=>document.fonts.ready);
 const links=await p.locator('.u-nav a:visible').allTextContents();
 console.log(width,links.length,await p.evaluate(()=>document.documentElement.scrollWidth));
 if([390,1024,1366].includes(width)&&engine==='chromium')await p.screenshot({path:dir+'/home'+width+'.png'});
 for(const name of ['read','learn','reference','systems','research','build','agents','notes','search']){
  await p.goto(base+'explore/'+name+'/');
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),width+name);
  if(width===390&&['reference','search'].includes(name)&&engine==='chromium')await p.screenshot({path:dir+'/'+name+'.png'});
 }
}
for(const [type,phrase,route] of [['Dictionary','Ablation','dictionary.html#term-ablation'],['Graph','concept:attention-head','?node=concept%3Aattention-head'],['Reader','Make your first decision','first-lesson'],['Training','Train a model from scratch','training/guide'],['Inference','Run a model and improve it','inference/guide'],['Paper','Adjudicated Persistence','adjudicated_persistence'],['Study','How much cache','study%3A'],['Download','compare.py','#file-'],['Chapter','ASI Is a Stack','asi-is-a-stack']]){
 await p.goto(base+'explore/search/');
 // WebKit can restore the last query and results when reloading this URL.
 await p.waitForFunction(()=>!!document.querySelector('#ask').onsubmit);
 await p.locator('#ask button[type=reset]').click();
 await p.selectOption('[name=within]',type);await p.fill('#question',phrase);await p.press('#question','Enter');
 await p.waitForFunction(path=>document.querySelector('#hits h2 a')?.getAttribute('href').includes(path),route);
 const url=await p.locator('#hits h2 a').first().getAttribute('href');assert(url.includes(route),type+url);
 console.log(type,url);
}
await p.goto(base+'explore/read/');await p.getByText('Technical chapters',{exact:true}).first().click();
assert(await p.locator('#quarto-sidebar').isVisible());
await p.goto(base+'explore/search/');
await p.route('**/explore/collections.json',r=>r.fulfill({json:{rows:[]}}));
await p.fill('#question','ablation');await p.press('#question','Enter');
await p.locator('#search-status').filter({hasText:'unavailable'}).waitFor();
assert.deepEqual([...new Set(errors)],[]);console.log(engine,'passed')
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
