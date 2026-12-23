const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
const [base,root,out]=process.argv.slice(2),json=path=>JSON.parse(fs.readFileSync(path));
const sources=json(root+'/explore/sources.json').records,files=json(root+'/explore/routes.json').anchors;
const data=json('book_structure.json').parts.flatMap(p=>p.chapters);
const uses=data.flatMap(c=>c.source_ids.map(x=>c.id+'#'+x));
assert.deepEqual(sources.flatMap(s=>s.uses.map(u=>u.chapter+'#'+s.id)).sort(),uses.sort());
assert.deepEqual(sources.map(s=>s.id).sort(),json('sources/source_inventory.json').map(x=>x.id).sort());
assert.deepEqual(sources.filter(s=>s.hosted).map(s=>s.id).sort(),json('papers/paper_library.json').records.map(x=>x.source_id).sort());
let passages=0;
for(const s of sources){
 const [folder,id]=s.path.split('#');
 assert.ok(fs.readFileSync(root+folder,'utf8').includes('id="'+id+'"'));
 for(const u of s.uses){
   assert.equal(u.evidence_effect,'none');
   for(const addr of u.passages){
     const [f,k]=addr.slice(1).split('#');
     assert.ok(files[f].includes(k),addr);passages++;
   }
 }
}
console.log(sources.length,'sources',uses.length,'assignments',passages,'section references and 68 hosted papers');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
 const p=await b.newPage({viewport:{width:390,height:844}}),errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 p.setDefaultTimeout(6200);
 await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
 for(const unit of ['13','12','14','10','24']){
   await p.goto(base);const link=p.locator('.u-layer-links a[href$="unit-'+unit+'"]');
   await link.focus();await p.keyboard.press('Enter');
   const dest=p.locator('article:target');
   await dest.waitFor();assert.equal(await dest.getAttribute('id'),'unit-'+unit);
   assert.match(await dest.innerText(),/Challenge/);
 }
 await p.goto(base+'explore/library/');
 await p.fill('[name=words]','ext_shaw_transformer_mdl_2026');
 const link=await p.locator('#share-filters').getAttribute('href');
 assert.equal(new URL(p.url()).search,'');
 await p.goto(link);await p.locator('#matches a').first().click();
 assert.ok(p.url().endsWith('source-ext_shaw_transformer_mdl_2026'));
 await p.screenshot({path:out+'/shaw-390.png'});
 await p.goBack();assert.equal(await p.inputValue('[name=words]'),'ext_shaw_transformer_mdl_2026');
 await p.fill('[name=words]','undocumented-word-in-no-title');
 assert.match(await p.innerText('#found'),/No sources match/);
 for(const id of ['ext_shaw_transformer_mdl_2026','ext_drexler_cais_2019','adjudicated_persistence']){
   const r=sources.find(x=>x.id===id);
   await p.goto(new URL(r.path,base).href);
   const card=p.locator('article:target');
   const cite=card.locator('a[download]').first();
   assert.ok(decodeURIComponent(await cite.getAttribute('href')).includes(r.id));
   const use=r.uses.find(u=>u.passages.length)||r.uses[0];
   await card.locator('ol a').filter({hasText:use.title}).first().click();
   assert.equal(p.url(),new URL(use.url,base).href);
   await p.goBack();assert.equal(p.url(),new URL(r.path,base).href);
 }
 assert.deepEqual(errors,[]);
 console.log('Five keyboard routes, shared filters, no-match, citations, source and paper round trips OK');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
