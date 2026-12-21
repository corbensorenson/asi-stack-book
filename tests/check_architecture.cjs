// Run against the actual local book, with no server or network.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const os = require("node:os");
const { pathToFileURL } = require("node:url");
const { execFileSync } = require("node:child_process");
const base = path.resolve(process.argv[2] || "_site", "architecture");
const url = pathToFileURL(path.join(base, "index.html")).href;
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "architecture-"));
const rows = JSON.parse(fs.readFileSync(path.join(base,"layers.json"))).models;
const cli = (...args)=>JSON.parse(execFileSync("python3", ["-ISB",path.join(base,"compare.py"),...args]));
async function run(browser,width,js){
  const p=await browser.newPage({javaScriptEnabled:js,offline:true,viewport:{width,height:850}});
  p.setDefaultTimeout(4000);
  const errors=[];
  p.on("pageerror",e=>errors.push(String(e)));
  const snapshot=async name=>{
    if(process.argv[3])await p.screenshot({path:path.join(process.argv[3],name+width+".png")});
  };
  const fits=async()=>assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth), "overflow "+width);
  await p.goto(url);
  await snapshot(js?"open":"static");
  assert.deepEqual(errors,[]);
  await fits();
  assert.equal(await p.locator("#listing p").count(),rows.length);
  assert.deepEqual(await p.evaluate(()=>Array.from(document.links,a=>a.getAttribute("href"))
    .filter(x=>x.startsWith("#")&&!document.getElementById(x.slice(1)))),[]);
  if(js){
    const text=id=>p.locator("#"+id).innerText();
    for(let i=0;i<8;i++)await p.locator("#pair"+i).press("Enter");
    await p.locator("#loops4").press("Home");
    for(let i=0;i<7;i++)await p.locator("#loops4").press("ArrowRight");
    assert.match(await text("calc4"),/= 36/);
    const exported=async()=>{
      const [download]=await Promise.all([p.waitForEvent("download"),p.click("#export")]);
      return cli("--verify",await download.path());
    };
    const loops=await exported();
    assert.equal(loops.rows[1].depth.expected_applications,132);
    assert.equal(loops.rows[1].depth.selected_applications,36);
    const link=new URL(await p.locator("#share").getAttribute("href"),url).href;
    await p.goto(link);
    assert.deepEqual(await exported(),loops);
    const offline=(value)=>p.setInputFiles("#import",{name:"answer.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(value))});
    for(const tokens of [1,511,512,4097,8192,131073]){
      const response=cli("google/gemma-3-12b-pt","google/gemma-4-12B-it","--tokens",String(tokens));
      await offline(response);
      await p.waitForSelector("#message:text('Verified')");
      assert.deepEqual(await exported(),response);
      assert.equal(await p.inputValue("#exact"),String(tokens));
      if(tokens===131073)assert(response.rows[0].kv_reasons.includes("position-limit"));
    }
    await offline({...loops,tokens:12});
    await p.waitForSelector("#message:text('Rejected')");
    assert.equal(await p.inputValue("#exact"),"131073");
    await p.fill("#exact","8192");
    for(const r of rows){
      await p.selectOption("#a",r.id);
      assert.equal(await p.locator("#pa .strip").textContent(),r.pattern);
    }
    await p.locator("#pair4").press("Space");
    await p.locator("#compare").evaluate(e=>e.scrollIntoView());
    await snapshot("compare");
    assert.match(await text("result"),/2,208 MiB \/ 1,056 MiB/);
    const [dl]=await Promise.all([p.waitForEvent("download"),p.click("#export")]);
    const verified=cli("--verify",await dl.path());
    const file=path.join(tmp,width+".json");
    const returned=cli(...verified.pair,"--retention","full","--save",file);
    await p.setInputFiles("#import",file);
    await p.waitForSelector("#message:text('Verified')");
    assert.match(await text("result"),/2,944 MiB \/ 3,968 MiB/);
    const share=await p.locator("#share").getAttribute("href");
    await p.goto(new URL(share,url).href);
    assert.equal(await p.isChecked("#evict"),false);
    for(const key of ["revision","kv_bytes"]){
      const changed=structuredClone(returned);
      changed.rows[0][key]="edited";
      await p.setInputFiles("#import",{name:"bad.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(changed))});
      await p.waitForSelector("#message:text('Rejected')");
      await p.locator("#evict").press("Space");
    }
    await p.locator("#tokens").press("Home");
    assert.match(await text("result"),/512 tokens/);
    await p.locator("#years button").last().click();
    await p.fill("#search","qwen4");
    assert.equal(await p.locator("#allrows tr").count(),1);
    await p.locator("#allrows button").first().press("Enter");
    assert.match(await text("pa"),/40 blocks/);
    await p.click("#fam2");
    await fits();
    await p.goto(url+"?v=3");
    assert.match(await text("message"),/Unsupported/);
  }else{
    assert.match(await p.locator("article").innerText(),/2,208/);
    await p.emulateMedia({media:"print"});
    assert.ok(await p.locator("#listing").isVisible());
  }
  assert.deepEqual(errors,[]);
  await p.close();
  console.log(width,js?"interactive and exchange":"static and print","OK");
}
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
   for(const w of [1360,390,320])for(const js of [true,false])await run(browser,w,js);
 }finally{await browser.close();fs.rmSync(tmp,{recursive:true,force:true})}
})().catch(e=>{console.error(e);process.exitCode=1});
