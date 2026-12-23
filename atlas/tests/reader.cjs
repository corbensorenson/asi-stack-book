const {chromium}=require('playwright'),fs=require('fs'),assert=require('assert/strict');
const [base,dir,site]=process.argv.slice(2), load=p=>JSON.parse(fs.readFileSync(p));
const record=load(dir+'/chromium-gemma.json');
const bad=structuredClone(record);bad.rows[1].applications++;
const data=value=>({name:'data.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(value))});
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 const issues=[];
 const open=async(options={})=>{
   const p=await b.newPage({viewport:{width:390,height:844},reducedMotion:'reduce',...options});
   p.setDefaultTimeout(5000);p.on('pageerror',e=>issues.push(e.message));
   await p.route('https://corbensorenson.github.io/**',r=>{issues.push(r.request().url());return r.abort()});return p;
 };
 try{
 const visit=async(p,path)=>{const response=await p.goto(base+path);if(response)assert.equal(response.status(),200);await p.evaluate(()=>document.fonts.ready)};
 const size=async(p,name)=>{
   const [w,sw]=await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth]);
   if(sw>w+2)issues.push([name,w,sw]);
   console.log('layout',name,w,sw);
 };
 const snap=async(p,name)=>p.screenshot({path:dir+'/'+name+'.png'});
 const reader=load(site+'/agent-index.json').investigations.reader;
 const p=await open({forcedColors:'active'});
 await visit(p,'reader/first-lesson.html#train-puzzle');
 const puzzle=p.locator('#train-puzzle details').first();assert.ok(!await puzzle.evaluate(x=>x.open));
 await puzzle.locator('summary').focus();await p.keyboard.press('Enter');assert.ok(await puzzle.evaluate(x=>x.open));await p.keyboard.press('Space');assert.ok(!await puzzle.evaluate(x=>x.open));
 await visit(p,'reader/quickstart.html');assert.ok((await p.locator('main').innerText()).length>200);
 await visit(p,reader);await size(p,'reader');await p.getByText('Reading options',{exact:true}).click();await p.click('button:text("Larger")');
 await p.click('#atlas-bar button:text("Dark")');await p.setViewportSize({width:844,height:390});await size(p,'rotated');
 const unit=await p.locator('.atlas-reader').getAttribute('data-unit');assert.equal(unit,'unit-19');
 await p.locator('.atlas-reader summary').first().click();assert.ok(await p.locator('.atlas-reader details a').count()>=3);
 await p.locator('.atlas-reader details a').first().click();await p.waitForURL('**/chapters/routing-heads-and-specialist-cores.html*');await p.waitForSelector('.atlas-reader');assert.equal(await p.locator('.atlas-reader').getAttribute('data-unit'),unit);
 console.log('from',p.url());await p.goBack();console.log('back',p.url());assert.ok(p.url().endsWith('#parameter-history-reader'));await p.close();
 const denied=await open();await denied.addInitScript(()=>{Storage.prototype.setItem=()=>{throw Error('Unavailable')}});
 await denied.route('**/data/map.json',r=>r.abort());await denied.route('**/data/models.json',r=>r.abort());
 await visit(denied,reader);await denied.locator('.atlas-actions button').first().click();
 await denied.waitForSelector('#reading-tools :text("Temporary")');
 assert.match(await denied.textContent('#reading-tools'),/Temporary/);
 const download=async(p,selector,name)=>{const d=p.waitForEvent('download');await p.click(selector);await (await d).saveAs(dir+'/'+name);return load(dir+'/'+name)};
 const marks=await download(denied,'button:text("Export bookmarks")','bookmarks.json');assert.equal(marks.marks.length,1);
 await visit(denied,'explore/search/');await denied.check('#ask input[value=leads]');await denied.route('**/seek.json',r=>r.abort());await denied.fill('#question','gemma');await denied.click('#ask button');await denied.waitForSelector('#search-status:text("unavailable")');
 await denied.unroute('**/seek.json');await denied.click('#ask button');await denied.waitForSelector('#hits h2');await denied.close();
 const js=await open({javaScriptEnabled:false});
 for(const path of [reader,'reader/first-lesson.html','architecture/','explore/','papers/viea.html','explore/map/','explore/evidence/']){await visit(js,path);assert.ok((await js.innerText('body')).length>260,path)}
 await js.close();
 const n=await open();await visit(n,'explore/notebook/?id=atlas-original-proceed-decision');await n.waitForSelector('#note:visible');
 await n.locator('#fields textarea').nth(4).fill('private-note-control');
 await n.setInputFiles('#scenario',data(record));await n.waitForSelector('#selected:text("8192")');await n.click('#note button.primary');await n.waitForSelector('#shelf button');
 assert.ok((await n.textContent('#now')).includes('Changed'));await size(n,'notes');await snap(n,'notebook');
 const backup=await download(n,'#backup','notes.json');assert.equal(backup.notes.length,1);
 const packet=await download(n,'#packet','public.json');assert.ok(!JSON.stringify(packet).includes('private-note-control')&&!packet.scenario);
 await n.check('#include');assert.ok(!(await n.textContent('#preview')).includes('private-note-control'));
 await n.setInputFiles('#reply',data(bad));await n.waitForSelector('#notes-status:text("Rejected")');await n.close();
 const fresh=await open();await visit(fresh,'explore/notebook/');await fresh.waitForSelector('#note:visible');
 await fresh.setInputFiles('#restore',data(backup));await fresh.waitForSelector('#shelf button');
 assert.equal(await fresh.locator('#fields textarea').nth(4).inputValue(),'private-note-control');
 await fresh.setInputFiles('#reply',dir+'/bounded.json');await fresh.waitForSelector('#apply:visible');await fresh.click('#apply');await fresh.locator('#shelf button').nth(1).waitFor();
 const forked=await download(fresh,'#backup','forked.json');
 assert.deepEqual(forked.notes.map(r=>r.data.scenario.retention).sort(),['bounded','full']);
 await fresh.locator('#shelf button').first().click();assert.match(await fresh.textContent('#selected'),/full/);
 backup.notes[0].data.fields[0]='modified';await fresh.setInputFiles('#restore',data(backup));await fresh.waitForSelector('#notes-status:text("Rejected")');
 assert.equal(await fresh.locator('#shelf button').count(),2);
 await fresh.click('#remove');await fresh.waitForFunction(()=>document.querySelectorAll('#shelf button').length===1);assert.equal(await fresh.locator('#shelf button').count(),1);
 await fresh.close();
 const m=await open();
 for(const path of ['explore/','explore/search/','explore/gemma/','explore/map/','explore/library/','explore/evidence/','explore/frontier/','explore/kits/','explore/notebook/','architecture/','reader/first-lesson.html','papers/viea.html']){
    await visit(m,path);await size(m,path);
    if(path==='explore/')await snap(m,'phone');
 }
 await m.setViewportSize({width:820,height:1080});await visit(m,'explore/map/');await size(m,'tablet');await snap(m,'tablet');
 await m.click('a[href="#unit-01"]');await m.click('#unit-01 a:text("Typed research graph")');
 await m.waitForSelector('.relations details');await m.goBack();
 await visit(m,'papers/viea.html');await m.click('button:text("Pin paper")');await visit(m,reader);await m.getByText('Reading options',{exact:true}).click();await m.click('button:text("Read beside paper")');await m.waitForSelector('.paper-side iframe');await m.click('.paper-side button:text("Unpin")');
 await visit(m,reader);await m.emulateMedia({media:'print'});assert.ok(!await m.locator('#atlas-bar').isVisible());
 await m.pdf({path:dir+'/reader-print.pdf',format:'A4'});console.log('issues',issues);assert.deepEqual(issues,[]);
 } finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
