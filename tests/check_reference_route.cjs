// Run against a staged book with the architecture reference projection.
const {chromium} = require("../ci/browser/node_modules/playwright");
const fs = require("node:fs");
const path = require("node:path");
const root = path.resolve(process.argv[2]);
const assert = require("node:assert/strict");
const structure = require("../book_structure.json");
const rows = structure.parts.flatMap(part => part.chapters);
const file = name => "http://localhost/" + name;
const url = n => file(rows[n-1].file.replace(/qmd$/,"html"));
const sidebar = "#quarto-sidebar .sidebar-menu-container";
const links = sidebar + ' a.sidebar-link[href*="chapters/"]';
const toggle = sidebar + " .asi-route-toggle";
const profile = [7,5,1];
const read = locator => locator.evaluateAll(links => links.map(a => a.href.split("?")[0]));
function checkReadingLinks() {
  // Only check local targets belonging to the two books. Other publications
  // (paper library and research registries) have their own build stages.
  const base = structure.site_url;
  const urls = rows.map(row=>row.file.replace(/qmd$/,"html"));
  const readers = require("../editions/reader_manuscript/current/manifest.json").units;
  urls.push(...readers.map(unit=>"reader/"+unit.source_file.replace(/qmd$/,"html")));
  const ids = new Map();
  const bodies = new Map();
  for (const name of [...urls,"index.html","products/architecture-reference/index.html"]) {
    const html = fs.readFileSync(path.join(root,name),"utf8");
    bodies.set(name,html.split(/<main\b/).pop().split("</main>")[0]);
  }
  for (const [name,body] of bodies) {
    for (const match of body.matchAll(/<a\b[^>]*\bhref="([^"]+)"/g)) {
      const href = new URL(match[1],new URL(name,base));
      if (!href.href.startsWith(base)) continue;
      const dest = decodeURIComponent(href.href.slice(base.length).split(/[?#]/)[0]);
      if (!/^(chapters|reader\/chapters|inference|training|appendices|experiments\/decision_lab)\//.test(dest)) continue;
      if (!/\.(html|py)$/.test(dest)) continue;
      const target = path.join(root,dest);
      assert.ok(fs.existsSync(target),name+" to "+dest);
      if (!href.hash) continue;
      if (!ids.has(dest)) {
        const text = fs.readFileSync(target,"utf8");
        ids.set(dest,new Set([...text.matchAll(/\sid="([^"]+)"/g)].map(m=>m[1])));
      }
      assert.ok(ids.get(dest).has(decodeURIComponent(href.hash.slice(1))), name+" to "+match[1]);
    }
  }
}

async function serve(page) {
  await page.route("**/*", async route => {
    const request = new URL(route.request().url());
    const target = path.resolve(root,"."+decodeURIComponent(request.pathname));
    if (request.origin!=="http://localhost" || !target.startsWith(root+path.sep) ||
        !fs.existsSync(target) || !fs.statSync(target).isFile()) return route.abort();
    return route.fulfill({path:target});
  });
}
(async () => {
  checkReadingLinks();
  const browser = await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE ||
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"});
  try {
    const all = rows.map((_,i) => url(i+1));
    const main = all.filter((_,i) => rows[i].publication.visibility==="main_book" && ![19,34].includes(i+1));
    assert.equal(main.length,56);
    const plain = await browser.newPage({javaScriptEnabled:false});
    await serve(plain);
    await plain.goto(file("products/architecture-reference/index.html"));
    const found = (await read(plain.locator('main a[href*="chapters/"]'))).filter(x=>all.includes(x));
    assert.deepEqual(found.slice(-89),all);
    assert.deepEqual(found.slice(0,89).sort(),[...all].sort());
    await plain.goto(file("index.html"));
    assert.deepEqual(await read(plain.locator(links)),all);
    await plain.close();
    for (const width of [1280,390]) {
      const page = await browser.newPage({viewport:{width,height:850}});
      await serve(page);
      page.setDefaultTimeout(12000);
      await page.goto(file("index.html"));
      const flat = () => page.locator(links).evaluateAll(links =>
        links.filter(a => !a.closest("details")).map(a=>a.href.split("?")[0]));
      assert.deepEqual(await flat(),main);
      const branches = page.locator(sidebar + " details.asi-branch");
      assert.deepEqual((await branches.evaluateAll(items => items.filter(x=>!x.closest("li.sidebar-item"))
        .map(x=>x.querySelectorAll("a").length))),profile);
      assert.equal((await read(page.locator(links))).length,89);
      for (let i=0;i<rows.length;i++) {
        const row=rows[i];
        if (row.publication.visibility!=="technical_detail" && ![19,34].includes(i+1)) continue;
        const parent = [19,34].includes(i+1) ? i : rows.findIndex(r=>r.id===row.publication.parent_id)+1;
        const entry=page.locator(links).nth((await read(page.locator(links))).indexOf(url(i+1)));
        assert.equal(await entry.evaluate(a=>a.closest("details").parentNode.querySelector("a").href.split("?")[0]),url(parent));
      }
      if (width<600) await page.locator(".quarto-btn-toggle").first().click();
      const button = page.locator(toggle);
      await button.focus();
      await page.keyboard.press("Enter");
      assert.deepEqual(await read(page.locator(links)),all);
      await page.keyboard.press("Space");
      assert.deepEqual(await flat(),main);
      for (const [a,b] of [[18,19],[19,18],[33,34],[34,33],[37,39],[66,63],[12,14],[24,26],[66,64]]) {
        await page.goto(url(a));
        const route = await read(page.locator("main .asi-main-route a"));
        const position = main.indexOf(url([19,34].includes(a) ? a-1 : a));
        assert.deepEqual(route,[main[position-1],main[position+1]]);
        assert.ok((await read(page.locator("main .asi-companions a"))).includes(url(b)),String(a));
        assert.equal(await page.locator(links+".active").evaluate(a=>a.closest("details")?.open ?? true),true);
      }
      for (const [a,b] of [[18,19],[33,34],[37,39],[66,63],[12,14],[24,26]]) {
        await page.goto(url(a));
        const next = page.locator("main .asi-companions a").filter({hasText:rows[b-1].title}).first();
        await next.focus();
        await page.keyboard.press("Enter");
        await page.waitForURL(u=>u.href.split("?")[0]===url(b));
        const back = page.locator("main .asi-companions a").first();
        assert.equal((await read(back))[0],url(a));
        await back.click();
        await page.waitForURL(u=>u.href.split("?")[0]===url(a));
      }
      await page.close();
    }

    // Serve files directly from the staged tree through Playwright. Search
    // needs an HTTP origin to fetch the Quarto index. No external requests.
    const ids = ["corrected-citation","independent-projects","review-under-shift",
      "rivals-on-projects","pricing-the-track","who-received-review","read-the-sign",
      "topic-or-monitoring","two-strokes"];
    const destinations = [37,59,7,54,32,33,31,74,55];
    const hits = JSON.parse(fs.readFileSync(path.join(root,"search.json"),"utf8"));
    for (let i=0;i<ids.length;i++) {
      const where = rows[destinations[i]-1].file.replace(/qmd$/,"html");
      // Quarto indexes third-level headings within their containing section.
      const source = fs.readFileSync(rows[destinations[i]-1].file,"utf8");
      const heading = source.split(" {#"+ids[i]+"}")[0].split("### ").pop();
      const html = fs.readFileSync(path.join(root,where),"utf8");
      assert.ok(html.includes('id="'+ids[i]+'"'), ids[i]);
      assert.ok(hits.some(hit=>hit.href.startsWith(where+"#") && hit.text.includes(heading)),ids[i]);
    }
    const page = await browser.newPage({viewport:{width:1280,height:850}});
    page.setDefaultTimeout(12000);
    await serve(page);
    for (const [query,n] of [["Which citation survives",37],["cache-hit economics",66],
        ["worked contestability",14],["worked revocation",26],["worked rollback",19]]) {
      await page.goto("http://localhost/index.html");
      const input = page.locator("#quarto-search input.aa-Input");
      await input.fill(query);
      const destination = rows[n-1].file.replace(/qmd$/,"html");
      const link = page.locator('.search-result-link[href*="'+destination+'"]').first();
      await link.locator(".asi-search-kind").first().waitFor();
      assert.match(await link.innerText(),/technical reference/i);
      await link.click();
      await page.waitForURL(u=>u.pathname==="/"+destination);
      assert.ok(await page.evaluate(()=>!location.hash || !!document.getElementById(decodeURIComponent(location.hash.slice(1)))));
    }
    await page.close();
    console.log("Reference, static fallback, full order, 56 leads, 20 children, 13 specialist entries and linked lookups passed.");
  } finally {await browser.close();}
})().catch(error => {console.error(error);process.exitCode=1;});
