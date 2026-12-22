// Run against the restored, pinned v6 directory. Retain hashes only. Save
// variants from other browser states for manual recovery, never guess a match.
const {chromium}=require('playwright'),fs=require('fs'),hash=require('crypto'),assert=require('assert/strict');
const [dir,target]=process.argv.slice(2),read=f=>fs.readFileSync(dir+'/'+f);
const digest=b=>hash.createHash('sha256').update(b).digest('hex');
const manifest=read('explore/manifest.json'),pin=digest(manifest),{files}=JSON.parse(manifest);
assert.equal(pin,'0e1ac2488789787ced3646ff15ee9ca6eb0fe94d872c72fca5d611a8febb37ac');
const base='http://127.0.0.1:48576/',pages={};
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
 const paths=Object.keys(files).filter(p=>p.endsWith('.html')&&!p.startsWith('latest/')&&read(p).includes('class="atlas-reader"'));
 const queue=paths.slice();
 await Promise.all([1,2,3].map(async()=>{
 const p=await b.newPage({viewport:{width:1280,height:820}});
 await p.route('**/*',r=>{
   const url=new URL(r.request().url()),name=decodeURIComponent(url.pathname.slice(1));
   if(!url.href.startsWith(base)||!Object.hasOwn(files,name))return r.abort();
   const body=read(name);
   assert.equal(digest(body),files[name][0]);
   return r.fulfill({body,contentType:files[name][2]});
 });
 while(queue.length){
  const path=queue.shift();
  await p.goto(base+path,{waitUntil:'load',timeout:14000});
  await p.locator('#reading-tools button').first().waitFor({state:'attached',timeout:4000});
  const rows=await p.evaluate(()=>[...document.querySelectorAll('main section[id]')].map(s=>[s.id,s.innerText]));
  pages[path]=Object.fromEntries(rows.map(([k,s])=>[k,[digest(s),digest(s.slice(0,640))]]));
 }
 }));
 const ordered=Object.fromEntries(paths.sort().map(x=>[x,pages[x]]));
 console.log(paths.length,'v6 pages',Object.values(pages).reduce((a,v)=>a+Object.keys(v).length,0),'display fingerprints');
 fs.writeFileSync(target,JSON.stringify({manifest:pin,pages:ordered})+'\n');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
