const fs=require('fs'),pw=require('playwright'),assert=require('assert/strict'),{execFileSync}=require('child_process');
const [base,folder,site,before]=process.argv.slice(2),load=p=>JSON.parse(fs.readFileSync(site+'/'+p)),questions=fs.readFileSync(__dirname+'/'+(process.env.PANEL||'questions.psv'),'utf8').trim().split(/\r?\n/).slice(1).map(s=>s.split('|'));
const engine=process.env.ENGINE||'chromium',tag=engine+'-';
(async()=>{
 const b=await pw[engine].launch(engine==='chromium'?{executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE}:{});
 try {
 const p=await b.newPage({viewport:{width:1300,height:820},reducedMotion:'reduce',acceptDownloads:true});
 const errors=[],old=[];
 p.setDefaultTimeout(6500);p.on('pageerror',e=>errors.push(e.message));
 await p.route('https://corbensorenson.github.io/**',r=>{old.push(r.request().url());return r.abort()});
 const snap=async n=>{await p.screenshot({path:folder+'/'+tag+n+'.png'});console.log(n,await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth,Math.round(performance.now()),performance.getEntriesByType('resource').reduce((a,b)=>a+b.transferSize,0)]))};
 if(before){
   for(const [name,k,sel] of [['home','','.stack'],['read','#read/19/14','#s14'],['compare','#compare/27/33','.lab']]){
     await p.goto(before+k);await p.waitForSelector(sel);await p.waitForTimeout(180);await snap('before-'+name);
   }
 }
 const go=async path=>{const r=await p.goto(base+path);if(r)assert.equal(r.status(),200,path)};
 await go('explore/');await snap('home');
 await go('explore/search/');
 const lookup=async question=>{
   await p.fill('#question',question);await p.click('#ask button');
   await p.waitForFunction(()=>!document.getElementById('search-status').textContent.startsWith('Looking'));
   return p.evaluate(()=>[...document.querySelectorAll('#hits h2 a')].slice(0,2).map(a=>a.getAttribute('href')));
 };
 const matches=[];
 for(const [group,q,w] of questions){
   const found=await lookup(q);
   const scope=await p.textContent('#search-status'); const pass=group==='limit'? (scope.startsWith('No ')&&!scope.includes('matching record')&&(found.length===0||q.includes('where do I try'))) :w.split(' or ').some(x=>found.some(f=>f.includes(x.replaceAll(' ','-'))));
   matches.push({group,q,w,found,pass,scope:await p.textContent('#search-status')});
 }
 fs.writeFileSync(folder+'/'+tag+'questions.json',JSON.stringify(matches,null,2));
 console.log('panel',matches.filter(x=>x.pass).length,matches.filter(x=>!x.pass).map(x=>x.q));
 const modelIds=load('agent-index.json').investigations.checkpoints;
 if(engine==='chromium'){
   const tests=modelIds.flatMap(i=>[[i,i],[i.split('/')[1],i]]).concat(load('explore/data/book.json').units.map(u=>[u.title,u.path]));
   const misses=await p.evaluate(async tests=>{
     const misses=[];for(const [q,t] of tests){
       document.getElementById('question').value=q;document.getElementById('ask').requestSubmit();
       while(document.getElementById('search-status').textContent.startsWith('Looking'))await new Promise(r=>setTimeout(r,5));
       if(![...document.querySelectorAll('#hits h2 a')].slice(0,2).some(a=>decodeURIComponent(a.href).includes(t)))misses.push(q);
     }return misses;
   },tests);console.log('identity misses',misses);assert.equal(misses.length,0);
 }
 await lookup('Why do two Gemma 12B models need different caches?');
 await snap('question');await p.locator('#hits a[href="/explore/gemma/"]').first().click();
 await p.locator('input[name=guess]').nth(1).check();await p.click('#calculation summary');
 await p.check('#all-tokens');assert.match(await p.textContent('#bill'),/2,688/);
 await p.click('#launch');await p.waitForSelector('#export');
 assert.equal(await p.inputValue('#b'),'google/gemma-4-12B-it');assert.equal(await p.isChecked('#bounded'),false);
 await p.locator('#geometry button').last().click();await snap('compare');
 const save=async name=>{
   const file=folder+'/'+tag+name+'.json',wait=p.waitForEvent('download');await p.click('#export');await (await wait).saveAs(file);
   execFileSync('python3',['-ISB',site+'/architecture/compare.py','--verify',file]);return JSON.parse(fs.readFileSync(file))
 };
 const decision=await save('gemma');assert.equal(decision.retention,'full');
 await p.click('a:text("Return to Unit 19")');await p.waitForSelector('#parameter-history-reader');await p.waitForTimeout(250);await snap('read');
 await go('explore/#read/19/14');await p.waitForSelector('#parameter-history-reader');assert.equal(new URL(p.url()).hash,'#parameter-history-reader');
 await p.click('#reading-tools button:text("Larger")');
 const buttons=p.locator('.atlas-actions button:text("Save passage")');await buttons.last().click();
 const id=new URL(p.url()).hash;await p.reload();await p.click('#reading-tools button:text("Saved passages")');assert.ok((await p.locator('dialog.atlas-modal a').first().getAttribute('href')).endsWith(id));
 await go('explore/#compare/27/33');await p.waitForSelector('#a');assert.equal(await p.inputValue('#a'),modelIds[27]);
 await p.click('.atlas-lab summary');await p.setInputFiles('#historical',__dirname+'/v1.json');await p.waitForSelector('#conversion button');await p.click('#conversion button');
 const loop=await save('loop');assert.equal(loop.tokens,4097);assert.equal(loop.rows[1].depth.selected_applications,36);assert.equal(loop.rows[1].depth.expected_applications,132);
 await go('explore/#compare/27/33/0');await p.waitForSelector('[role=alert]');assert.equal(await p.locator('#a').count(),0);
 console.log('blocked',old.length,'errors',errors);assert.equal(old.length+errors.length,0);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
