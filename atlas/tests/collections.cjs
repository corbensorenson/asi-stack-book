const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict'),crypto=require('crypto');
const [base,root]=process.argv.slice(2);
const json=p=>JSON.parse(fs.readFileSync(root+'/explore/'+p+'.json'));
const manifest=json('manifest').files;
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
  const p=await b.newPage();
  p.setDefaultTimeout(6500);
  const visit=async path=>{assert.equal((await p.goto(base+path)).status(),200,path)};
  const receipt=async path=>{
    const r=await p.request.get(base+path),data=await r.body();
    assert.equal(r.status(),200,path);
    assert.equal(crypto.createHash('sha256').update(data).digest('hex'),manifest[path][0],path);
    return data;
  };
  await visit('explore/library/');
  assert.equal(await p.locator('main details').count(),68);
  const rows=Object.keys(manifest);
  for(const [name,rx,n]of [
    ['papers',/^papers\/(?!index\.html)[^/]+\.html$/,68],
    ['bibliographies',/^products\/evidence-registry\/bibliographies\/[^/]+\.html$/,90],
    ['courses',/^(training|inference)\/[^/]+\.html$/,22],
    ['appendices',/^appendices\/[^/]+\.html$/,14]]){
    const matches=rows.filter(x=>rx.test(x));console.log(name,matches.length);
    assert.equal(matches.length,n);
    for(const path of matches)assert.ok((await receipt(path)).includes('<h1'));
  }
  const bib=await p.locator('main a[href$=".bib"]').first().getAttribute('href');
  assert.ok((await receipt(bib.slice(1))).includes('@'));
  assert.ok((await receipt('papers/source/answerability_atlas_synthesis.pdf')).toString('ascii',0,5)==='%PDF-');
  await visit('papers/answerability_atlas_synthesis.html#appendix-a.-artifact-references-and-historical-reading-order');
  assert.equal(await p.locator(':target').count(),1);console.log('Article fragment, BibTeX, PDF OK');
  for(const path of ['explore/evidence/#asi-is-a-stack-not-a-model.core','products/evidence-registry/proof-declarations.html','products/evidence-registry/citation-history.html','products/evidence-registry/study-scoped-git.html']){
   await visit(path);assert.ok((await p.innerText('main')).length>500);
  }
  for(const [name,n] of [['evidence',89],['map',26]]){
    await visit('explore/'+name+'/');
    assert.equal(await p.locator('details.reading-group').count(),26);
    const entries=p.locator('details.reading-group article[id]');
    assert.equal(await entries.count(),n);
    const visible=await p.locator('main a:visible,main summary:visible,main button:visible').count();
    assert.ok(visible<95,name+' '+visible);
    for(const spot of [0,n-1]){
      const id=await entries.nth(spot).getAttribute('id');
      // A same-document fragment change makes no HTTP request.
      const url=base+'explore/'+name+'/#'+encodeURIComponent(id);
      await p.goto(url);
      assert.equal(p.url(),url);
      await p.locator(':target').waitFor({state:'visible'});
      assert.equal(await p.locator(':target').getAttribute('id'),id);
    }
    console.log(name,n,'entries, visible controls',visible,'first and last fragments restored');
  }
  const ast=json('directory').rows.find(r=>r[0]==='AST'&&r[3]==='Term');
  await visit(ast[2].slice(1));assert.equal(await p.locator(':target').count(),1);
  for(const page of ['subject-index','concordance']){
   const path='terminology/'+page+'.html';
   await visit(path);const link=p.locator('main a[href*="chapters/"][href*="#"]').first();
   const url=await link.evaluate(a=>a.href);
   await p.goto(url);assert.equal(await p.locator(':target').count(),1);
   await p.goBack();assert.equal(p.url(),base+path);
  }
  console.log('Evidence, AST, subject, concordance and return OK');
  await visit('explore/frontier/');
  for(const r of json('frontier').records){
    const el=p.locator('article[id="'+r.id+'"]');
    assert.equal(await el.count(),1,r.id);
    assert.ok(r.rival&&r.limit&&r.next&&r.reverse&&r.reviewed&&r.source,r.id);
  }
  await p.click('summary:text("Can I rank these results?")');
  assert.match(await p.innerText('details[open]'),/scoped Git/);
  console.log('22 qualified records including correction and forecasts');
  await visit('explore/search/');await p.context().setOffline(true);
  await p.fill('#question','Gemma');await p.click('#ask button');await p.waitForSelector('#search-status:text("retry"), #search-status:text("try again")');
  await p.context().setOffline(false);await p.click('#ask button');await p.waitForSelector('#hits h2');
  console.log('Network interruption and successful retry');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
