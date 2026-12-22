const vm=require("node:vm"),fs=require("node:fs"),assert=require("node:assert/strict");
const [root,base,out]=process.argv.slice(2),read=x=>fs.readFileSync(root+'/'+x);
const env={TextDecoder,TextEncoder,URL,crypto:require('crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
const {book,records}=JSON.parse(read('explore/reviews.json'));
const r=records.find(x=>x.id.startsWith('governed-usefulness.'));
async function get(id,revision=book) {
 const {result}=await env.rpc({id:1,method:'tools/call',params:{name:'inspect_claim',arguments:{id,revision}}},book,read);
 return result.isError?result.content[0].text:JSON.parse(result.content[0].text);
}
(async()=>{
 const rows=records.filter(x=>x.finding);
 assert.deepEqual(['retain','qualify','withdraw'].map(s=>rows.filter(r=>r.decision===s).length),[16,5,4]);
 for(const x of rows){
   const addr='explore/decisions/'+x.id+'/';
   assert.ok(read(addr+'record.txt').toString().includes(x.limit));
   assert.ok(read('products/evidence-registry/claim-citations.html').toString().includes('href="/'+addr+'"'));
   const m=await get('claim:'+x.id);assert.equal(m.limit,x.limit);assert.equal(m.record.decision,x.decision);
 }
 for(const id of [r.id,r.source,r.event,r.citation]){
   const m=await get(id);assert.equal(m.record.decision,'withdraw');assert.match(m.limit,/freshness/);
 }
 assert.equal(await get('claim:'+r.id,'0'.repeat(40)),'Revision mismatch');
 assert.match(read('llms.txt').toString(),/Withdrawn.*P4.*answer key/);
 assert.equal(JSON.parse(read('agent-index.json')).source_commit,book);
 assert.equal(JSON.parse(read('explore/agent-index.json')).source_commit,book);
 console.log('25 decisions, RPC, P4 aliases, wrong revision, indexes and llms.txt OK');
 const b=await require('playwright').chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
 for(const width of [390,1366]){
  const p=await b.newPage({viewport:{width,height:844},javaScriptEnabled:false});
  p.setDefaultTimeout(5000);
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  for(const u of [r.citation,r.source]){
   await p.goto(new URL(u,base).href);
   const el=p.locator('section:target');
   assert.match(await el.innerText(),/Withdrawn/);
   await el.locator('.u-review').click();
   assert.match(await p.locator('h1').innerText(),/policy/);
   assert.equal(await p.evaluate(()=>document.body.scrollWidth<=innerWidth),true);
  }
  await p.screenshot({path:out+'/decision-'+width+'.png'});
  await p.emulateMedia({media:'print'});
  assert.ok(await p.locator('.u-limit').isVisible());
  await p.goto(base+'explore/agents/');
  assert.ok((await p.locator('main').innerText()).includes(book));
  await p.close();
 }
 console.log('P4 both fragments to explanation, print status and agent start at both widths without JS OK');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
