const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs');
const [old,base,out]=process.argv.slice(2);
assert.notEqual(old,base);for(const u of [old,base])assert.equal(new URL(u).hostname,'127.0.0.1');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
  const ctx=await b.newContext(),p=await ctx.newPage();
  const get=async url=>(await ctx.request.get(url)).json();
  const h=await get(base+'explore/history.json'),v4=await get(old+'agent-index.json'),current=await get(base+'agent-index.json');
  assert.equal(h.previous,v4.source_commit);assert.equal(h.book,current.source_commit);assert.notEqual(h.previous,h.book);
  const changed=Object.entries(h.pages).filter(([k,r])=>r.added.length).map(([k])=>k);
  assert.equal(changed.length,2);
  const paths=[...changed,v4.investigations.reader.split('#')[0],'chapters/asi-is-a-stack-not-a-model.html'];
  const grab=async(p,sel,name)=>{
    const w=p.waitForEvent('download');await p.click(sel);await(await w).saveAs(out+'/'+name);
    return JSON.parse(fs.readFileSync(out+'/'+name));
  };
  const q=await b.newPage();
  for(const page of [p,q]){page.setDefaultTimeout(7000);await page.route('https://corbensorenson.github.io/**',r=>r.abort())}
  for(const path of paths){
    await p.goto(old+path);
    const k=Object.keys(h.pages[path].entries).find(k=>k==='parameter-history-reader')||Object.keys(h.pages[path].entries)[0];
    await p.locator('section[id="'+k+'"] .atlas-actions button').first().click();
    assert.equal(new URL(p.url()).hash,'#'+k);
  }
  const marks=await grab(p,'button:text("Export bookmarks")','earlier-marks.json');
  assert.equal(marks.marks.length,4);
  await p.goto(old+'explore/notebook/?id=atlas-original-proceed-decision');
  await p.waitForSelector('#note:visible');await p.locator('#fields textarea').first().fill('Earlier decision');
  await p.setInputFiles('#scenario',out+'/chromium-gemma.json');await p.waitForSelector('#selected:text("8192")');
  await p.click('#note button.primary');await p.waitForSelector('#shelf button');
  await grab(p,'#backup','earlier-notes.json');
  await q.goto(base+paths[2]);await q.waitForSelector('#reading-tools button');
  assert.equal(await q.evaluate(()=>localStorage.getItem('atlas.reading.v2')),null);
  async function upload(buffer){
   const pending=q.waitForEvent('filechooser');await q.click('button:text("Import bookmarks")');
   await(await pending).setFiles({name:'import.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(buffer))});
  }
  await upload(marks);await q.waitForSelector('#reading-tools :text("Imported")');
  const bad=structuredClone(marks);bad.marks[0].page='../../fake';await upload(bad);
  await q.waitForSelector('#reading-tools :text("Invalid")');
  await q.click('button:text("Saved passages")');
  await q.waitForFunction(()=>document.querySelectorAll('dialog a[data-archive]').length===4);
  const links=await q.locator('dialog a[data-archive]').evaluateAll(as=>as.map(a=>a.href));
  assert.equal(await q.locator('dialog a:text("Added")').count(),2);
  await q.screenshot({path:out+'/cross-edition.png'});
  for(const [i,url]of links.entries()){
    await q.goto(url);assert.ok(url.includes(h.previous+'/'+marks.marks[i].page+'#'+marks.marks[i].heading));
    assert.equal(await q.locator('section:target').count(),1);
    assert.ok((await q.innerText('section:target')).includes(h.pages[paths[i]].entries[marks.marks[i].heading].section));
  }
  await q.goto(base+'explore/notebook/');await q.waitForSelector('#note:visible');
  assert.equal(await q.locator('#shelf button').count(),0);
  await q.setInputFiles('#restore',out+'/earlier-notes.json');await q.waitForSelector('#shelf button');
  assert.match(await q.textContent('#now'),/Changed/);assert.match(await q.textContent('#selected'),/8192/);
  await q.locator('#fields textarea').nth(7).fill('Revised interpretation');await q.click('#fork');
  await q.waitForFunction(()=>document.querySelectorAll('#shelf button').length===2);
  await q.locator('#shelf button').first().click();assert.equal(await q.locator('#fields textarea').nth(7).inputValue(),'');
  console.log('Verified original citations',links.length,'additions',changed.length,'fork and restore OK',v4.source_commit,current.source_commit);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
