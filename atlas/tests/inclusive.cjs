// WCAG rule sampling complements the human tasks. A scan cannot establish conformance.
const {chromium}=require('playwright'),fs=require('node:fs');
const [base,out,...only]=process.argv.slice(2);
const routes=['','reader/','reader/first-lesson.html','reader/quickstart.html','chapters/asi-is-a-stack-not-a-model.html',
 'reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html','training/guide.html','inference/guide.html',
 'architecture/','papers/','papers/viea.html','products/evidence-registry/','products/evidence-registry/knowledge-graph/',
 'products/narrative-book/','products/architecture-reference/','appendices/B_glossary.html','404.html',
 ...['','train/','map/','paths/','notebook/','backup/','decisions/','decisions/governed-usefulness.held-out-local-policy-effect/',
 'evolution/','forecasts/','library/','library/list-04.html','frontier/','kits/','search/','agents/','gemma/','evidence/'].map(u=>'explore/'+u)];
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 const list=[],external=new Set();
 try{
 for(const url of only.length?only:routes){
   const p=await b.newPage({viewport:{width:390,height:844},reducedMotion:'reduce'});
   await p.route('**/*',r=>{const v=r.request().url();if(v.startsWith(base))return r.continue();external.add(new URL(v).hostname);return r.abort()});
   const response=await p.goto(base+url);
   await p.addScriptTag({path:require.resolve('axe-core/axe.min.js')});
   const row=await p.evaluate(async()=>{
     const {violations,incomplete}=await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}});
     return {issues:violations.map(v=>[v.id,v.impact,v.nodes.length,v.nodes.slice(0,3).map(n=>[n.target,n.failureSummary?.slice(0,190)])]),uncertain:incomplete.map(v=>v.id),overflow:document.documentElement.scrollWidth-innerWidth};
   });
   list.push({url,status:response.status(),...row});
   console.log(url||'home',response.status(),row.overflow,row.issues.map(x=>x[0]+'='+x[2]).join(' '));
   await p.close();
 }
 }finally{
   fs.writeFileSync(out,JSON.stringify({browser:b.version(),external:[...external],list},null,2));await b.close();
 }
})().catch(e=>{console.error(e);process.exitCode=1});
