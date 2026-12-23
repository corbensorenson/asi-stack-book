const pw=require('playwright'),assert=require('assert/strict'),fs=require('fs');
const [base,out,tag='chromium',profile='research']=process.argv.slice(2);
assert(['reading','research'].includes(profile));
const reading=profile==='reading';
const query=reading?'learning-theory-generalization-and-scaling-science#parity-start':'parity-start';
const paths=['','reader/first-lesson.html#train-puzzle','explore/','explore/search/','explore/gemma/','explore/paths/','explore/library/','explore/frontier/','explore/notebook/','explore/map/','explore/evidence/','architecture/','chapters/learning-theory-generalization-and-scaling-science.html#parity-start','reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#parameter-history-reader','explore/train/','explore/decisions/','explore/evolution/','explore/backup/','explore/kits/','explore/agents/','explore/decisions/governed-usefulness.held-out-local-policy-effect/','explore/library/list-04.html','papers/viea.html'];
const errors=[],results=[],interactions=[],prints=[];
(async()=>{
 const b=await pw[tag].launch(tag==='chromium'?{executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE}:{});
 const options={reducedMotion:'reduce',viewport:{width:390,height:844}};
 try{
 const ctx=await b.newContext(options);ctx.setDefaultTimeout(6500);
 if(reading){
   assert.equal(new URL(base).hostname,'127.0.0.1');
   const release=await (await ctx.request.get(base+'explore/release.json')).json();
   assert.equal(release.search,'literal-and-identifiers');
   paths.push('papers/answerability_atlas_synthesis.html','papers/circle_screening.html');
 }
 await ctx.route('https://**/*',r=>r.abort());
 const p=await ctx.newPage();p.on('pageerror',e=>errors.push([p.url(),e.message.slice(0,120)]));
 const nav=async path=>{const res=await p.goto(base+path);if(res)assert.equal(res.status(),200,path);await p.evaluate(()=>document.fonts.ready)};
 const key=async(sel,k='Enter')=>{
   const el=p.locator(sel).first();await el.focus();assert.ok(await el.evaluate(e=>document.activeElement===e),sel);
   interactions.push([sel,k,await el.evaluate(e=>e.textContent.slice(0,80))]);await p.keyboard.press(k)
 };
 for(const path of paths){
   await nav(path);
   for(const [width,height,size,name]of [[320,640,1,'reflow-1280/4'],[390,844,1,'phone'],[768,1024,1,'tablet'],[844,390,1,'landscape'],[1366,768,1,'desktop'],[640,480,2,'text'],[390,844,1,'dark'],[320,640,1,'forced'],...(reading?[[1920,1080,1,'wide']]:[])]){
     await p.setViewportSize({width,height});
     await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
     await p.emulateMedia({forcedColors:name==='forced'?'active':'none',colorScheme:name==='dark'?'dark':'light',reducedMotion:'reduce'});
     const m=await p.evaluate(async([scale,dark])=>{
       const root=document.documentElement;root.style.fontSize=scale===2?'200%':'';
       document.body.classList.toggle('atlas-night',dark);root.dataset.theme=dark?'dark':'light';
       await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
       const overflow=root.scrollWidth-innerWidth;
       return {overflow,main:!!document.querySelector('main,[role=main]'),title:!!document.querySelector('h1'),theme:matchMedia('(forced-colors: active)').matches,
        offenders:overflow>2?[...document.querySelectorAll('body *')].filter(x=>x.getBoundingClientRect().right>innerWidth+2).slice(0,4).map(x=>x.localName+'.'+x.className).map(s=>s.slice(0,40)):[]}
     },[size,name==='dark']);
     results.push({path,width,height,name,...m});
   }
   await p.emulateMedia({forcedColors:'none',colorScheme:'light'});
   if(tag==='chromium'&&['explore/paths/','explore/gemma/','explore/frontier/','reader/first-lesson.html#train-puzzle','explore/notebook/','architecture/'].includes(path)){
     const file=out+'/print-'+path.split('/').filter(Boolean).pop().split('.')[0]+'.pdf';
     const bytes=await p.pdf({path:file,format:'A4'});assert.ok(bytes.length>5000);prints.push(file.split('/').pop());
   }
   if(tag==='chromium'&&[paths[0],paths[1],paths[2],paths[5],paths[7],paths[12]].includes(path)){
      await p.setViewportSize(options.viewport);await p.screenshot({path:out+'/view-'+paths.indexOf(path)+'.png'});
   }
 }
 await nav(paths[1]);await key('#train-puzzle details summary');assert.ok(await p.locator('#train-puzzle details').first().evaluate(e=>e.open));
 await key('main a[href*="#booking-evidence"]');await p.waitForURL('**/#booking-evidence'.replace('/#','*#'));await p.waitForSelector('#booking-evidence .atlas-actions');
 await key('#booking-evidence .atlas-actions summary');await key('#booking-evidence .atlas-actions a[href*="bibliographies"]');await p.waitForURL('**/bibliographies/*.html');
 await p.goBack();assert.equal(new URL(p.url()).hash,'#booking-evidence');
 await nav('explore/paths/');
 for(const id of ['newcomer','builder','researcher']){
   await key('#'+id+' summary');await key('#'+id+' details details summary');assert.ok(await p.locator('#'+id+' details details').evaluate(e=>e.open));
 }
 await nav('explore/search/');await p.route('**/addresses/*.json',r=>r.abort());
 if(reading)assert.equal(await p.locator('[value=leads]').count(),0);
 const mode=reading?'[value=exact]':'[value=leads]';
 await p.check(mode);await p.fill('#question',query);await key('#ask button');await p.waitForSelector('#search-status:text("unavailable")');
 assert.equal(await p.inputValue('#question'),query);await p.unroute('**/addresses/*.json');await key('#ask button');await key('#hits h2 a');
 await p.waitForSelector('#parity-start .atlas-actions');await key('#parity-start .atlas-actions summary');await key('#parity-start .atlas-actions button:text("Ask privately")');
 await p.waitForURL(u=>u.search==='?from=passage'&&decodeURIComponent(u.hash).includes('#parity-start'));await p.waitForSelector('#citation a');await key('#note button.primary');await p.waitForSelector('#shelf button');await key('#citation a');await p.waitForSelector('#parity-start');
 await nav('explore/map/');await key('a[href="#unit-19"]');await key('#unit-19 summary');assert.ok(await p.locator('#unit-19 details li').count()>0);
 await p.route('**/knowledge-graph/nodes/**',r=>r.abort());
 await nav('products/evidence-registry/knowledge-graph/?node=reader_unit%3Aunit-19');
 await p.waitForSelector('a:text("Return to reading connections")');await key('a:text("Return to reading connections")');
 await p.waitForURL('**/explore/map/');
 const stale=reading?'**/addresses/*.json':'**/seek.json';
 let altered=false;
 await nav('explore/search/');await p.route(stale,async r=>{const d=await (await r.fetch()).json();d.book='0'.repeat(40);altered=true;await r.fulfill({json:d})});
 await p.check(mode);await p.fill('#question',reading?'asi-is-a-stack-not-a-model#core-claim':'Gemma');await key('#ask button');await p.waitForSelector('#search-status:text("unavailable")');
 assert(altered);await p.unroute(stale);
 await p.route('**/calculator.json',r=>r.abort());await nav('explore/notebook/?id=gemma-budget');
 await p.waitForSelector('#note:visible');await p.locator('#fields textarea').first().fill('Keep this synthetic draft');
 await p.setInputFiles('#scenario',out+'/bounded.json');await p.waitForSelector('#notes-status:text("Rejected")');
 assert.equal(await p.locator('#fields textarea').first().inputValue(),'Keep this synthetic draft');
 await p.unroute('**/calculator.json');await p.setInputFiles('#scenario',out+'/bounded.json');await p.waitForSelector('#selected:text("8192")');
 await key('#note button.primary');await p.waitForSelector('#notes-status:text("Saved on")');
 await ctx.close();
 }finally{
   const bad=results.filter(x=>x.overflow>2||!x.main||!x.title);
   fs.writeFileSync(out+'/'+tag+'-use.json',JSON.stringify({tag,profile,version:b.version(),errors,results,interactions,prints,bad},null,2));
   console.log('use',tag,results.length,interactions.length,'prints',prints.length,'errors',errors.length,'issues',bad.length,bad.slice(0,1),errors.slice(0,2));await b.close();
 }
 assert.equal(results.filter(x=>x.overflow>2||!x.main||!x.title).length+errors.length,0);
})().catch(e=>{console.error(e);process.exitCode=1});
