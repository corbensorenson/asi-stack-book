// Browser review of the independent reading client. Only connect to loopback.
const {chromium}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict');
module.exports=async function sweep(base,folder,report){
assert.equal(new URL(base).hostname,'127.0.0.1');
const data=JSON.parse(fs.readFileSync(folder+'/explore/manifest.json'));
const routes=Object.keys(data.files).filter(x=>x.endsWith('.html')&&!x.startsWith('latest/'));
const outcomes={},pending=routes.slice();const planned=pending.length;
const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE,args:['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']});
try{
async function job(){
 const ctx=await b.newContext({serviceWorkers:'block',reducedMotion:'reduce',viewport:{width:1280,height:850}});
 let current;
 await ctx.route('**/*',r=>{
    const url=r.request().url();
    if(url.startsWith(base)||url.startsWith('blob:')||url.startsWith('data:'))return r.continue();
    current.foreign.push(new URL(url).hostname);return r.abort();
 });
 await ctx.addInitScript(()=>{
   window.blocked=[];
   document.addEventListener('securitypolicyviolation',e=>window.blocked.push([e.violatedDirective,e.blockedURI.slice(0,125)]));
 });
 while(pending.length){
   const path=pending.shift(),out={foreign:[],errors:[],blocked:[],links:[],failed:[],refs:0};
   current=out;const p=await ctx.newPage();
   try{
     p.on('pageerror',e=>out.errors.push(e.message.slice(0,176)));
     p.on('websocket',s=>out.foreign.push('websocket'));
     p.on('response',r=>{if(r.status()>=400)out.failed.push([r.status(),new URL(r.url()).pathname])});
     const res=await p.goto(base+path,{waitUntil:'load',timeout:25000});
     out.status=res.status();
     const redirect=fs.readFileSync(folder+'/'+path,'utf8').match(/http-equiv="refresh" content="0; url=([^"]+)"/);
     if(redirect){
       const next=new URL(redirect[1],base+path);
       assert.equal(next.origin,new URL(base).origin);
       await p.waitForURL(next.href,{waitUntil:'load',timeout:9000});
       out.redirect=next.pathname;
     }
     await p.evaluate(async()=>{
       await document.fonts.ready;
       window.scrollTo(0,document.body.scrollHeight);
       await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
     });
     const result=await p.evaluate(()=>({
        blocked:window.blocked,
        links:[...document.querySelectorAll('a[href],area[href],img[src],video[src],audio[src],script[src],iframe[src],form[action]')].flatMap(el=>{
            const url=new URL(el.getAttribute('href')||el.getAttribute('src')||el.getAttribute('action')||'',location.href);
            return url.href.startsWith(location.origin+'/asi-stack-book/')||['data:','blob:'].includes(url.protocol)?[]:[url.hostname];
        }),
        refs:document.querySelectorAll('a[data-reference]').length,
        req:performance.getEntriesByType('resource').length
     }));
     Object.assign(out,result);
   }catch(e){out.errors.push(e.message.slice(0,160))}
   await p.close();outcomes[path]=out;
   if(Object.keys(outcomes).length%100===0){if(report)fs.writeFileSync(report,JSON.stringify(outcomes));console.log(Object.keys(outcomes).length,'of',planned)}
 }
 await ctx.close();
}
await Promise.all([job(),job(),job()]);
}finally{await b.close();if(report)fs.writeFileSync(report,JSON.stringify(outcomes))}
const rows=Object.values(outcomes);
for(const x of ['foreign','links','blocked','errors','failed']){
 const errors=Object.entries(outcomes).filter(([_,r])=>r[x].length);console.log(x,errors.length,errors.slice(0,2).map(([n,r])=>[n,r[x].slice(0,2)]));
}
console.log('total',planned,'references',rows.reduce((a,r)=>a+r.refs,0));
assert.equal(rows.length,planned);
assert(rows.every(r=>r.status===200&&!r.errors.length&&!r.failed.length&&!r.foreign.length&&!r.links.length&&!r.blocked.length));
}
