// Run with the local preview URL and a private directory for before/after records.
const { chromium } = require('playwright');
const fs = require('node:fs'), assert = require('node:assert/strict');
const [base,out,mode='after'] = process.argv.slice(2);
assert.equal(new URL(base).hostname,'127.0.0.1');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 const results=[];
 try{
  for(const width of [390,1366]){
   const height=width===390?844:800;
   const p=await b.newPage({viewport:{width,height},reducedMotion:'reduce'});
   p.setDefaultTimeout(6000);
   const issues=[],remote=[];
   p.on('pageerror',e=>issues.push(e.message));
   await p.route('**/*',r=>{
    const url=new URL(r.request().url());
    if(url.origin===new URL(base).origin)return r.continue();
    remote.push(url.hostname);return r.abort();
   });
   await p.goto(base);await p.evaluate(()=>document.fonts.ready);
   const result={width,height,issues,remote,browser:b.version(),mode};
   results.push(result);
   result.home=await p.evaluate(()=>({
    title:document.title,width:document.documentElement.scrollWidth,
    heading:document.querySelector('h1').innerText,
    actions:Array.from(document.querySelectorAll('.u-cta a'),a=>[a.innerText,a.getBoundingClientRect().bottom]),
    bytes:performance.getEntriesByType('navigation')[0].decodedBodySize+performance.getEntriesByType('resource').reduce((n,r)=>n+r.decodedBodySize,0)
   }));
   await p.screenshot({path:out+'/'+mode+'-'+width+'.png'});
   if(mode!=='before'){
    assert.equal(result.home.title,'The ASI Stack');
    assert.equal(result.home.width,width);
    assert.equal(result.home.actions.length,2);
    assert(result.home.actions.every(([,y])=>y>0&&y<=height));
    assert.equal(await p.locator('a.u-search:visible').count(),1);
    await p.getByRole('link',{name:'Try the train puzzle',exact:true}).click();
    await p.locator('#train-puzzle').waitFor();
    result.first=p.url();
    await p.locator('.u-brand').click();
    assert.equal(p.url(),base);
    await p.goto(base+'#decision-lab');
    await p.locator('#decision-lab').waitFor();
    result.fragment=await p.locator('#decision-lab').isVisible();
    assert(result.fragment);
    await p.locator('.u-cta a').last().click();
    result.read=p.url();
    assert.equal(p.url(),base+'reader/');
    await p.goto(base+'explore/');
    await p.locator('.u-brand').click();
    assert.equal(p.url(),base);
    assert.deepEqual(issues,[]);
   }
   await p.close();
  }
 }finally{
  fs.writeFileSync(out+'/'+mode+'-home.json',JSON.stringify(results,null,2));
  console.log(results);
  await b.close();
 }
})().catch(err=>{console.error(err);process.exitCode=1});
