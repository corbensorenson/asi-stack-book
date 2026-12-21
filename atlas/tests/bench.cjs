// Matched loopback task panel. Measure data reads after loading the browser search shell.
const {chromium}=require('playwright'),fs=require('fs'),{spawnSync}=require('child_process');
const [base,root,dest]=process.argv.slice(2);
const qs=fs.readFileSync(__dirname+'/fresh.psv','utf8').trim().split(/\r?\n/).slice(1).map(s=>s.split('|'));
const rows=[];
function score(wanted,group,links,limit){
 const expected=group==='limit'?limit.includes(wanted)||wanted==='universal'&&limit.includes('threshold'):wanted.split(' or ').some(w=>links.slice(0,2).some(h=>h.includes(w)));
 return {top2:expected,links:links.slice(0,2),limit};
}
function run(cmd,args,stdin){
 const start=performance.now(),r=spawnSync(cmd,args,{input:stdin,encoding:'utf8',maxBuffer:2097152});
 if(r.status!==0)throw Error(r.stderr.slice(-300));return [JSON.parse(r.stdout),Math.round(performance.now()-start),Buffer.byteLength(r.stdout)];
}
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
 for(const [group,q,w]of qs){
   const record={group,q,w};
   const [cli,ms,out]=run('python3',['-ISB',root+'/products/evidence-registry/read_book.py','--base',base,'--find',q,'--trace']);
   const c=cli.queries[0];
   record.cli={ms,out,bytes:c.trace.bytes,requests:c.trace.requests,...score(w,group,c.matches.map(x=>x.id),c.reason||'')};
   const [tools,t,reply]=run('node',[root+'/explore/research.cjs',root],JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/call',params:{name:'search',arguments:{query:q}}}));
   const v=JSON.parse(tools.result.content[0].text);
   record.tool={ms:t,out:reply,bytes:v.bytes,requests:v.requests,...score(w,group,v.record.map(x=>x.url),v.limit)};
   const p=await b.newPage();await p.goto(base+'explore/search/');
   for(const temp of ['cold','warm']){
     const r=await p.evaluate(async q=>{
       performance.clearResourceTimings();const t=performance.now();document.querySelector('#question').value=q;document.querySelector('#ask').requestSubmit();
       while(document.querySelector('#search-status').textContent.startsWith('Looking'))await new Promise(r=>setTimeout(r,5));
       const reads=performance.getEntriesByType('resource').filter(r=>r.initiatorType==='fetch');
       return {links:[...document.querySelectorAll('#hits h2 a')].map(a=>a.getAttribute('href')),limit:document.querySelector('#search-status').textContent,ms:performance.now()-t,requests:reads.length,bytes:reads.reduce((n,r)=>n+r.decodedBodySize,0)};
     },q);record[temp]={...r,...score(w,group,r.links,r.limit)};
   }
   rows.push(record);await p.close();
 }
 fs.writeFileSync(dest,JSON.stringify(rows,null,2));
 const median=values=>{
   values.sort((a,b)=>a-b);
   const i=Math.floor(values.length/2);
   return (values[i]+values[values.length-1-i])/2;
 };
 for(const k of ['cli','tool','cold','warm'])console.log(k,...['task','limit'].map(g=>rows.filter(r=>r.group===g&&r[k].top2).length),...['ms','requests','bytes'].map(n=>median(rows.map(r=>r[k][n]))));
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
