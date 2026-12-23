// Browser input, JSON-RPC, real DOM file and follow-up. All responses use the supplied revision.
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),{chromium}=require('playwright');
const [base,root,output]=process.argv.slice(2);
const text=file=>fs.readFileSync(root+'/'+file,'utf8'),load=file=>JSON.parse(text(file));
const book=load('agent-index.json').source_commit,report={book,failures:[],counts:{},followed:0,anchors:0};
const resources=new Map(),docs=new Map();
async function read(file){
 if(!resources.has(file))resources.set(file,fs.readFileSync(root+'/'+file));
 return resources.get(file);
}
const context={TextDecoder,URL,crypto:require('crypto').webcrypto,TextEncoder};
vm.runInNewContext(text('explore/tools.js'),context);
const call=async(name,args)=>{
 const r=await context.rpc({id:1,method:'tools/call',params:{name,arguments:args}},book,read);
 if(r.result.isError)throw Error(r.result.content[0].text);return JSON.parse(r.result.content[0].text);
};
const volumes=load('agent/sections.json').volumes;
const ids=new Map(volumes.flatMap(v=>v.sections.map(s=>[v.id+'#'+s.anchor,'/'+v.path+'#'+s.anchor])));
const index=load('explore/seek.json');
if(index.routesWire)context.unpackSearch(index);
const rows=load('explore/directory.json').rows.concat(index.quick.filter(r=>r[3]==='Model'));
// A reviewed claim retains its graph node as a typed alias. Check both
// endpoints against the original directory ID, without relaxing any other URL.
const reviews=new Map(load('explore/reviews.json').records.filter(r=>r.graph).map(r=>['claim:'+r.id,r]));
report.reviewAliases=[];
const errors=report.failures;
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
  const p=await b.newPage();await p.goto(base+'explore/search/');
  await p.waitForFunction(()=>!!document.querySelector('#ask').onsubmit);
  await p.check('#ask input[value=exact]');
  const seen=new Set();
  for(let i=0;i<rows.length;i+=200){
    const group=rows.slice(i,i+200);
    const result=await p.evaluate(async batch=>{
      const links=[],form=document.querySelector('#ask'),push=history.pushState;
      history.pushState=()=>{};
      try{for(const q of batch){
        form.elements.question.value=q;form.requestSubmit();
        for(let j=0;j<10;j++)await Promise.resolve();
        while(document.querySelector('#search-status').textContent.startsWith('Looking'))await new Promise(r=>setTimeout(r,0));
        links.push(document.querySelector('#hits h2 a')?.getAttribute('href'));
      }}finally{history.pushState=push}
      return links;
    },group.map(r=>r[0]));
    for(const [j,[id,title,original,k]] of group.entries()){
      report.counts[k]=(report.counts[k]||0)+1;
      try{
        let url=original;
        const reviewed=reviews.get(id);
        if(reviewed){
          assert.equal(k,'Claim');
          assert.equal(reviewed.graph,original);
          const graph=new URL(original,base);
          assert.equal(graph.pathname,'/products/evidence-registry/knowledge-graph/');
          assert.equal(graph.searchParams.get('node'),id);
          assert.ok(fs.existsSync(root+graph.pathname+'index.html'));
          url='/products/evidence-registry/claim-citations.html#review-'+id.slice(6);
          assert.equal(reviewed.source,url);
          const alias=await call('search',{query:original});
          assert.equal(alias.record[0].id,id);
          assert.equal(alias.record[0].url,url);
        }
        assert.equal(result[j],url);
        const lead=(await call('search',{query:id})).record[0];
        assert.equal(lead.url,url);assert.equal(lead.edition,book);
        const answer=await call(lead.follow.name,lead.follow.arguments);
        assert.equal(answer.revision,book);assert.ok(answer.limit);
        if(ids.has(id)){assert.equal(ids.get(id),url);seen.add(id);assert.ok(answer.record.excerpt)}
        if(id.startsWith('evidence_passage:'))assert.equal(answer.record.node.id,id);
        if(id.startsWith('claim:'))assert.equal(answer.record.id,id);
        if(reviewed){
          assert.equal(lead.id,id);
          assert.equal(lead.follow.name,'inspect_claim');
          assert.equal(answer.record.graph,original);
          assert.equal(answer.record.source,url);
          assert.equal(answer.record.event,reviewed.event);
          report.reviewAliases.push(id);
        }
        report.followed++;
        const u=new URL(url,base),file=u.pathname.slice(1)+(u.pathname.endsWith('/')?'index.html':'');
        assert.ok(fs.existsSync(root+'/'+file),file);
        if(u.hash){
          if(!docs.has(file))docs.set(file,new Set(await p.evaluate(html=>Array.from(new DOMParser().parseFromString(html,'text/html').querySelectorAll('[id]'),el=>el.id),text(file))));
          assert.ok(docs.get(file).has(decodeURIComponent(u.hash.slice(1))),url);report.anchors++;
        }
      }catch(e){errors.push({id,url:original,error:e.message.slice(0,300)})}
    }
  }
  assert.deepEqual(report.reviewAliases.sort(),[...reviews.keys()].sort());
  report.bookIds=seen.size;report.expected=ids.size;
  for(const id of ids.keys())if(!seen.has(id))errors.push({id,reason:'missing heading'});
  for(const query of ['unknown:notice-skill','unit-19#gone','google/gemma-4-12B-typo']){
    const got=await call('search',{query});assert.equal(got.record.length,0);assert.match(got.limit,/identifier/);
  }
  await p.check('#ask input[value=leads]');
  await p.selectOption('select[name=collection]','Paper');await p.fill('#question','asi-is-a-stack-not-a-model#failure-modes');await p.click('#ask button');
  await p.click('#search-status button');await p.waitForSelector('#hits a');
  assert.equal(await p.locator('#hits a').first().getAttribute('href'),ids.get('asi-is-a-stack-not-a-model#failure-modes'));
  report.scope=true;
 }finally{await b.close();fs.writeFileSync(output,JSON.stringify(report,null,2));console.log(report.counts,report.bookIds,report.followed,errors.length,errors.slice(0,2))}
 assert.equal(errors.length,0);
})().catch(e=>{console.error(e);process.exitCode=1});
