// Only ephemeral synthetic browser profiles and loopback data are used.
const {chromium}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict'),os=require('node:os'),path=require('node:path');
const [base,recovery,out,v9,v11,v13,v15,v17,v19,v21,v23,v25,v27,v29,v31]=process.argv.slice(2),cfg={executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE};
const errors=[];
const page='chapters/asi-is-a-stack-not-a-model.html',profile=fs.mkdtempSync(path.join(os.tmpdir(),'reading-test-'));
const file=d=>({name:'test.json',mimeType:'application/json',buffer:Buffer.from(typeof d==='string'?d:JSON.stringify(d))});
async function grab(p,selector){
 const [d]=await Promise.all([p.waitForEvent('download'),p.locator(selector).click()]);
 return fs.readFileSync(await d.path(),'utf8');
}
async function open(ctx,url,old){
 const p=await ctx.newPage();p.setDefaultTimeout(8500);
 p.on('pageerror',e=>errors.push([old||'candidate',p.url(),e.stack?.slice(0,360)]));
 await p.route('**/*',r=>{
   if(!r.request().url().startsWith(base))return r.abort();
   if(!old)return r.continue();
   const name=decodeURIComponent(new URL(r.request().url()).pathname.slice(1));
   if(name.includes('..'))return r.abort();
   const f=path.join(path.resolve(recovery,old),name);
   return fs.existsSync(f)&&fs.statSync(f).isFile()?r.fulfill({path:f}):r.abort();
 });
 await p.goto(base+url);
 return p;
}
async function restore(p,v,expect){
 await p.evaluate(()=>document.querySelector('#pending-summary').textContent='');
 await p.setInputFiles('#restore-all',file(v));
 await p.waitForFunction(()=>document.querySelector('#pending-summary').textContent.length>0);
 assert.match(await p.innerText('#pending-summary'),expect);
}
async function start(ctx){
 const p=await open(ctx,'explore/backup/');
 await p.locator('#backup-summary').filter({hasText:/marks/}).waitFor();
 return p;
}
async function confirm(p){
 await p.click('#confirm-all');
 await p.waitForFunction(()=>/Merged|Temporary merge/.test(document.querySelector('#pending-summary').textContent));
}
(async()=>{
 let c;
 const b=await chromium.launch(cfg);
 try{
 const marks=[];
 const versions=['v4','v6','integrated/site',v9,v11,v13,v15,v17,v19,v21,v23,v25,v27,v29,v31].filter(Boolean);
 for(const old of versions){
   const p=await open(b,page+'#core-claim',old);
   await p.locator('#core-claim .atlas-actions button').first().click();
   await p.locator('#reading-tools [role=status]').filter({hasText:/Saved/}).waitFor();
   const packet=JSON.parse(await grab(p,'button:text("Export bookmarks")'));
   assert.equal(packet.marks.length,1);marks.push(packet.marks[0]);await p.close();
 }
 console.log('Captured',marks.length,'bookmarks with their original readers');
 const firstCompatible=marks[versions.indexOf(v11)];
 // Force a layout difference even if the headless browsers happened to align.
 if(v11&&v13&&v15)marks[versions.indexOf(v15)].position=firstCompatible.position+317;
 const mixed={schema:'passages/3',marks:[...marks,...[{section:'f'.repeat(64)},{excerpt:'foreign'},{edition:'0'.repeat(40)},{unit:'unit-99'},{heading:'absent'}].map(x=>({...marks[1],...x}))]};
 c=await chromium.launchPersistentContext(profile,{...cfg,viewport:{width:390,height:844}});
 let p=await start(c);
 for(const mark of marks.slice(2)){
   if(mark.edition===await p.locator('meta[name=book-revision]').getAttribute('content')){
     const r=await p.evaluate(m=>citations.resolve('#'+encodeURIComponent(JSON.stringify([m.edition,m.release,m.id]))),mark);
     assert.equal(r.excerpt,mark.excerpt);
   }
   for(const patch of [{position:0.25},{release:'0'.repeat(64)},{packet_sha256:'f'.repeat(64)},{excerpt:'tampered'}]){
     await restore(p,{schema:'passages/3',marks:[{...mark,...patch}]},/1 rejected/);
   }
 }
 const duplicates=marks.length-new Set(marks.map(m=>[m.edition,m.page,m.heading].join('/'))).size;
 await restore(p,mixed,new RegExp((marks.length-duplicates)+' marks.*'+duplicates+' duplicates.*5 rejected'));
 if(v11&&v13&&v15)assert.match(await p.innerText('#preview-all'),/first saved position/);
 assert.equal(JSON.parse(await grab(p,'#rejected-all')).length,5);
 assert.match(await p.innerText('#backup-summary'),/0 marks/);
 await confirm(p);
 if(v11&&v13&&v15){
   const saved=JSON.parse(await grab(p,'#download-all')).data.marks;
   assert.deepEqual(saved.find(m=>m.release===firstCompatible.release),firstCompatible);
   for(const version of [v29,v31].filter(Boolean)){
     const mark=marks[versions.indexOf(version)];
     assert.deepEqual(saved.find(m=>m.release===mark.release),mark);
   }
 }
 await p.locator('#saved-all a[data-archive]').first().waitFor();
 assert.match(await p.innerText('#saved-all'),/Original excerpt/);
 await restore(p,mixed,new RegExp(marks.length+' duplicates.*5 rejected'));
 await p.click('#undo-all');
 await p.waitForFunction(()=>document.querySelector('#backup-summary').textContent.includes('0 marks'));
 await restore(p,{bookmarks:['1/0','1/0','99/9'],last:'1/0',mode:'dark',size:19,sans:true},/1 marks.*4 preferences.*1 duplicates.*1 rejected/);
 await confirm(p);
 const m=await p.locator('#saved-all a').first().getAttribute('href');
 assert.match(m,/unit-01.*#the-change-that-worked/);
 for(const input of ['#read/1/0','#map/24','https://example.invalid/#compare/27/33','/architecture/?v=2&a=google%2Fgemma-3-12b-pt&b=google%2Fgemma-4-12B-it&tokens=8192&retention=bounded#compare']){
   await p.fill('#old-url',input);await p.press('#old-url','Enter');
   const href=await p.locator('#resolved a').getAttribute('href');
   assert.ok(href.startsWith('/')&&!href.includes('example.invalid'));
 }
 await p.fill('#old-url','#read/0/9');await p.press('#old-url','Enter');
 await p.locator('#resolved').filter({hasText:'Unrecognized'}).waitFor();
 const note=await p.evaluate(async()=>{
   const data=await citations.load('calculator');
   const scenario=calculator(data).comparison(['google/gemma-3-12b-pt','google/gemma-4-12B-it'],8192,'bounded');
   const {book,records}=await citations.load('frontier');
   return researchStore().seal({uid:crypto.randomUUID(),version:1,revision:book,fields:['Synthetic note',...Array(7).fill('')],original:records[0],scenario});
 });
 await restore(p,{schema:'atlas-notes/2',notes:[note]},/1 notes.*1 comparisons/);await confirm(p);
 const packet=JSON.parse(await grab(p,'#download-all'));
 assert.deepEqual(packet.data.counts,{marks:1,notes:1,comparisons:1,preferences:4});
 assert.match(await grab(p,'#download-text'),/Synthetic note/);
 await restore(p,{...packet,checksum:'x'},/checksum mismatch/);
 await restore(p,'{bad',/No changes/);
 await restore(p,' '.repeat(10000001),/too large/);
 const before=JSON.parse(await grab(p,'#download-all'));
 assert.deepEqual(before,packet);
 await restore(p,{schema:'atlas-notes/2',notes:[await p.evaluate(async d=>researchStore().seal({...d,version:d.version+1}),note.data)]},/1 rejected/);
 assert.deepEqual(JSON.parse(await grab(p,'#download-all')),packet);
 await p.screenshot({path:out+'/backup-390.png'});
 await c.close();c=await chromium.launchPersistentContext(profile,cfg);
 p=await start(c);
 assert.deepEqual(JSON.parse(await grab(p,'#download-all')),packet);
 await p.goto(base+'explore/notebook/');await p.locator('#shelf button').first().click();
 await p.locator('#selected').filter({hasText:'8192'}).waitFor();
 await p.goto(base+'explore/backup/');await p.locator('#saved-all a').first().click();assert.equal(p.url(),new URL(m,base).href);await p.locator('#reading-tools button').first().waitFor();
 assert.equal(await p.evaluate(()=>document.documentElement.dataset.theme),'dark');
 assert.equal(JSON.parse(await grab(p,'button:text("Export bookmarks")')).marks.length,1);
 console.log('Passage identity, quarantine, duplicates, undo, old links, comparison, settings, restart and next read OK');
 for(const denial of ['denied','quota','offline']){
   const ctx=await b.newContext();
   await ctx.addInitScript(kind=>{
     if(kind==='denied')Object.defineProperty(window,'indexedDB',{get(){throw new DOMException('Denied','SecurityError')}});
     if(kind==='quota')IDBObjectStore.prototype.put=()=>{throw new DOMException('Full','QuotaExceededError')};
   },denial);
   const q=await start(ctx);
   if(denial==='offline'){
     await q.route('**/history-v6.json',r=>r.abort());
     await restore(q,{schema:'passages/3',marks:[marks[1]]},/1 rejected/);
     assert.deepEqual(JSON.parse(await grab(q,'#rejected-all'))[0].original,marks[1]);
   }else{
     await restore(q,packet,/1 notes/);await confirm(q);
     assert.match(await q.innerText('#backup-summary'),/Temporary/);
     assert.deepEqual(JSON.parse(await grab(q,'#download-all')),packet);
   }
   await ctx.close();
 }
 assert.deepEqual(errors,[]);
 console.log('Blocked storage, quota and offline recovery OK');
 }finally{await c?.close();await b.close();fs.rmSync(profile,{recursive:true,force:true})}
})().catch(e=>{console.error(e);process.exitCode=1});
