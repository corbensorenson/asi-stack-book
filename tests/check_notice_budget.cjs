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
          const lines=await id("log").locator("li").allTextContents();
          assert.equal(lines.length,5);
          let balance=20;
          for(const [i,r] of trial.rows.entries()){
            balance-=r.pool.length+2*r.checks.length;
            assert(lines[i].includes("proposed "+(r.pool.map(x=>x[0]).join(", ")||"none")+
              " · checked "+(r.checks.join(", ")||"none")+" · "));
            assert(lines[i].endsWith(" · "+balance+" left"));
            assert.equal(lines[i].includes("sent revision "),Boolean(r.sent));
          }
          assert.ok(await id("desk").evaluate(el=>el.scrollWidth<=el.clientWidth+1));
        }
        if(process.argv[2]){
          const tmp=fs.mkdtempSync(path.join(require("node:os").tmpdir(),"desk exchange "));
          const game=(...args)=>execFileSync("python3",["-ISB",path.join(root,"experiments/last_shift/notice_game.py"),...args]);
          try{
            await id("width").selectOption("2");
            await id("checks").selectOption("2");
            await id("order").selectOption("reverse");
            await id("prediction").selectOption("Pine English kiosk");
            const [download]=await Promise.all([p.waitForEvent("download"),id("export").click()]);
            const saved=path.join(tmp,"one.json");
            await download.saveAs(saved);
            game("--verify",saved);
            const incoming=path.join(tmp,"reply.json");
            game("--world","132","--save",incoming);
            const other=await browser.newPage({viewport:{width,height:870}});
            await other.route(/^https?:/,route=>route.abort());
            await other.goto(await id("share").evaluate(a=>a.href),{waitUntil:"domcontentloaded"});
            assert.equal(await other.locator("#notice-score").innerText(),"4 available · 4 delivered · 18 of 20 spent");
            const file=other.locator("#notice-import");
            await file.setInputFiles(incoming);
            await other.getByText("Verified. Approvals 122 → 132.").waitFor({timeout:3000});
            assert.equal(await other.locator("#notice-score").innerText(),"4 available · 3 delivered · 20 of 20 spent");
            const forged=JSON.parse(fs.readFileSync(saved));
            forged.run.rows[0].left=17;
            fs.writeFileSync(saved,JSON.stringify(forged));
            await file.setInputFiles(saved);
            await other.getByText(/Rejected inconsistent/).waitFor({timeout:3000});
            assert.equal(await other.locator("#notice-world").inputValue(),"132");
            await other.close();
          }finally{fs.rmSync(tmp,{recursive:true,force:true})}
        }
        await id("reset").press("Enter");
        assert.equal(await id("score").innerText(),initial);
      }
      await p.close();
      console.log("Notice budget passed",width,js);
    }
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
