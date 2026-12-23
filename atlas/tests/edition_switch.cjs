// Reproduce document vs. dependency skew with real private release packs. No external traffic.
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict'),zlib=require('node:zlib');
const [old,current]=process.argv.slice(2);
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
function load(root){
 const folder=path.join(root,'objects');
 const file=name=>fs.readFileSync(path.join(folder,name));
 const edition=JSON.parse(file('edition.json'));
 const blocks=new Map();
 return name=>{
  if(!name||name.endsWith('/'))name+='index.html';
  const [i,o,n,m,h]=edition.files[name];
  const id=edition.blocks[i];
  if(!blocks.has(id)){const bytes=file(id);assert.equal(hash(bytes),id);blocks.set(id,bytes)}
  const body=zlib.gunzipSync(blocks.get(id).subarray(o,o+n));assert.equal(hash(body),h);
  return {body,contentType:m};
 };
}
(async()=>{
 const versions=[load(old),load(current)];
 const oldBuild=JSON.parse(versions[0]('explore/release.json').body).frontend;
 const newBuild=JSON.parse(versions[1]('explore/release.json').body).frontend;
 assert.notEqual(newBuild,oldBuild);
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 const base='https://edition.invalid/';
 try{
 for(const [label,choose]of [
  ['stable',()=>1],
  ['earlier citation script',key=>key==='explore/citations.js'?0:1],
  ['earlier index',key=>key==='explore/citation-index.json'?0:1],
  ['earlier dependencies',key=>key.endsWith('.html')?1:0],
  ['earlier page',key=>key.endsWith('.html')?0:1],
 ]){
  const p=await b.newPage({serviceWorkers:'block'});p.setDefaultTimeout(5000);
  const refused=[];
  p.on('console',m=>{if(m.type()==='error'&&/integrity/i.test(m.text()))refused.push(m.text())});
  const errors=[];let chooseCurrent=false;
  await p.route('**/*',async route=>{
    const url=route.request().url();
    if(!url.startsWith(base)){errors.push('external');return route.abort()}
    const name=new URL(url).pathname.slice(1);
    try{await route.fulfill(versions[chooseCurrent?1:choose(name)](name))}
    catch(e){errors.push(name+' '+e.message.slice(0,70));await route.abort()}
  });
  await p.goto(base+'chapters/asi-is-a-stack-not-a-model.html#core-claim');
  const blocked=refused.some(x=>x.includes('/explore/reader.js'));
  if(blocked){
   assert(['earlier dependencies','earlier page'].includes(label));
   assert.equal(await p.locator('#reading-tools button').count(),0);
   const text=await p.locator('#reading-tools').innerText();
   assert(!text||text.includes('Reload this page'));
   assert.equal(await p.evaluate(()=>typeof citations),'undefined');
   console.log(label,'Browser blocked mismatched reader with integrity error');
  }else await p.waitForFunction(()=>document.querySelector('#reading-tools button')||document.querySelector('[data-release-error]'));
  const title=await p.locator('[name=atlas-build]').getAttribute('content');
  const state=await p.evaluate(async()=>{try{return (await citations.load('citation-index')).release}catch{return 'unavailable'}});
  assert.equal(title,label==='earlier page'?oldBuild:newBuild);
  assert.deepEqual(errors,[]);
  const button=await p.locator('#core-claim .atlas-actions button').count();
  console.log(label,title.slice(0,9),state.slice(0,11),button,errors);
  if(label==='stable'){
   assert.equal(state,title);
   assert.ok(button>0);
  }else{
   assert.equal(state,'unavailable');
   assert.equal(button,0);
   if(!blocked)assert.match(await p.innerText('#reading-tools'),/Reload citations/);
   assert.ok((await p.innerText('#core-claim')).length>100);
  }
  // Only the current page can rely on browser integrity checks. An older
  // document must be protected by the new client checking the page.
  if(label!=='stable'){
   chooseCurrent=true;
   await p.reload();
   await p.waitForSelector('#core-claim .atlas-actions button');
   assert.equal(await p.evaluate(async()=>(await citations.load('citation-index')).release),newBuild);
  }
  await p.close();
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
