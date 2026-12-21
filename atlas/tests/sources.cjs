const {chromium}=require('playwright'),assert=require('assert/strict'),fs=require('fs');
const [base,root,out]=process.argv.slice(2);
const read=p=>fs.readFileSync(p,'utf8'),json=p=>JSON.parse(read(p));
const records=json(root+'/explore/sources.json').records,inventory=json('sources/source_inventory.json'),chapters=json('book_structure.json').parts.flatMap(p=>p.chapters);
const hosted=records.filter(r=>r.hosted),unmapped=hosted.filter(r=>!r.uses.length);
assert.deepEqual(records.map(x=>x.id).sort(),inventory.map(x=>x.id).sort());
assert.equal(unmapped.length,6);assert.ok(unmapped.every(r=>r.unmapped&&r.id.startsWith('governed_intelligence_')));
assert.equal(hosted.length,68);
const reg=root+'/products/evidence-registry/bibliographies/';
let total=0;
for(const c of chapters){
 const uses=records.filter(r=>r.uses.some(u=>u.chapter===c.id)).map(r=>r.id);
 assert.deepEqual(uses.sort(),c.source_ids.sort());total+=uses.length;
 const bib=new Set(json(reg+c.id+'.json').map(x=>x.id));assert.ok(uses.every(x=>bib.has(x)));
}
assert.equal(total,1574);
const s=records.find(r=>r.id==='ext_shaw_transformer_mdl_2026');
assert.equal(s.year,'2026');assert.equal(s.hosted,'');assert.equal(s.uses.length,2);
assert.deepEqual(s.uses.map(u=>u.locators.map(x=>+x.split('=').pop()).sort((a,b)=>a-b)),[[8,9,44,46],[9,43]]);
for(const k of ['external',...s.uses.map(r=>r.chapter)])assert.ok(read(reg+k+'.bib').includes('{'+s.id+','));
(async()=>{
const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
try{
 const p=await b.newPage({permissions:['clipboard-read','clipboard-write'],viewport:{width:390,height:844}});
 p.setDefaultTimeout(5500);await p.goto(base+'explore/library/');
 for(const q of ['Shaw','Bridging Kolmogorov','2509.22445',s.id,'parity-start']){
   await p.fill('#sources [name=words]',q);
   assert.equal(await p.locator('#matches a[href="'+s.path+'"]').count(),1,q);
 }
 await p.fill('[name=words]','');await p.fill('[name=credit]','Shaw');
 await p.selectOption('[name=year]','2026');await p.selectOption('[name=chapter]',s.uses[0].chapter);
 await p.check('[name=hosted]');assert.equal(await p.locator('#matches a').count(),0);await p.uncheck('[name=hosted]');
 await p.locator('#matches a').first().focus();await p.keyboard.press('Enter');await p.waitForURL(base+s.path.slice(1));
 await p.click(':target summary');await p.click(':target button');
 const citation=await p.evaluate(()=>navigator.clipboard.readText());
 assert.ok(citation.includes(s.id)&&read(reg+'external.bib').includes(citation));
 await p.screenshot({path:out+'/shaw.png'});
 for(const u of s.uses){
   assert.equal(u.evidence_effect,'none');assert.ok(u.limit&&u.proposal);
   await p.click(':target a[href="'+u.url+'"]');await p.waitForSelector(':target');
   assert.equal(new URL(p.url()).hash,'#'+u.url.split('#')[1]);
   await p.goBack();assert.equal(p.url(),base+s.path.slice(1));
   await p.goto(base+'explore/search/');await p.fill('#question',u.url.split('#')[1]);await p.click('#ask button');
   await p.locator('#hits h2 a').first().click();await p.waitForSelector(':target');assert.equal(p.url(),base+u.url.slice(1));
   await p.goto(base+s.path.slice(1));
 }
 const plain=await b.newPage({javaScriptEnabled:false});await plain.goto(base+s.path.slice(1));assert.ok(await plain.locator('article').count()<=24);assert.equal(await plain.locator(':target a[href*="2509.22445v3#"]').count(),6);
 console.log(JSON.stringify({registered:records.length,hosted:hosted.length,unmapped:unmapped.map(x=>x.id),total,uses:2,pages:6,bibtex:3}));
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
