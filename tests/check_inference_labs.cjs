// Offline smoke and boundary checks for the actual rendered Quarto lessons.
// node tests/check_inference_labs.cjs /path/to/_site
const {chromium} = require("../ci/browser/node_modules/playwright");
const assert = require("node:assert/strict");
const {pathToFileURL} = require("node:url");
const path = require("node:path");
const fs = require("node:fs");
const root = path.resolve(process.argv[2] || "_site");
const course = require("../book_structure.json").inference_course;
const pages = [course.guide, ...course.chapters];
const chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const config = process.env.CHROME_PATH || (fs.existsSync(chrome) ? chrome : undefined);
// The two courses share a checkpoint viewer and one archive. Exercise the
// installed supplement and the actual rendered control without a network.
async function checkTickets(page, js) {
  const file = path.join(root, "training/experimental-training-science.html");
  await page.goto(pathToFileURL(file).href);
  const records = JSON.parse(fs.readFileSync(
    path.join(root, "experiments/course_lab/learning.json"), "utf8")).panel.observations;
  assert.equal(await page.locator("#watch-the-tickets tbody tr").count(), records.length);
  const viewer = page.locator("#ticket-viewer");
  if (!js) {
    assert.equal(await viewer.isVisible(), false);
    await page.locator("#watch-the-tickets summary").first().press("Enter");
    assert.match(await page.locator("#watch-the-tickets").innerText(), /23.9%/);
    return;
  }
  const menu = viewer.locator("select");
  await menu.waitFor();
  await page.evaluate(() => document.fonts.ready);
  assert.equal(await menu.locator("option").count(), 27);
  assert.equal(await menu.inputValue(), "18");
  assert.ok(await viewer.evaluate(el => el.scrollWidth <= el.clientWidth + 1), "ticket overflow");
  const labels = viewer.locator("#ticket-trace > div:first-child > span");
  assert.equal(await labels.count(), 4);
  assert.ok(await labels.evaluateAll(cells => cells.every(cell => {
    const range = document.createRange();
    range.selectNodeContents(cell);
    return range.getClientRects().length === 1 && cell.scrollWidth <= cell.clientWidth + 1;
  })), "ticket header wrapped or overflowed");
  for (let i = 0; i < 27; i++) {
    await menu.selectOption(String(i));
    const values = await viewer.locator("#ticket-trace > div").evaluateAll(
      lines => lines.slice(1).map(row => row.children[3].textContent));
    assert.deepEqual(values, records.map(r => (100*r.p[i]).toFixed(2)+"%"));
  }
}

async function run() {
  const browser = await chromium.launch({headless:true, executablePath:config});
  try {
    for (const [width,js] of [[320,true],[1280,true],[390,false]]) {
      const page = await browser.newPage({viewport:{width,height:850}, javaScriptEnabled:js, offline:true});
      page.setDefaultTimeout(5000);
      const errors = [];
      page.on("pageerror",e=>errors.push(e.message));
      let count = 0;
      for (const source of pages) {
        const file = path.join(root,source.replace(".qmd",".html"));
        await page.goto(pathToFileURL(file).href);
        if (js && source!==course.guide) {
          await page.locator("main [data-diagram-source] svg,main .mermaid svg").first().waitFor({state:"attached"});
          assert.equal(await page.locator("main .error-icon").count(),0,source);
        }
        const geometry = await page.evaluate(()=>[document.documentElement.scrollWidth,window.innerWidth]);
        assert.ok(geometry[0]<=geometry[1]+1,source+" "+geometry);
        const labs = page.locator("main .infer-demo");
        for (const panel of await labs.all()) {
          const id = await panel.getAttribute("data-inference-lab");
          if (!js) {
            assert.equal(await panel.isVisible(),false);
            assert.ok(await page.locator("main details summary").count()>=3);
            continue;
          }
          assert.ok(await panel.isVisible(),id);
          count++;
          const status = panel.locator(".infer-result");
          const text = () => status.innerText();
          const original = await text();
          const validResult = async () => {
            const value = await text();
            if (id==="bill" && await panel.locator("#bill-accepted").inputValue()==="0") {
              assert.match(value,/^\$[0-9.]+ spent, 0 accepted\. Cost and energy per success are undefined\.$/);
            } else assert.doesNotMatch(value,/undefined|NaN|Infinity/);
          };
          const reset = panel.getByRole("button",{name:"Reset example"});
          const set = async (key,v) => {
            const control = panel.locator("#"+id+"-"+key);
            if (typeof v === "string") await control.selectOption(v);
            else await control.fill(String(v));
          };
          for (const control of await panel.locator("select,input").all()) {
            assert.ok(await control.evaluate(c=>c.labels.length>0),id);
            await control.focus();
            if (await control.evaluate(c=>c.type==="range")) {
              for (const key of ["Home","End"]) {
                await control.press(key);
                await validResult();
              }
            } else {
              for (const option of await control.locator("option").allTextContents()) {
                await control.selectOption(option);
                await validResult();
              }
            }
            await reset.click();
            assert.equal(await text(),original);
          }
          if (id==="tickets") {
            assert.match(original,/Print @4.*17.78%/);
            await panel.locator("#tickets-p").press("ArrowLeft");
            assert.match(await text(),/Chance of @3 is 0%/);
            await set("mask","None");
            assert.match(await text(),/No legal/);
            await set("mask","End only");
            assert.match(await text(),/Stop/);
            await reset.click();
            await set("policy","Min-p");
            await set("p",.32);
            assert.match(await text(),/17.78%/);
            await set("p",.33);
            assert.match(await text(),/Chance of @3 is 0%/);
          } else if (id==="attention") {
            assert.match(original,/Mixed value 6\./);
            await set("position",1);
            await set("value",100);
            assert.match(await text(),/Mixed value 5\./);
            await set("mask","Broken · all positions");
            assert.match(await text(),/36.6667.*leaked/);
          } else if (id==="fit") {
            assert.match(original,/Over budget.*7 whole/);
            await set("capacity",13);
            assert.match(await text(),/Fits.*8 whole/);
          } else if (id==="roof") {
            assert.match(original,/4,000 tokens\/s/);
            await set("tokens",100);
            assert.match(await text(),/crossover/);
            await set("context",256);
            assert.match(await text(),/Transfers set/);
          } else if (id==="quant") {
            assert.match(original,/Wrong ticket.*0.4667.*0.0517/);
            await set("radius",0.78);
            assert.match(await text(),/Correct ticket.*0.52.*0.195/);
            assert.match(await panel.innerText(),/0.13 → code 1 → 0.26/);
            assert.match(await panel.innerText(),/−?0.78.*outside range/);
          } else if (id==="draft") {
            assert.match(original,/Draft wins.*2.952.*1.1808/);
            await set("pass",0);
            assert.match(await text(),/Ordinary wins.*Expect 1 /);
            await set("pass",100);
            assert.match(await text(),/Expect 4 /);
            await set("verify",65);
            assert.match(await text(),/Tie/);
          } else if (id==="blocks") {
            assert.match(original,/11 live.*1 unused.*3 copied/);
            await set("event","Append Y");
            assert.match(await text(),/12 live.*0 unused/);
            await set("length",8);
            assert.match(await text(),/10 live.*6 unused.*0 copied/);
            await set("identity","Different tenant");
            assert.match(await text(),/Reuse denied.*18 live/);
            await set("event","Release both");
            assert.match(await text(),/0 live.*6 blocks released/);
          } else if (id==="queue") {
            assert.match(original,/2 of 3.*18 ms/);
            assert.match(original,/1\.06×.*p95 wait to completion is 18 ms.*only 2/);
            assert.match(await panel.innerText(),/Short · 7 ms · met/);
            await set("policy","Continuous · whole prompt");
            assert.match(await text(),/1 of 3.*16 ms/);
            assert.match(await text(),/2×.*p95 wait to completion is 13 ms/);
            await set("policy","Static");
            assert.match(await text(),/2 of 3.*17 ms/);
            await set("admit","Decline short");
            assert.match(await text(),/2 completed.*1 declined/);
            assert.match(await text(),/p95 wait to completion is 15 ms.*only 1/);
          } else if (id==="adaptive") {
            assert.match(original,/Check.*0.01 /);
            await set("budget",60);
            assert.match(await text(),/Tool.*0.71 /);
            await set("tool","Unavailable");
            await set("harm",4);
            assert.match(await text(),/Stop/);
          } else if (id==="bill") {
            assert.match(original,/1.42 spent.*0.01775 per success/);
            await set("busy",0);
            assert.equal(await text(),original);
            await set("mode","Separate · $0.20 per kWh");
            assert.match(await text(),/1.5 spent/);
            await set("accepted",0);
            assert.match(await text(),/per success are undefined/);
          } else if (id==="state") {
            assert.match(original,/72 positions/);
            assert.match(await panel.innerText(),/410 pairs/);
            assert.match(await panel.innerText(),/128 pairs/);
            await set("window",104);
            assert.match(await text(),/^0 positions/);
          } else throw new Error("Add a boundary check for "+id);
          await reset.press("Enter");
          assert.equal(await text(),original);
          assert.ok(await panel.evaluate(e=>e.scrollWidth<=e.clientWidth+1),id+" overflow");
          if (process.env.LAB_SCREENSHOTS) await panel.screenshot({
            path:path.join(process.env.LAB_SCREENSHOTS,id+width+".png")});
        }
      }
      assert.equal(count,js?11:0);
      await checkTickets(page, js);
      assert.deepEqual(errors,[]);
      console.log(width,js?"JS":"static",pages.length,"pages",count,"active experiments");
      await page.close();
    }
  } finally { await browser.close(); }
}
run().catch(e=>{console.error(e);process.exitCode=1});
