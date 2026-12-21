const { chromium } = require("playwright"),
  fs = require("fs"),
  assert = require("assert").strict,
  bk = require("./dist/data/book.json"),
  M = require("./dist/data/models.json").models;
(async () => {
  const b = await chromium.launch({
    executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE,
  });
  try {
    const p = await b.newPage(),
      errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.on("response", (r) => {
      if (r.status() >= 400) errors.push(r.url());
    });
    p.setDefaultTimeout(3500);
    const click = (act) =>
      p
        .locator("[data-do=" + act + "]")
        .first()
        .click();
    async function file(act) {
      const [d] = await Promise.all([p.waitForEvent("download"), click(act)]);
      return JSON.parse(fs.readFileSync(await d.path()));
    }
    const fit = async (k) => {
      const w = await p.evaluate(
        () => document.documentElement.scrollWidth - innerWidth,
      );
      if (w > 1) errors.push([k, w]);
    };
    for (let w of [1360, 390, 320, 960]) {
      await p.setViewportSize({ width: w, height: 820 });
      await p.goto(process.env.ATLAS_URL || "http://127.0.0.1:48736/");
      await p.waitForSelector(".stack");
      await fit("home");
      await click("theme");
      await click("agents");
      assert.equal(await p.locator("dialog a[download]").count(), 6);
      await click("close");
      await click("search");
      await p.fill("#query", "qwen 4");
      await p.keyboard.press("Enter");
      await p.waitForSelector(".choice");
      assert(
        (await p.locator(".choice").first().innerText()).includes("Qwen4"),
      );
      await p.locator('a[href="#compare/47/48"]').click();
      await p.fill("#loop1", "8");
      await p.fill("#tokens", "4097");
      let rec = await file("export");
      assert.equal(rec.results[1].applications, 36);
      assert.equal(rec.tokens, 4097);
      await p.reload();
      await p.waitForSelector("#loop1");
      assert.deepEqual(await file("export"), rec);
      await p.fill("#tokens", "0");
      assert(await p.isDisabled("[data-do=export]"));
      await p.fill("#tokens", "8192");
      await click("selectModel");
      await p.fill("#query", "gemma 4 31b");
      await p.locator("#matches button").first().click();
      await p.waitForSelector(".time");
      await fit("chooser");
      console.log(w, "home / search / compare / loop round trip");
      await p.evaluate(() => (location.hash = "#map/12"));
      await p.waitForSelector(".graph");
      await click("in");
      await click("reset");
      await click("focus");
      await click("directory");
      await p.locator('dialog [href="#map/14"]').click();
      await p.waitForSelector('.nodeDetail a[href="#read/14"]');
      await fit("map");
      await p.locator(".nodeDetail a").first().click();
      await p.waitForSelector("article");
      await click("save");
      await click("share");
      let pass = await file("passage");
      assert.equal(pass.unit, 14);
      await fit("read");
      await click("type");
      await click("face");
      for (let i of w === 390 || w === 1360
        ? bk.units.map((u) => u.id)
        : [1, 19, 21, 25]) {
        await p.evaluate((i) => (location.hash = "#read/" + i + "/0"), i);
        await p.waitForFunction(
          (i) =>
            document
              .querySelector(".tools .micro")
              ?.innerText.includes(String(i).padStart(2, "0")),
          i,
        );
        assert.equal(
          await p.locator(".passage").count(),
          bk.units[i - 1].sections.length,
        );
        await p.evaluate(async () => {
          await Promise.all([...document.images].map((im) => im.decode()));
        });
        await fit("unit" + i);
      }
      await p.evaluate(() => (location.hash = "#read/19/14"));
      await p.waitForSelector("#s14 a.btn");
      await p.waitForTimeout(170);
      assert((await p.url()).endsWith("#read/19/14"), p.url());
      await p.locator("#s14 a.btn").click();
      await p.waitForSelector("#tokens");
      await p.fill("#tokens", "4096");
      assert((await p.locator("#output").innerText()).includes("224 MiB"));
      console.log(w, "map / units / settings / lesson replay");
      for (let j of w === 390 || w === 1360
        ? M.map((m, j) => j)
        : [0, 19, 46, 48]) {
        await p.evaluate((j) => (location.hash = "#compare/" + j + "/33"), j);
        await p.waitForFunction(
          (j) => location.hash.startsWith("#compare/" + j + "/33/"),
          j,
        );
        await fit("pair" + j);
        assert.equal(
          await p.locator(".strips").first().locator("span").count(),
          M[j].blocks,
        );
      }
      console.log(w, "model profiles checked");
    }
    console.log(errors);
    assert.equal(errors.length, 0);
  } finally {
    await b.close();
  }
})();
