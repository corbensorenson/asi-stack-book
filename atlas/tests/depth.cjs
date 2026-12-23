const {chromium}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict');
const [base,root,out]=process.argv.slice(2),read=f=>fs.readFileSync(root+'/'+f,'utf8');
const units=JSON.parse(read('reader/conclusion-claim-crosswalk.json')).units;
const links=JSON.parse(read('explore/routes.json')).anchors;
const manifest=JSON.parse(read('explore/citation-index.json'));
let count=0,points=0;
const load=f=>JSON.parse(read(f).match(/<script type="application\/json" id="u-depth">(.*?)<\/script>/)[1]);
for(const u of units){
 const unit=load(u.public_path);
 for(const o of u.owners){
  const doc=load(o.live_technical_path);
  assert.ok(unit.choices.some(([x])=>x.startsWith(o.live_technical_path+'#')));
  assert.ok(doc.choices.some(([x])=>x.startsWith(u.public_path+'#')));
  count++;
 }
 for(const f of [u.public_path,...u.owners.map(o=>o.live_technical_path)]){
  const d=load(f);
  for(const [url] of [...d.choices,...Object.values(d.pairs).flat()]){
    const [path,id]=url.split('#');assert.ok(links[path]?.includes(id),url);
  }
  points+=Object.keys(d.pairs).length;
  assert.match(read(f),/class="u-outline".*?<li>/);
 }
}
console.log(units.length,'units,',count,'bidirectional mappings,',points,'specific jumps, outlines and target IDs OK');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 const issues=[];
 try{
  const p=await b.newPage({viewport:{width:390,height:844},permissions:['clipboard-read','clipboard-write']});
  p.setDefaultTimeout(6500);
  p.on('pageerror',e=>issues.push(e.message));
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  const unit=units[0].public_path;
  const visit=async path=>{await p.goto(base+path);await p.waitForSelector('.atlas-actions button');};
  const reveal=async id=>{
    const d=p.locator('#'+id+' > .atlas-actions > details');
    if(!await d.evaluate(el=>el.open))await d.locator(':scope > summary').click();
    await d.locator('a[data-depth]').first().waitFor();
  };
  await visit(unit);
  await p.screenshot({path:out+'/reading-390.png'});
  await reveal('the-change-that-worked');
  await p.locator('[data-depth]').first().click();
  assert.match(p.url(),/system-boundaries-and-authority.html#cross-owner-git/);
  await p.reload();
  await p.getByText('Return to passage',{exact:true}).first().click();
  assert.ok(p.url().endsWith('#the-change-that-worked'));
  await reveal('the-change-that-worked');
  console.log('Hops',await p.locator('#the-change-that-worked > .atlas-actions a').evaluateAll(rows=>rows.map(a=>a.getAttribute('href'))));
  await p.locator('#the-change-that-worked > .atlas-actions a[data-hop][href$="/chapters/asi-is-a-stack-not-a-model.html"]').first().click();
  const anchor='why-existing-approaches-are-insufficient';
  await p.locator('#'+anchor+' > .atlas-actions button').first().click();
  await p.locator('#reading-tools [role=status]').filter({hasText:'Saved'}).waitFor();
  await reveal(anchor);
  await p.locator('#'+anchor+' > .atlas-actions a[href*="ext_drexler_cais_2019"]').first().click();
  await p.locator(':target').first().waitFor();
  await p.getByText('Return to passage',{exact:true}).first().click();
  assert.equal(new URL(p.url()).hash,'#'+anchor);
  await p.goto(base);await p.locator('.u-resume button').click();await p.reload();assert.ok(await p.locator('.u-resume').isHidden());
  console.log('Reader, depth, reload, evidence source, saved passage, return and resume dismissal OK');
  await p.setViewportSize({width:1366,height:800});
  await visit('chapters/reflexive-model-world-systems.html#visibility-test');
  await reveal('visibility-test');
  await p.locator('#visibility-test > .atlas-actions button').filter({hasText:'Copy citation'}).click();
  await p.waitForFunction(()=>document.querySelector('#reading-tools').innerText.includes('Copied'));
  assert.match(await p.evaluate(()=>navigator.clipboard.readText()),/2\/8.*4\/10/);
  await p.emulateMedia({media:'print'});
  assert.ok(await p.locator('#visibility-test .u-reality').isVisible());
  await p.emulateMedia({media:'screen'});
  await p.locator('#visibility-test .u-reality a').click();
  assert.match(p.url(),/unit-11-.*#visibility-test/);
  await p.goBack();assert.match(p.url(),/reflexive-model-world-systems.html#visibility-test/);
  await p.locator('#atlas-bar button.u-theme').click();
  await p.screenshot({path:out+'/chapter34-dark.png'});
  assert.deepEqual(issues,[]);
  console.log('Chapter 34 independent ledger limit survives print and copied citation. Unit 11 round trip OK');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
