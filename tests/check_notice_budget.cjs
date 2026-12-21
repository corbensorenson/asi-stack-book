/* Run on a generated appendix or the unmodified HTML block in the manuscript. */
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const {execFileSync} = require("node:child_process");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const root = path.join(__dirname,"..");
const panel = JSON.parse(execFileSync("python3",["-ISB",path.join(root,"experiments/last_shift/investigate.py"),"--json"])).scale;
(async () => {
  const browser = await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
  try {
    for(const width of [390,1360]) for(const js of [true,false]){
      const p = await browser.newPage({viewport:{width,height:850},javaScriptEnabled:js});
      p.setDefaultTimeout(5000);
      if(process.argv[2]){
        await p.route(/^https?:/,route=>route.abort());
        await p.goto(pathToFileURL(path.resolve(process.argv[2])).href,{waitUntil:"domcontentloaded"});
        assert.ok((await p.locator("main").innerText()).includes("On paper"));
      }else{
        const s=fs.readFileSync(path.join(root,"appendices/research-experiment-templates.qmd"),"utf8");
        await p.setContent(s.split("{#notice-budget}")[1].split("```{=html}")[1].split("```")[0]);
      }
      const id = key => p.locator("#notice-"+key);
      assert.equal(await id("desk").isVisible(),js);
      if(js){
        const initial = await id("score").innerText();
        for(const trial of panel){
          await id("checks").selectOption(String(trial.checks));
          await id("width").selectOption(String(trial.width));
          await id("current").setChecked(trial.memory);
          const sent = trial.rows.filter(r=>r.sent).length;
          const paid = trial.rows.reduce((n,r)=>n+r.pool.length+2*r.checks.length,0);
          const available=trial.rows.filter((r,i)=>r.pool.some(([rev])=>rev===[2,2,1,null,2][i])).length;
          assert.equal(await id("score").innerText(),available+" available · "+sent+" delivered · "+paid+" of 20 spent");
          assert.equal(await id("log").locator("li").count(),5);
          assert.ok(await id("desk").evaluate(el=>el.scrollWidth<=el.clientWidth+1));
        }
        await id("reset").press("Enter");
        assert.equal(await id("score").innerText(),initial);
      }
      await p.close();
      console.log("Notice budget passed",width,js);
    }
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
