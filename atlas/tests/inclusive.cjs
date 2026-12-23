// WCAG rule sampling complements the human tasks. A scan cannot establish conformance.
const {chromium}=require('playwright'),fs=require('node:fs');
const [base,out,...only]=process.argv.slice(2);
const width=Number(process.env.READING_WIDTH || 390);
const theme=process.env.READING_THEME || 'light';
if(!['light','dark'].includes(theme) || !Number.isInteger(width) || width<320)throw Error('Invalid reading profile');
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
   const p=await b.newPage({viewport:{width,height:844},reducedMotion:'reduce'});
   await p.route('**/*',r=>{const v=r.request().url();if(v.startsWith(base))return r.continue();external.add(new URL(v).hostname);return r.abort()});
   await p.addInitScript(value=>localStorage.setItem('atlas.theme',value),theme);
   const response=await p.goto(base+url);
   await p.addScriptTag({path:require.resolve('axe-core/axe.min.js')});
   const row=await p.evaluate(async()=>{
     await document.fonts.ready;
     const {violations,incomplete}=await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}});
     return {active:document.documentElement.dataset.theme,issues:violations.map(v=>[v.id,v.impact,v.nodes.length,v.nodes.slice(0,3).map(n=>[n.target,n.failureSummary?.slice(0,190)])]),uncertain:incomplete.map(v=>v.id),overflow:document.documentElement.scrollWidth-innerWidth};
   });
   list.push({url,status:response.status(),...row});
   console.log(url||'home',response.status(),row.overflow,row.issues.map(x=>x[0]+'='+x[2]).join(' '));
   await p.close();
 }
 }finally{
   fs.writeFileSync(out,JSON.stringify({width,theme,browser:b.version(),external:[...external],list},null,2));await b.close();
 }
 if(external.size || list.some(r=>r.status!==200 || r.active!==theme || r.issues.length || r.overflow>1))
   throw Error('Review accessibility, theme or route failures in '+out);
})().catch(e=>{console.error(e);process.exitCode=1});
