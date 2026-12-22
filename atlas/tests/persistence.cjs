// Synthetic, isolated browser profiles only. Never accept a hosted target.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs'),os=require('os'),path=require('path');
const [base,out,overlay]=process.argv.slice(2);
assert.equal(new URL(base).hostname,'127.0.0.1');
const canary='NEVER-SHARE-'+require('node:crypto').randomUUID(),sent=[],errors=[],results=[];
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'atlas-storage-'));
let ctx;
const check=(name,got,want)=>{assert.deepEqual(got,want,name);results.push({name,got,want});console.log(name)};
async function launch(){
 ctx=await chromium.launchPersistentContext(profile,{executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE,acceptDownloads:true});
 ctx.setDefaultTimeout(5000);
 await ctx.route('**/*',async r=>{
  const req=r.request();if((req.url()+(req.postData()||'')).includes(canary))sent.push('outbound');
  if(!req.url().startsWith(base))return r.abort();
  const rel=req.url().slice(base.length);
  if(overlay&&['explore/notebook.js','explore/store.js'].includes(rel))return r.fulfill({path:path.resolve('atlas/web',rel.split('/').pop())});
  if(overlay&&rel==='explore/notebook/'){
    const html=await (await r.fetch()).text();
    const start=html.indexOf('<p>Notes stay'),end=html.indexOf('</script>',html.indexOf('src="/explore/notebook.js"'))+9;
    assert.ok(start>0&&end>start);
    return r.fulfill({contentType:'text/html',body:html.slice(0,start)+fs.readFileSync('atlas/notebook.html','utf8')+html.slice(end)});
  }
  return r.continue();
 });
}
const open=async(init)=>{
 const p=await ctx.newPage();if(init)await p.addInitScript(init);
 p.on('pageerror',e=>errors.push(e.message));
 await p.goto(base+'explore/notebook/');
 await p.waitForSelector('#note:visible');return p;
};
const shelf=async p=>p.locator('#shelf button').allTextContents();
const status=async(p,t)=>p.waitForFunction(t=>document.querySelector('#notes-status').innerText.includes(t),t);
const edit=(p,text)=>p.locator('#fields textarea').first().fill(text);
const click=async(p,s,msg)=>{await p.evaluate(()=>document.querySelector('#notes-status').textContent='');await p.click(s);if(msg)await status(p,msg)};
const save=(p,msg='Saved on this device')=>click(p,'#note button.primary',msg);
const file=async(p,sel)=>{
 const d=p.waitForEvent('download');await p.click(sel);const b=fs.readFileSync(await (await d).path(),'utf8');return b;
};
const restore=async(p,v,msg)=>{
 await p.evaluate(()=>document.querySelector('#notes-status').textContent='');
 await p.setInputFiles('#restore',{name:'backup.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(v))});await status(p,msg);
};
async function fixture(p,n,len=0,start=0){
 return p.evaluate(async([n,len,start])=>{
  const store=researchStore(),f=await (await fetch('/explore/frontier.json')).json(),notes=[];
  for(let i=0;i<n;i++)notes.push(await store.seal({fields:['fixture-'+(start+i),...Array(7).fill('a'.repeat(len))],original:f.records[0],revision:f.book,scenario:null}));
  return {schema:'atlas-notes/1',notes};
 },[n,len,start]);
}
(async()=>{
 try{
 await launch();const a=await open(),b=await open();
 await edit(a,canary);await save(a);await edit(b,'beta');await save(b);
 await a.waitForFunction(()=>document.querySelectorAll('#shelf button').length===2);
 check('two inserts and tab refresh',await shelf(a),[canary,'beta']);
 const pub=await file(a,'#packet');check('public fields',Object.keys(JSON.parse(pub)).sort(),['follow','id','release','revision','schema','scope','source']);check('packet private marker',pub.includes(canary),false);
 await b.locator('#shelf button').first().click();await edit(b,'second draft');await edit(a,'first edit');await save(a);await save(b,'Conflict');
 check('concurrent edit retained',await b.locator('#fields textarea').first().inputValue(),'second draft');
 await click(b,'#fork','Saved on');check('fork preserves both',(await shelf(b)).length,3);
 await b.locator('#shelf button').first().click();await edit(a,'edited again');await save(a);
 await click(b,'#remove','Conflict');check('stale delete cannot discard edit',(await shelf(a))[0],'edited again');
 await edit(b,'pending');await click(a,'#remove','Saved on');await save(b,'Conflict');
 check('edit after delete retained',(JSON.parse(await file(b,'#draft'))).notes[0].data.fields[0],'pending');
 await a.locator('#shelf input').first().check();check('individual export',JSON.parse(await file(a,'#backup')).notes.length,1);
 await a.locator('#shelf input').first().uncheck();const backup=JSON.parse(await file(a,'#backup'));
 await restore(a,backup,'Saved on');check('duplicate restore',(await shelf(a)).length,2);
 await ctx.close();await launch();const p=await open();
 check('profile restart',await shelf(p),['beta','second draft']);
 const clear=async()=>{await p.evaluate(async()=>{localStorage.clear();const req=indexedDB.open('asi-investigations');await new Promise(ok=>{req.onsuccess=()=>{const t=req.result.transaction('research','readwrite');t.objectStore('research').clear();t.oncomplete=()=>{req.result.close();ok()}}})});await p.reload();await p.waitForSelector('#note:visible')};
 await clear();await restore(p,await fixture(p,298),'Saved on');
 for(const n of [299,300,301]){
  await p.click('#fresh');await edit(p,'actual-'+n);await save(p,n===301?'300-note limit':'Saved on');
  check('save '+n,(await shelf(p)).length,Math.min(n,300));
 }
 await p.screenshot({path:out+'/limit.png'});
 check('300 rows round trip',JSON.parse(await file(p,'#backup')).notes.length,300);
 await clear();await restore(p,await fixture(p,200),'Saved on');await restore(p,await fixture(p,150,0,400),'300-note limit');
 check('combined restore rejected',(await shelf(p)).length,200);
 const bad=await fixture(p,3);bad.notes[1].data.fields[0]='tampered';
 await restore(p,bad,'Rejected');check('invalid middle record',JSON.parse(await file(p,'#subset')).notes.length,2);
 await clear();
 const legacy=JSON.stringify(await fixture(p,301));
 await p.evaluate(s=>localStorage.setItem('atlas.notebook.v1',s),legacy);await p.reload();await p.waitForSelector('#recovery:visible');
 check('raw unchanged',(await file(p,'#raw'))===legacy,true);
 check('all historical rows',await p.locator('#salvage input').count(),301);
 await p.screenshot({path:out+'/recovery.png'});
 await click(p,'#repair','Saved on');check('bounded recovery',(await shelf(p)).length,300);
 await clear();await restore(p,await fixture(p,160,4900),'Rejected');
 await click(p,'#subset','5 MB');check('oversized collection unchanged',(await shelf(p)).length,0);
 for(const mode of ['quota','abort','denied']){
  const denied=await open({quota:()=>{IDBObjectStore.prototype.put=()=>{throw new DOMException('Full quota','QuotaExceededError')}},
   abort:()=>{const put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(...args){const r=put.apply(this,args);this.transaction.abort();return r}},
   denied:()=>{IDBFactory.prototype.open=()=>{throw Error('denied')}}}[mode]);
  await edit(denied,canary);await save(denied,'Rejected');
  check(mode+' leaves exportable draft',JSON.parse(await file(denied,'#draft')).notes[0].data.fields[0]===canary,true);
  await denied.close();
 }
 check('outbound marker',sent,[]);check('page errors',errors,[]);
 }finally{await ctx?.close();fs.rmSync(profile,{recursive:true});fs.writeFileSync(out+'/persistence.json',JSON.stringify(results,(k,v)=>typeof v==='string'?v.replaceAll(canary,'[synthetic]'):v,2))}
})().catch(e=>{console.error(e);process.exitCode=1});
