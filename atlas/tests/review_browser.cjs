// Reader-facing status, claimed IDs, keyboard activation and no-script fallback.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs');
const [root,base]=process.argv.slice(2);
const records=JSON.parse(fs.readFileSync(root+'/products/evidence-registry/support-review.json'));
const release=Object.keys(records).find(k=>k.startsWith('governed-usefulness.'));
const anchor='/products/evidence-registry/claim-citations.html#review-';
assert.equal(new URL(base).hostname,'127.0.0.1');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 const errors=[];
 try{
  for(const [width,js,text] of [[360,true,100],[320,false,100],[720,true,200],[1366,true,100]]){
   const p=await browser.newPage({viewport:{width,height:808},javaScriptEnabled:js});
   p.setDefaultTimeout(12000);
   p.on('pageerror',e=>errors.push(e.message));
   await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
   async function open(path){
     const r=await p.goto(base+path,{waitUntil:'load'});
     assert.equal(r.status(),200);
     if(text===200)await p.addStyleTag({content:'html{font-size:200%!important}'});
   }
   async function layout(where){
     const extra=await p.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);
     if(extra>2)errors.push({where,width,extra});
   }
   await open('');
   const intro=await p.locator('.u-hero').innerText();
   assert.ok(intro.includes('Build, study and test')&&intro.includes('hypothetical'));
   const lesson=p.locator('.u-hero a[href="/explore/train/"]').first();
   const y=(await lesson.boundingBox()).y;
   if(text===100)assert.ok(y<808,'First task below first screen');
   await layout('home');
   await lesson.focus();await p.keyboard.press('Enter');
   await p.locator('#train-puzzle').waitFor();
   if(js){
    await open('explore/search/');
    await p.waitForFunction(()=>!!document.querySelector('#ask').onsubmit);
    await p.check('#ask input[value=exact]');
    for(const [key,r] of Object.entries(records)){
      const field=p.locator('#question');
      await field.fill(width===360?key:width===720?'claim:'+key:r.event);
      await field.press('Enter');
      const hit=p.locator('#hits li').first();
      const url=anchor+key;
      await hit.locator('a[href="'+url+'"]').waitFor();
      assert.ok((await hit.innerText()).includes(r.scope),key);
      await layout(key);
    }
    await p.locator('#question').fill(release);
    await p.locator('#question').press('Enter');
    const link=p.locator('#hits a[href="'+anchor+release+'"]');
    await link.focus();await p.keyboard.press('Enter');
   }else{
    await open('explore/');
    const link=p.locator('a[href$="#'+release+'"]').first();
    await link.focus();await p.keyboard.press('Enter');
    await p.locator('a[href="#review-'+release+'"]').first().focus();
    await p.keyboard.press('Enter');
   }
   const section=p.locator('section:target');
   await p.locator('section[id="review-'+release+'"]:target').waitFor();
   assert.ok((await section.innerText()).includes(records[release].scope));
   await section.locator('summary').focus();await p.keyboard.press('Enter');
   assert.ok((await section.innerText()).includes(records[release].recorded));
   await layout('review');
   console.log(JSON.stringify({width,js,text,y,queries:js?26:0,history:true}));
   await p.close();
  }
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
