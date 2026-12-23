const {chromium}=require('playwright'),fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const [base,root,out]=process.argv.slice(2),read=x=>fs.readFileSync(root+'/'+x);
const env={TextDecoder,TextEncoder,URL,crypto:require('crypto').webcrypto};
vm.runInNewContext(read('explore/tools.js').toString(),env);
const {book,models}=JSON.parse(read('explore/calculator.json')),revision=book;
async function op(name,args) {
 const {result}=await env.rpc({id:1,method:'tools/call',params:{name,arguments:{revision,...args}}},book,read);
 return result.isError?result.content[0].text:JSON.parse(result.content[0].text).record;
}
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
 const p=await b.newPage({viewport:{width:390,height:844}}),errors=[];
 p.setDefaultTimeout(6500);
 p.on('pageerror',e=>errors.push(e.message));
 await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
 for(const [i,j] of [[27,33],[5,6],[47,48],[21,45]]){
   const [first,second]=[models[i].id,models[j].id];
   for(const retention of i===27?['bounded','full']:['bounded']){
    const q=new URLSearchParams({v:2,a:first,b:second,tokens:8192,retention});
    await p.goto(base+'architecture/?'+q+'#compare');
    await p.waitForSelector('#compare-rows table');
    assert.equal(await p.locator('#schedule span').count(),models[i].blocks+models[j].blocks);
    assert.equal(await p.locator('#a option').count(),53);
    assert.ok(await p.locator('#layout-difference').evaluate(e=>e.clientWidth>=e.scrollWidth-1));
    if(i===27&&retention==='bounded'){
      await p.locator('#layout-difference').scrollIntoViewIfNeeded();
      await p.screenshot({path:out+'/model-390.png'});
      await p.locator('#compare-rows button').first().click();
      assert.equal(await p.locator('#inspect-field a').count(),2);
    }
    const [f]=await Promise.all([p.waitForEvent('download'),p.locator('#export').click()]);
    const scenario=JSON.parse(fs.readFileSync(await f.path()));
    const cli=JSON.parse(execFileSync('python3',['-ISB',root+'/architecture/compare.py',first,second,'--tokens','8192','--retention',retention]));
    assert.deepEqual(scenario,cli);assert.deepEqual(scenario,await op('compare_checkpoints',{first,second,tokens:8192,retention}));
    assert.deepEqual(scenario,await op('validate_result',{scenario}));
    for(const bad of [{...scenario,pair:[second,first]},{...scenario,tokens:0},{...scenario,formula:'architecture/5'},{...scenario,overrides:{[first]:1000}}]){
      assert.equal(await op('validate_result',{scenario:bad}),'Invalid scenario');
    }
    const wrong=structuredClone(scenario);wrong.rows[0].kv_bytes=999;
    assert.equal(await op('validate_result',{scenario:wrong}),'Invalid scenario');
    assert.equal(await op('validate_result',{scenario,revision:'0'.repeat(40)}),'Revision mismatch');
    console.log(first,second,retention,scenario.rows.map(x=>x.kv_bytes),'CLI, RPC and browser agree');
    if(i===27){
      const local=retention==='bounded'?1024:8192;
      const computed=[8*256,1*512].map(n=>(40*local*8*256+8*8192*n)*4/1048576);
      assert.deepEqual(computed,JSON.parse(read('explore/paths.json')).payload[retention]);
      assert.equal(scenario.rows[0].kv_bytes,computed[0]*1048576);
      assert.equal(scenario.rows[1].kv_bytes,null);assert.ok(scenario.rows[1].kv_reasons.includes('global-geometry'));
      console.log('Separate geometry check in MiB',computed);
    }
   }
 }
 await p.goto(base+'explore/evolution/');
 assert.equal(await p.locator('p[id^=model-]').count(),53);
 await p.goto(base+'explore/forecasts/');
 assert.equal(await p.locator('section[id^=forecast-]').count(),3);
 assert.deepEqual(errors,[]);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
