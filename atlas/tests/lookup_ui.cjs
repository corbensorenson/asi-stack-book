// Only the directed exact lookups from the release order. No discovery scoring.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs');
const [base,site,out]=process.argv.slice(2);
const compact=JSON.parse(fs.readFileSync(site+'/agent/compact/unit-19/architecture-tournaments-need-full-costs.json'));
const edition=JSON.parse(fs.readFileSync(site+'/agent-index.json')).source_commit;
assert.equal(compact.source_commit,edition);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
  const p=await b.newPage({viewport:{width:390,height:844}}),errors=[];
  p.setDefaultTimeout(6500);
  p.on('pageerror',e=>errors.push(e.message));
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  await p.goto(base);await p.locator('.u-search').click();
  async function search(value){
    await p.fill('#question',value);await p.press('#question','Enter');
    await p.waitForFunction(()=>{const t=document.querySelector('#search-status').textContent;return t&&!t.startsWith('Looking')});
    assert.equal(p.url(),base+'explore/search/');
    return p.locator('#hits h2 a').first().getAttribute('href');
  }
  assert.ok(await search('Which cases disappeared?'));
  await p.locator('#hits h2 a').first().click();await p.goBack();
  await p.locator('#hits h2 a').first().waitFor();
  await p.locator('#ask button[type=reset]').click();
  await p.waitForFunction(()=>document.activeElement.id==='question');
  await p.check('[value=exact]');
  for(const [key,suffix] of [
   ['governed-usefulness.held-out-local-policy-effect','#review-governed-usefulness.held-out-local-policy-effect'],
   ['asi-is-a-stack-not-a-model#core-claim','#core-claim'],
   ['ext_shaw_transformer_mdl_2026','#source-ext_shaw_transformer_mdl_2026'],
   ['unit-19#architecture-tournaments-need-full-costs',compact.url.split('/asi-stack-book')[1]]]){
     const target=await search(key);assert.ok(target.endsWith(suffix),target);
     console.log(key,target);
     if(key.startsWith('governed')){
       assert.match(await p.innerText('#hits'),/Withdrawn.*freshness/);
       await p.screenshot({path:out+'/p4-lookup.png'});
     }
  }
  await p.fill('#question','claim:missing');await p.press('#question','Enter');
  await p.locator('#search-status').filter({hasText:'Unknown identifier'}).waitFor();
  assert.equal(await p.locator('#hits li').count(),0);
  await p.check('[value=text]');await p.fill('#question','zz-no-such-passage-999');await p.press('#question','Enter');
  await p.locator('#search-status').filter({hasText:'No matching record'}).waitFor();
  assert.deepEqual(errors,[]);
  console.log(edition,'literal, return, clear, unknown and missing text OK');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
