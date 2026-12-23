const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict');
const [base,root]=process.argv.slice(2), read=k=>JSON.parse(fs.readFileSync(root+'/'+k+'.json'));
const old=read('explore/data/legacy'), routes=read('explore/routes');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
  const ctx=await b.newContext({viewport:{width:390,height:844}});
  ctx.setDefaultTimeout(6500);
  const blocked=[];
  await ctx.route('https://corbensorenson.github.io/**',r=>{blocked.push(r.request().url());return r.abort()});
  for(const [path,key] of [['architecture/layers','models'],['explore/data/models','models'],['explore/data/book','units'],['explore/routes','crosswalk']]){
   const d=read(path);d[key].reverse();
   await ctx.route(base+path+'.json',r=>r.fulfill({json:d}));
  }
  let p=await ctx.newPage();
  const open=async h=>{await p.goto('about:blank');await p.goto(base+'explore/'+h,{waitUntil:'commit'})};
  await open('?from=old#compare/27/33');await p.waitForSelector('#a');
  for(const [key,i]of [['a',27],['b',33]])assert.equal(await p.inputValue('#'+key),old.models[i]);
  await open('#map/19');await p.waitForURL('**/map/#unit-19');
  await open('#read/19/14');await p.waitForSelector('#parameter-history-reader');
  await p.getByText('Reading options',{exact:true}).click();
  await p.click('.reading-options button:text("Larger")');
  await p.locator('.atlas-actions button:text("Save passage")').last().click();
  await p.waitForSelector('#reading-tools :text("Saved ·")');
  const exact=p.url();
  await p.close();p=await ctx.newPage();await p.goto(base+old.units[1].path);
  await p.click('#reading-tools button:text("Saved passages")');await p.click('dialog.atlas-modal a');await p.waitForURL(exact);
  assert.ok(await p.locator('section:target').count());console.log('Reordered tables and reopened last passage',new URL(exact).hash);
  for(const invalid of ['read/0','read/1/999','map/27','compare/27/999','compare/27/33/0','compare/27/33/NaN','compare/27/27']){
    await open('#'+invalid);await p.waitForSelector('[role=alert] button');assert.equal(new URL(p.url()).hash,'#'+invalid);
  }
  console.log('Rejected seven invalid v1 addresses');
  let headings=0;
  for(const {path,anchors} of Object.values(old.units)){
    await p.goto(base+path);await p.waitForSelector('#reading-tools button');
    const ids=await p.locator('main section[id]').evaluateAll(ss=>ss.map(s=>s.id));
    for(const anchor of anchors)assert.ok(ids.includes(anchor),path+'#'+anchor);
    for(const id of ids)assert.ok(routes.anchors[path].includes(id),id);
    headings+=ids.length;
  }
  console.log('26 Reader units, section IDs',headings);
  assert.equal(routes.crosswalk.length,89);
  for(const row of routes.crosswalk){
    const t=fs.readFileSync(root+'/'+row.technical_path,'utf8'),r=fs.readFileSync(root+'/reader/'+row.reader_path,'utf8');
    assert.ok(t.includes(row.reader_path)&&r.includes(row.technical_path),row.chapter_id);
  }
  console.log('89 crosswalks in both directions');
  assert.deepEqual(blocked,[]);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
