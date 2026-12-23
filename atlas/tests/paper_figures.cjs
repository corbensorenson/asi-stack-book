// Check image names exposed by the selected browser, with and without the document scripts.
const pw=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const [base,out,engine='chromium']=process.argv.slice(2),figures=require('../paper-figures.json');
const pages=[...new Set(Object.keys(figures).map(k=>'papers/'+k.split('/')[1]+'.html'))];
(async()=>{
assert(['chromium','webkit','firefox'].includes(engine));
const b=await pw[engine].launch(engine==='chromium'?{executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE}:{});
const reports=[];
try{
 for(const [width,js,prefix] of [[390,true,''],[1366,false,'latest/']]){
 const ctx=await b.newContext({viewport:{width,height:850},javaScriptEnabled:js,reducedMotion:'reduce'});
 const p=await ctx.newPage(),seen=new Set(),outside=new Set(),errors=[];
 await ctx.route('**/*',r=>{let url=r.request().url();if(url.startsWith(base))return r.continue();outside.add(new URL(url).hostname);return r.abort()});
 p.on('pageerror',e=>errors.push(e.message));
 for(const page of pages){
  const r=await p.goto(base+prefix+page);
  assert.equal(r.status(),200);
  // Firefox can suspend document promises with scripting disabled.
  if(js)await p.evaluate(()=>document.fonts.ready);
  else assert.equal(await p.evaluate(()=>document.readyState),'complete');
  const images=p.locator('figure img');
  const count=await images.count();
  assert.equal(await p.locator('img:not([alt])').count(),0,page);
  const keys=Object.keys(figures).filter(k=>page==='papers/'+k.split('/')[1]+'.html');
  assert.equal(count,keys.length,page);
  for(const image of await images.all()){
    const key=await image.getAttribute('src'),expected=figures[key].alt;
    assert(keys.includes(key)&&!seen.has(key));
    assert.equal(await p.getByRole('img',{name:expected,exact:true}).count(),1,key);
    if(js)await image.evaluate(i=>i.decode());
    const facts=await image.evaluate(i=>{let c=i.closest('figure').querySelector('figcaption');return {caption:c?.innerText,visible:i.complete&&i.naturalWidth>0&&i.clientWidth>0,right:i.getBoundingClientRect().right}});
    assert(facts.caption && facts.caption!==expected && facts.visible,key);
    assert(facts.right<=width+1,key+' '+facts.right);
    seen.add(key);
  }
  const overflow=await p.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
  reports.push({engine,page,prefix,width,js,count,overflow});
  if(overflow>1)console.log('Overflow',page,width,overflow);
 }
 assert.equal(seen.size,42);assert.deepEqual([...outside],[]);assert.deepEqual(errors,[]);
 console.log(width,js?'scripts':'static',seen.size,'accessible image names, captions and loaded images on',pages.length,'papers');
 await ctx.close();
 }
 fs.writeFileSync(out,JSON.stringify(reports,null,2));assert(reports.every(r=>r.overflow<=1));
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
