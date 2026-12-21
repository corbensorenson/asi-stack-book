// File tool counts logical bytes, CLI counts HTTP response bodies. Browser reports actual ResourceTiming.
const {chromium}=require('playwright'),fs=require('fs'),{spawnSync}=require('child_process'),assert=require('assert/strict');
const [base,root,dest,mode='current']=process.argv.slice(2),old=mode==='old';
assert.equal(new URL(base).hostname,'127.0.0.1');
const panels=['development','review','fresh','questions'];
const qs=panels.flatMap(panel=>fs.readFileSync(__dirname+'/'+panel+'.psv','utf8').trim().split(/\r?\n/).slice(1).map(s=>[panel,...s.split('|')]));
function score(group,wanted,links,limit){
 const hasLimit=/^No /i.test(limit)&&!/matching record/.test(limit);
 const test=/participant/.test(wanted)?/participant/i:/runtime/.test(wanted)?/runtime/i:/replication/.test(wanted)?/replication/i:/universal|threshold/i;
 const top2=group==='limit'?hasLimit&&test.test(limit)&&(!wanted.startsWith('practice')||!!links.length):
  group==='ambiguous'?limit.includes('?')&&limit.toLowerCase().includes(wanted):
  wanted.split(' or ').some(x=>links.slice(0,2).some(h=>h.includes(x.replaceAll(' ','-'))));
 return {top2,links:links.slice(0,2),limit};
}
function run(cmd,args,stdin){
 const start=performance.now(),r=spawnSync(cmd,args,{input:stdin,encoding:'utf8',maxBuffer:2097152});
 if(r.status!==0)throw Error(r.stderr.slice(-300));return [JSON.parse(r.stdout),performance.now()-start,Buffer.byteLength(r.stdout)];
}
const rows=[],clients=['browser','tool','cli'],stats={};
function summarize(k){
 const records=rows.filter(r=>r.panel==='development'),hit=r=>r[k].top2;
 const task=records.filter(r=>!['ambiguous','limit'].includes(r.g)),counts={};
 for(const g of new Set(records.map(r=>r.g))){
   const cases=records.filter(r=>r.g===g);counts[g]=[cases.filter(hit).length,cases.length];
 }
 counts.answerable=[task.filter(hit).length,task.length];
 const percentiles={};
 for(const key of [k,k+'Repeat',...(k==='browser'?['navigation']:[])]){
   percentiles[key]={};
   for(const m of ['bytes','transfer','requests','ms']){
     const v=records.map(r=>r[key][m]).filter(Number.isFinite).sort((a,b)=>a-b);
     if(v.length)percentiles[key][m]=[.5,.95].map(p=>v[Math.ceil(p*v.length)-1]);
   }
 }
 const prior=panels.slice(1).map(p=>{const cases=rows.filter(r=>r.panel===p);return [p,cases.filter(hit).length,cases.length]});
 const misses=rows.filter(r=>!hit(r)).map(r=>r.q);
 const exceptions=rows.filter(r=>r[k].bytes>250*1024).map(r=>r.q);
 return {counts,percentiles,prior,misses,exceptions};
}
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try {
 for(const [panel,g,q,w] of qs){
   const r={panel,g,q,w};const p=await b.newPage();await p.goto(base+'explore/search/');
   r.navigation=await p.evaluate(()=>{
     const entries=[...performance.getEntriesByType('navigation'),...performance.getEntriesByType('resource')];
     return {ms:performance.now(),bytes:entries.reduce((a,r)=>a+r.decodedBodySize,0),transfer:entries.reduce((a,r)=>a+r.transferSize,0),requests:entries.length};
   });
   for(const suffix of ['','Repeat']){
     const data=await p.evaluate(async q=>{
       performance.clearResourceTimings();const t=performance.now();document.querySelector('#question').value=q;document.querySelector('#ask').requestSubmit();
       while(document.querySelector('#search-status').textContent.startsWith('Looking'))await new Promise(r=>setTimeout(r,4));
       const reads=performance.getEntriesByType('resource').filter(r=>r.initiatorType==='fetch');
       return {links:[...document.querySelectorAll('#hits h2 a')].map(a=>a.getAttribute('href')),limit:document.querySelector('#search-status').textContent,ms:performance.now()-t,requests:reads.length,files:reads.map(r=>new URL(r.name).pathname),transfer:reads.reduce((n,r)=>n+r.transferSize,0),bytes:reads.reduce((n,r)=>n+r.decodedBodySize,0)};
     },q);
     r['browser'+suffix]={...data,...score(g,w,data.links,data.limit)};
     const [cli,ms,out]=run('python3',old?['-ISB',root+'/products/evidence-registry/read_book.py','--base',base,'--find',q,'--trace']:['-ISB',root+'/explore/lookup.py',base,q]);
     const c=cli.queries[0];
     r['cli'+suffix]={ms,out,bytes:c.trace.bytes,requests:c.trace.requests,...score(g,w,c.matches.map(x=>x.url||x.id),c.reason||'')};
     const [rpc,t,reply]=run('node',[root+'/explore/research.cjs',root],JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/call',params:{name:'search',arguments:{query:q}}}));
     const v=JSON.parse(rpc.result.content[0].text);
     r['tool'+suffix]={ms:t,out:reply,bytes:v.bytes,requests:v.requests,...score(g,w,v.record.map(x=>x.url),v.limit)};
   }
   await p.close();rows.push(r);
 }
 for(const k of clients){
   const x=stats[k]=summarize(k);
   console.log(k,x.counts,x.prior,x.percentiles[k],x.exceptions.length,x.misses.length);
 }
 }finally{await b.close();fs.writeFileSync(dest,JSON.stringify({mode,stats,rows},null,2))}
 if(!old)for(const k of clients){
  const s=stats[k];assert.equal(s.counts.answerable[1],60);assert.ok(s.counts.answerable[0]>=51);
  for(const [g,[n,d]] of Object.entries(s.counts))if(d===10&&g!=='ambiguous')assert.ok(n>=7,g);
  assert.ok(s.counts.limit[0]>=18);assert.ok(s.percentiles[k].bytes[1]<=256000);
  assert.ok(rows.every(r=>!r.browser.files.includes('/explore/directory.json')));
  for(const row of rows.filter(r=>r.g==='limit'))assert.ok(!row[k].links.length||/try it/.test(row.q),row.q);
  assert.ok(s.prior.every(([,a,b])=>a===b),k);
 }
})().catch(e=>{console.error(e);process.exitCode=1});
