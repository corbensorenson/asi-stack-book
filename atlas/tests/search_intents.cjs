const {chromium}=require('playwright'),assert=require('node:assert/strict');
const [base]=process.argv.slice(2);
assert.equal(new URL(base).hostname,'127.0.0.1');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
  for(const width of [360,1280]){
   const p=await b.newPage({viewport:{width,height:820}});
   const outside=[],errors=[];
   p.on('pageerror',e=>errors.push(e.message));
   await p.route('**/*',r=>{if(!r.request().url().startsWith(base)){outside.push(r.request().url());return r.abort()}return r.continue()});
   await p.goto(base+'explore/search/');
   assert.equal(await p.locator('#question').getAttribute('maxlength'),'320');
   const cases=[
    ['A colleague suggested reading the memory section. Did a different lab replicate the training result?',/^No independent replication/,false],
    ['Someone suggested the architecture chapter. What if we change the agent memory again?',/durable knowledge.*context window/,true],
    ['Our lab knows how to repeat the run. Did anyone independently verify this result?',/^No independent replication/,false],
    ['We can replay it. How would we design a replication study?',/^Inspect the method/,true],
    ['The server made the reservation and then the network went down. Can we resend the same request?',/reply|delivery|acknowledg/i,true],
    [('What is a model checkpoint? '+'model '.repeat(50)).slice(0,320),/^(?!Enter a question)/,true],
    ['What changes with a different head?',/attention.*routing/,true],
    ['What did the workers say about the change?',/^No participant/,false],
    ['Would a survey of workers be a good control?',/^(?!No participant)/,true],
    ['What was the measured distance on the physical robot?',/^No runtime/,false],
    ['How do I estimate a cache budget?',/cache|prefix|budget/i,true],
    ['What was the measured power usage on our device?',/^No runtime.*joules/,false],
    ['How much staff time did the caller save by reducing gateway requests?',/^No runtime.*operator time.*Related reading/,true],
    ['Can we approve this?',/action.*editorial/,true],
    ['Which ticket?',/train.*token/,true],
    ['Is the additive rule guaranteed on every possible route?',/^No universal.*order/,false],
    ['How far did the machine travel after a stop command was issued?',/^No runtime.*position trace/,false],
    ['Can someone else reproduce it from the instructions?',/Inspect the method/,true],
    ['Did readers improve on the notice exercise a month later?',/^No participant.*delayed/,false],
    ['How quickly did workers notice an error?',/^No participant.*timings/,false],
    ['Could you help me? Which branches?',/alternative plan.*context/,true],
    ['Did users notice a change in quality?',/^No participant.*noticed/,false],
    ['One basic question. Could you explain agent memory?',/durable knowledge.*context window/,true],
    ['What if we change the agent memory again?',/durable knowledge.*context window/,true],
    ['Could you help me understand the latency?',/benchmark hardware.*competing answers/,true],
    ['Is this fresh information?',/status observation.*inventory/,true],
    ['Could we keep the branches open a little longer?',/alternative plan.*context/,true],
    ['Would it be safe to interrupt the run?',/search.*physical/,true],
    ['Which rollout?',/simulat.*deploy/,true],
    ['Does gradient clipping fix overflows?',/^[^?]+$/,true]
   ];
   for(const [q,pattern,hasLinks]of cases){
     await p.fill('#question',q);
     await p.locator('#ask').evaluate(f=>f.requestSubmit());
     await p.waitForFunction(()=>!document.querySelector('#search-status').textContent.startsWith('Looking'));
     const status=await p.innerText('#search-status');
     const n=await p.locator('#hits h2 a').count();
     assert.match(status,pattern);assert.doesNotMatch(status,/\.\. Check/);
     assert.equal(n>0,hasLinks,status);
     assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'overflow '+width+' '+q);
     console.log(width,q,n,status.slice(0,68));
   }
   assert.deepEqual(outside,[]);assert.deepEqual(errors,[]);await p.close();
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
