// Exercise the actual GitHub project path, including sites with no outside access.
const {chromium}=require('playwright'), fs=require('node:fs'), assert=require('node:assert/strict');
const path=require('node:path'),http=require('node:http');
const [root,...options]=process.argv.slice(2);
const previous=options.find(arg=>!arg.startsWith('--'));
const prefix='/asi-stack-book/';
const types={'.html':'text/html','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.json':'application/json','.woff2':'font/woff2','.png':'image/png'};
function serve(dir,mount){
  const server=http.createServer((req,res)=>{
    const url=new URL(req.url,'http://localhost');
    if(!url.pathname.startsWith(mount))return res.writeHead(404).end();
    const name=decodeURIComponent(url.pathname.slice(mount.length));
    const file=path.resolve(dir,name+(url.pathname.endsWith('/')?'index.html':''));
    if(!file.startsWith(path.resolve(dir)+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile())
      return res.writeHead(404).end();
    res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream'});
    fs.createReadStream(file).pipe(res);
  });
  return new Promise(resolve=>server.listen(0,'127.0.0.1',()=>resolve([server,'http://127.0.0.1:'+server.address().port+mount])));
}
async function backup(p,base){
  await p.goto(base+'chapters/asi-is-a-stack-not-a-model.html#core-claim');
  await p.click('#core-claim > .atlas-actions summary');
  await p.locator('#core-claim > .atlas-actions').getByText('Save passage',{exact:true}).click();
  await p.goto(base+'explore/decisions/governed-usefulness.held-out-local-policy-effect/');
  await p.getByText('Save with a note').click();
  await p.locator('#fields textarea').nth(1).fill('synthetic transfer sentinel');
  await p.click('#note button.primary');await p.waitForSelector('#shelf button');
  await p.goto(base+'explore/backup/');
  await p.locator('#backup-summary').filter({hasText:/marks/}).waitFor();
  const [dl]=await Promise.all([p.waitForEvent('download'),p.click('#download-all')]);
  const packet=JSON.parse(fs.readFileSync(await dl.path()));
  assert.equal(packet.data.marks.length,1);
  assert.equal(packet.data.notes.length,1);
  return packet;
}
(async()=>{
const [server,base]=await serve(root,prefix);
const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
const faults=[];
try{
 const make=async(base,width,javaScriptEnabled=true)=>{
  const p=await browser.newPage({viewport:{width,height:850},javaScriptEnabled,serviceWorkers:'block'});
  p.setDefaultTimeout(12000);
  p.on('pageerror',e=>faults.push(e.message));
  p.on('response',r=>{if(r.status()>=400)faults.push([r.url(),r.status()])});
  p.on('console',m=>{if(m.type()==='error')faults.push(m.text().slice(0,180))});
  await p.route('**/*',route=>{
    const url=route.request().url();
    if(url.startsWith(base)||/^(data|blob):/.test(url))return route.continue();
    faults.push('outside '+url.slice(0,120));return route.abort();
  });
  return p;
 };
 let packet;
 if(previous){
   const [old,from]=await serve(previous,'/');
   try{const p=await make(from,1366);packet=await backup(p,from);await p.close()}finally{old.close()}
 }
 const p=await make(base,1366);
 const visit=async name=>{
   const r=await p.goto(base+name);
   assert.equal(r.status(),200,name);await p.evaluate(()=>document.fonts.ready);
   assert.deepEqual(await p.evaluate(()=>[...document.querySelectorAll('a[href]')].map(x=>x.href).filter(u=>typeof u==='string'&&/^https?:/.test(u)&&!u.startsWith(location.origin+'/asi-stack-book/')).slice(0,3)),[],name);
 };
 const home=[];
 const measure=r=>home.push(r.url());
 p.on('request',measure);
 await visit('');
 p.off('request',measure);
 const sizes=home.map(url=>{
   assert(url.startsWith(base),url);
   const file=url.slice(base.length).split('?')[0]||'index.html';
   assert(!/\.(zip|json|pdf)$/.test(file),file);
   return fs.statSync(path.join(root,file)).size;
 });
 const bytes=sizes.reduce((a,b)=>a+b,0);
 console.log('Opening screen, cold browser, requests and uncompressed bytes',home.length,bytes);
 assert(home.length<=16&&bytes<950000,'Defer heavy book resources until requested');
 assert.equal(await p.title(),'The ASI Stack');
 await visit('latest/preface.html');
 assert(await p.locator('#atlas-bar').isVisible());
 for(const name of ['read','learn','reference','systems','research','build','agents','notes','library','backup','map','kits','notebook','evidence','train','move']){
   await visit('explore/'+name+'/');
   assert(await p.locator('h1').count(),name);
 }
 await p.fill('#old-links','https://corbensorenson.github.io/asi-stack-book/appendices/B_glossary.html#abc');
 await p.click('#convert');assert.equal(await p.locator('#moved a').first().getAttribute('href'),base+'appendices/B_glossary.html#abc');
 const old='https://the-asi-stack.corben-workmail.chatgpt.site';
 const route='explore/agents/?utm=1&utm=2#try-tools';
 const addresses=[old+'/'+route,old+'/explore/agents?utm=1&utm=2#try-tools',
   old+'/chapters/asi-is-a-stack-not-a-model.html#core-claim',
   old+'.invalid/'+route,old+'/missing.html',old+'//outside.invalid',old+'/latest/'+route,
   'https://other.chatgpt.site/'+route,old.replace('https://','https://name@')+'/'+route];
 await p.fill('#old-links',addresses.join('\n'));
 await p.click('#convert');
 await p.locator('#move-status').filter({hasText:'2 recognized'}).waitFor();
 assert.deepEqual(await p.locator('#moved a').evaluateAll(as=>as.map(a=>a.href)),
   [base+route,base+'chapters/asi-is-a-stack-not-a-model.html#core-claim']);
 const [exported]=await Promise.all([p.waitForEvent('download'),p.click('#export-links')]);
 const html=fs.readFileSync(await exported.path(),'utf8');
 assert(!html.includes(old) && html.includes(base+'explore/agents/?utm=1&amp;utm=2#try-tools'));
 // A local test server is not a trusted source. Exercise the actual public prefix.
 const publicExport=html.replaceAll(base,'https://corbensorenson.github.io/asi-stack-book/');
 await p.setInputFiles('#old-file',{name:'bookmarks.html',mimeType:'text/html',buffer:Buffer.from(publicExport)});
 await p.locator('#move-status').filter({hasText:'2 recognized · 0 fragments to check · 0 skipped'}).waitFor();
 await visit('explore/agents/');
 await require('./public_tools.cjs')(p,root);
 // Search the live index, follow the passage and check both reading widths.
 await visit('explore/search/');
 await p.fill('#question','How can I tell whether a memory update survived a restart?');
 await p.press('#question','Enter');
 const match=p.locator('#hits h2 a').first();
 await match.waitFor();
 const dest=await match.evaluate(a=>a.href);
 assert(dest.startsWith(base)&&dest.includes('#'),dest);
 await match.click();await p.waitForURL(dest);
 assert(await p.evaluate(()=>!!document.getElementById(location.hash.slice(1))));
 await visit('explore/search/');
 await p.selectOption('[name=within]','Research');
 await p.fill('#question','overwrite');await p.press('#question','Enter');
 await p.locator('#hits li small').first().filter({hasText:'Study'}).waitFor();
 for(const width of [390,1366]){
   await p.setViewportSize({width,height:850});
   for(const theme of ['light','dark']){
     await p.emulateMedia({colorScheme:theme==='light'?'dark':'light'});
     await p.evaluate(t=>localStorage.setItem('atlas.theme',t),theme);
     await visit('products/evidence-registry/study-cache-placement.html');
     assert.equal(await p.evaluate(()=>document.documentElement.dataset.theme),theme);
     assert.equal(await p.evaluate(()=>getComputedStyle(document.body).backgroundColor),
       theme==='light'?'rgb(255, 255, 255)':'rgb(16, 23, 39)');
   }
   await visit('chapters/coil-attention-cyclic-memory-and-recurrence-contracts.html');
   await p.locator('#core-claim > details > table').first().waitFor({state:'attached'});
   assert(await p.evaluate(()=>!!(document.querySelector('#problem').compareDocumentPosition(document.querySelector('#chapter-status'))&4)));
   assert(!await p.getByText('Export bookmarks',{exact:true}).isVisible());
   await p.locator('#reading-tools summary').filter({hasText:'Bookmarks'}).click();
   assert(await p.getByText('Export bookmarks',{exact:true}).isVisible());
 }
 for(const chapter of ['integrated-reference-architecture','resource-economics-and-token-budgets']){
   await visit('chapters/'+chapter+'.html?view=argument');
   await p.locator('.chapter-parts').waitFor();
   assert(await p.locator('#problem').isVisible());
   assert(!await p.locator('#source-crosswalk').isVisible());
   await p.locator('.chapter-parts a').filter({hasText:'Reference'}).click();
   await p.locator('.chapter-parts').waitFor();
   assert(await p.locator('#source-crosswalk').isVisible());
   await p.evaluate(()=>location.hash='core-claim');
   await p.locator('#core-claim').waitFor({state:'visible'});
 }
 await p.evaluate(()=>localStorage.removeItem('atlas.theme'));
 await p.emulateMedia({colorScheme:'light'});
 console.log('Ranked question, research filter, theme overrides, claim detail, bookmarks and linked chapter views passed.');
 for(const volume of ['reader/','papers/','']){
   await visit('explore/search/');
   await p.selectOption('[name=volume]',volume);
   await p.fill('#question','learning');await p.press('#question','Enter');
   const links=p.locator('#hits h2 a');
   await links.first().waitFor();
   const urls=await links.evaluateAll(as=>as.map(a=>a.href));
   assert(urls.length>1);
   for(const url of urls){
     assert(url.startsWith(base+volume),url);
     if(!volume)assert(!/^(reader|papers|products)\//.test(url.slice(base.length)),url);
   }
 }
 // Search remembers the last volume in this tab. Only All collections
 // exposes the filter for graph records.
 await p.selectOption('[name=volume]','all');
 await p.selectOption('[name=within]','Graph');
 await p.fill('#question','concept:attention-head');await p.press('#question','Enter');
 await p.locator('#hits h2 a').first().click();await p.waitForURL(base+'products/evidence-registry/knowledge-graph/?node=concept%3Aattention-head');
 await visit('explore/train/');await p.check('input[value=different]');await p.fill('#label','8');
 await p.getByRole('button',{name:'Run both clerks'}).click();await p.click('#save-ticket');
 await p.locator('#trip-message').filter({hasText:'Saved'}).waitFor();
 await visit('architecture/#compare');await p.click('#save-pair');
 await p.locator('#pair-status').filter({hasText:'Saved'}).waitFor();
 await visit('appendices/A_source_matrix.html');await p.locator('a[data-reference]:visible').first().press('Enter');
 await p.locator('dialog.source-address').waitFor();await p.keyboard.press('Escape');
 await p.close();
 if(!packet){const a=await make(base,1280);packet=await backup(a,base);await a.close()}
 const q=await make(base,390);
 await q.goto(base+'products/evidence-registry/knowledge-graph/dictionary.html');
 const alphabet=q.getByRole('navigation',{name:'Alphabet'});
 await alphabet.getByText('Z',{exact:true}).click();
 assert.equal(new URL(q.url()).hash,'#letter-Z');
 assert(await q.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Dictionary overflows on mobile');
 await q.goto(base+'explore/backup/');await q.locator('#backup-summary').filter({hasText:/marks/}).waitFor();
 async function preview(obj,expect){
   await q.evaluate(()=>document.querySelector('#pending-summary').textContent='');
   await q.setInputFiles('#restore-all',{name:'test.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(obj))});
   await q.waitForFunction(()=>!!document.querySelector('#pending-summary').textContent);
   const msg=await q.innerText('#pending-summary');console.log(msg);assert.match(msg,expect);
 }
 // An early bookmark identified the heading only. It cannot certify a quotation.
 const locationOnly={edition:'9dc787ac7689b98563782e649a5ab4a42f7c58e8',unit:'unit-21',
   page:'chapters/learning-theory-generalization-and-scaling-science.html',
   heading:'changing-the-learner-changes-the-claim',title:'59.7.9 Changing the learner changes the claim',
   source:'56492c57512b9397fa43afe1a31918502db21efa4cf47d783c9cb728fac3cadd'};
 await preview([locationOnly,{...locationOnly,excerpt:'Invented'}],/1 marks .* 1 rejected/);
 const changed=structuredClone(packet.data.marks);changed[0].excerpt+=' wrong';
 await preview(changed,/1 rejected/);assert(await q.isHidden('#confirm-all'));
 await preview(packet,/0 rejected/);
 await q.click('#confirm-all');await q.locator('#pending-summary').filter({hasText:/Merged/}).waitFor();
 await q.reload();await q.locator('#saved-all a').first().waitFor();
 await q.goto(base+'explore/notebook/');await q.waitForSelector('#shelf button');
 await q.goto(base+'explore/backup/');await q.locator('#backup-summary').filter({hasText:/marks/}).waitFor();
 const [dl]=await Promise.all([q.waitForEvent('download'),q.click('#download-all')]);
 const again=JSON.parse(fs.readFileSync(await dl.path()));
 assert.deepEqual(again.data.notes,packet.data.notes);assert.deepEqual(again.data.marks,packet.data.marks);
 await q.close();
 const plain=await make(base,390,false);
 for(const route of ['','explore/read/','reader/first-lesson.html','chapters/asi-is-a-stack-not-a-model.html','papers/','appendices/B_glossary.html']){
   await plain.goto(base+route);assert((await plain.innerText('body')).length>300,route);
 }
 await plain.close();assert.deepEqual(faults,[]);
 if(options.includes('--sweep'))await require('./sweep.cjs')(base,root,process.env.ASI_SWEEP_REPORT);
 console.log('Public navigation, text, local graphs, notebook, two exercises, citations, backup and script-free reading passed.');
}finally{if(faults.length)console.error(faults.slice(0,8));await browser.close();server.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
