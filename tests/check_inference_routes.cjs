// Exercise linked reading routes in new offline contexts using only the rendered files.
const {chromium}=require("../ci/browser/node_modules/playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const fs=require("node:fs");
const {pathToFileURL,fileURLToPath}=require("node:url");
const root=path.resolve(process.argv[2]||"_site");
const chrome="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const reader="reader/chapters/"+fs.readdirSync(path.join(root,"reader/chapters")).find(x=>/^unit-23-.*html$/.test(x));
const guide="inference/guide.html";
const table="inference/memory-and-reuse.html#board-trial";
const first="inference/from-prompt-to-prediction.html";
const final="inference/experimental-inference.html";
const routes=[
  [reader,[first,"inference/choosing-an-output.html","inference/inference-cost.html#two-clocks",reader+"#reader-stream-clocks"]],
  ["index.html",["inference/attention-and-state.html#kv-bytes","chapters/virtual-context-abi.html#cache-block-trace","chapters/fast-generation-architectures.html#dory-deadline-replay","inference/attention-and-state.html#itinerary-replay","inference/speculative-generation.html#first-rejection",table]],
  ["chapters/fast-generation-architectures.html",["inference/attention-and-state.html#cache-equivalence","chapters/fast-generation-architectures.html#tuning-trial",final+"#inference-studies"]]
];
async function walk(browser,entry,destinations) {
  const context=await browser.newContext({offline:true,viewport:{width:1024,height:800}});
  context.setDefaultTimeout(15000);
  let page=await context.newPage();
  const file=n=>pathToFileURL(path.join(root,n)).href;
  const go=async target=>{
    const link=page.locator('main a[href$="'+target+'"]').first();
    await link.scrollIntoViewIfNeeded();
    if(await link.getAttribute("target")==="_blank"){
      const opened=context.waitForEvent("page");
      await link.press("Enter");
      page=await opened;
    } else await link.press("Enter");
    const [name,id]=target.split("#");
    await page.waitForURL(url=>fileURLToPath(url)===path.join(root,name)&&(!id||url.hash==="#"+id));
    if(id)assert.equal(await page.locator("#"+id).count(),1,target);
    assert.ok(await page.locator("main h1").count()>0);
  };
  await page.goto(file(entry));
  await go(guide);
  for(const target of destinations) {
    const prior=page;
    await go(target);
    if(page===prior)await page.goBack();
    else {await page.close();page=prior;}
    await page.waitForURL(file(guide));
  }
  if(entry.startsWith("chapters/")){
    for(const [section,lesson] of [["precision","precision-and-quantization.html#rounding-study"],
                                   ["residency","memory-and-reuse.html#residency-study"]]){
      await go(final+"#inference-studies");
      await go("inference/"+lesson);
      await go(final+"#"+section+"-files");
      assert.equal(await page.locator('main a[href$="/'+section+'/audit.py"]').count(),1);
      await go(guide);
    }
  }
  console.log(entry,destinations.length,"outward and return routes");
  await context.close();
}
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||(fs.existsSync(chrome)?chrome:undefined)});
  try{for(const [entry,targets] of routes)await walk(browser,entry,targets);}
  finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
