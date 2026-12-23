const {chromium}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict');
const [base,out,site]=process.argv.slice(2),errors=[];
async function download(p,id){
 const [d]=await Promise.all([p.waitForEvent('download'),p.click(id)]);
 return fs.readFileSync(await d.path(),'utf8');
}
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
 async function page(){
   const p=await b.newPage({viewport:{width:390,height:844}});
   p.setDefaultTimeout(6000);
   p.on('pageerror',e=>errors.push(e.message));
   await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
   return p;
 }
 const p=await page();
 await p.goto(base+'explore/train/');
 await p.check('input[value=different]');await p.getByRole('button',{name:'Run both clerks'}).click();
 await p.click('#save-ticket');await p.locator('#trip-message').filter({hasText:'Saved'}).waitFor();
 await p.goto(base+'architecture/#compare');await p.click('#save-pair');
 await p.locator('#pair-status').filter({hasText:'Saved'}).waitFor();
 const id='governed-usefulness.held-out-local-policy-effect';
 await p.goto(base+'explore/decisions/'+id+'/');await p.getByText('Save with a note').click();
 await p.locator('#fields textarea').nth(1).fill('PRIVATE-GUESS');
 await p.click('#note button.primary');await p.locator('#shelf button').nth(2).waitFor();
 const data=await download(p,'#backup');assert.equal(JSON.parse(data).notes.length,3);
 const q=await page();await q.goto(base+'explore/notebook/');await q.waitForSelector('#note:visible');
 await q.setInputFiles('#restore',{name:'notes.json',mimeType:'application/json',buffer:Buffer.from(data)});
 await q.locator('#shelf button').nth(2).waitFor();
 const pin=require('crypto').createHash('sha256').update(fs.readFileSync(site+'/explore/manifest.json')).digest('hex');
 for(const i of [0,1,2]){
   await q.locator('#shelf button').nth(i).click();
   await q.waitForFunction(i=>JSON.parse(document.querySelector('#preview').textContent).id.endsWith(['booking-key','parameter-history-reader','policy-effect'][i]),i);
   if(i===1)await q.check('#include');
   if(i===2)assert.match(await q.innerText('#now'),/withdraw/);
   const md=await download(q,'#markdown'),data=await download(q,'#packet');
   assert.ok(!(md+data).includes('PRIVATE-GUESS'));
   const packet=JSON.parse(data);
   assert.equal(!!packet.scenario,i===1);
   for(const k of ['source','revision','id','release','scope'])assert.ok(md.includes(packet[k]));
   const path=out+'/public-'+i+'.json';
   fs.writeFileSync(path,data);
   const reply=require('child_process').execFileSync('python3',['-ISB',site+'/explore/open_packet.py',site,pin,path,packet.id]);
   assert.equal(JSON.parse(reply).source,packet.source);
   console.log('Profile round trip and offline verification',packet.id);
 }
 await q.screenshot({path:out+'/shelf-390.png'});
 await q.click('#remove');await q.waitForSelector('#undo-note:visible');await q.click('#undo-note');
 await q.locator('#shelf button').nth(2).waitFor();
 await q.fill('#filter-saved','train 42');assert.equal(await q.locator('#shelf button').count(),1);
 assert.deepEqual(errors,[]);
 console.log('Delete, undo, filter and privacy OK');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
