const {chromium}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const [base,site]=process.argv.slice(2);
assert.equal(new URL(base).hostname,'127.0.0.1');
const rev=JSON.parse(fs.readFileSync(site+'/explore/release.json')).source_commit;
const ids=['asi-is-a-stack-not-a-model#core-claim','claim:governed-usefulness.held-out-local-policy-effect','asi-is-a-stack-not-a-model#missing', 'I cannot find this nonce record 8277',
 'governed-usefulness.held-out-local-policy-effect','replay.zip','replay.zi','train.py'];
const expected=[1,1,0,0,1,2,0,1];
const python=JSON.parse(execFileSync('python3',['-ISB',site+'/explore/lookup.py',site,...ids])).queries;
for(const [i,query] of ids.entries()){
 const result=JSON.parse(execFileSync('node',[site+'/explore/research.cjs',site],{input:JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/call',params:{name:'search',arguments:{query}}})})).result;
 const reply=JSON.parse(result.content[0].text);
 assert.equal(reply.revision,rev);assert.equal(reply.total,expected[i],query);
 assert.deepEqual(reply.record.map(x=>x.id),python[i].matches.map(x=>x.id));
 if(i<2)assert.equal(reply.record[0].id,query)
}
console.log('Exact Python and JSON-RPC agreement, claim keys, shared and unique filenames, IDs and misses.');
(async()=>{const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
try{
 const p=await b.newPage({viewport:{width:390,height:844}});p.setDefaultTimeout(8000);
 const errors=[],requests=[];
 p.on('pageerror',e=>errors.push(e.message));
 await p.route('**/*',r=>{const url=r.request().url();requests.push(url);if(!url.startsWith(base)){errors.push('outside');return r.abort()}return r.continue()});
 await p.goto(base+'explore/search/');assert.equal(await p.locator('[value=leads]').count(),0);
 await p.fill('#question','verification');await p.click('#ask button');await p.locator('#hits h2 a').first().waitFor();
 assert.equal(p.url(),base+'explore/search/');
 await p.check('[value=exact]');await p.fill('#question',ids[0]);await p.click('#ask button');await p.locator('#hits a[href$="#core-claim"]').first().waitFor();
 await p.fill('#question',ids[2]);await p.click('#ask button');await p.locator('#search-status').filter({hasText:'Unknown identifier'}).waitFor();
 await p.goto(base+'explore/search/#q=Shaw');await p.locator('#hits h2 a').first().waitFor();
 assert(!requests.some(s=>s.includes('/seek.json')||s.includes('verification')||s.includes('8277')));
 console.log('Browser literal, exact, negative and legacy fragment. No discovery fetch.');
 await p.goto(base+'chapters/asi-is-a-stack-not-a-model.html',{waitUntil:'networkidle'});
 assert(!requests.some(s=>s.includes('/mermaid.min.js')));
 await p.locator('pre.mermaid-js').first().evaluate(el=>el.parentElement.scrollIntoView());
 await p.locator('svg.mermaid-js').first().waitFor();assert.equal(requests.filter(s=>s.includes('/mermaid.min.js')).length,1);
 console.log('Offscreen diagram deferred and rendered on demand.');
 await p.goto(base+'training/guide.html',{waitUntil:'networkidle'});
 await p.setViewportSize({width:320,height:780});await p.addStyleTag({content:'html{font-size:200%!important}'});
 await p.evaluate(()=>document.fonts.ready);
 await p.waitForFunction(()=>[...document.querySelectorAll('.math.inline')].every(x=>x.scrollWidth<=x.clientWidth||x.tabIndex===0));
 console.log('Zoomed equation keyboard stops',await p.locator('.math.inline[tabindex="0"]').count());
 assert.deepEqual(errors,[]);
}finally{await b.close()}})();
