/* Matched browser journeys through the two verified publication artifacts. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {chromium} = require("playwright");

const home = "https://corbensorenson.github.io/asi-stack-book/";
const readerDory = "reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#choose-loop-depth";
const techDory = "chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.html#shared-depth-choices";
const reg = "products/evidence-registry/";

async function offline(context, directory, requests) {
  await context.route("**/*", async route => {
    const url = route.request().url();
    if (!url.startsWith(home)) return route.abort();
    const relative = decodeURIComponent(new URL(url).pathname.slice(new URL(home).pathname.length));
    let file = path.resolve(directory, relative);
    if (file !== directory && !file.startsWith(directory + path.sep)) return route.abort();
    if (fs.statSync(file, {throwIfNoEntry:false})?.isDirectory()) file = path.join(file, "index.html");
    const stat = fs.statSync(file, {throwIfNoEntry:false});
    if (!stat?.isFile()) return route.fulfill({status:404});
    requests.push({path:relative || "index.html", bytes:stat.size});
    return route.fulfill({path:file});
  });
}

async function journey(browser, dir, edition, viewport, name, run) {
  const context = await browser.newContext({viewport});
  const requests = [];
  await offline(context, path.resolve(dir), requests);
  try {
    const page = await context.newPage();
    return {edition, width:viewport.width, name, ...await run(page, requests, context)};
  } finally {
    await context.close();
  }
}

async function firstLesson(page, requests) {
  await page.goto(home);
  const initial = requests.find(row => row.path === "index.html").bytes;
  const link = page.getByRole("link", {name:"Read the argument", exact:true});
  const href = await link.evaluate(a => a.href);
  await link.click();
  await page.waitForURL(url => url.href === href);
  const exercise = page.locator("#first-sitting");
  const details = exercise.locator("details");
  assert((await details.getAttribute("open")) === null);
  await exercise.locator("summary").press("Enter");
  assert(await exercise.getByText(/Hold the two-file patch/).isVisible());
  const pagePath = new URL(href).pathname.slice(new URL(home).pathname.length);
  return {destination:href, initial_html_bytes:initial,
          exercise_html_bytes:requests.find(row => row.path === pagePath).bytes,
          keyboard_disclosure:true};
}

async function lookupCase(page, requests) {
  await page.goto(home);
  const mobile = page.locator("button.quarto-search-button:visible");
  const trigger = await mobile.count() ? mobile : page.locator("#quarto-search button:visible").first();
  await trigger.click();
  const length = requests.length;
  const input = page.locator("input.aa-Input:visible").first();
  await input.fill("SciFact claim 1201");
  const match = page.locator("li.aa-Item a.search-result-link").filter({hasText:"SciFact claim 1201"}).first();
  await match.waitFor();
  const destination = await match.evaluate(link => link.href);
  assert(new URL(destination).hash.endsWith("--case-1201"));
  await match.click();
  await page.waitForURL(url => url.hash.endsWith("--case-1201"));
  assert(await page.locator("[id$='--case-1201']").first().isVisible());
  const indexReads = requests.slice(length).filter(row => /(?:^|\/)(?:case-lookup\/\d+|search|evidence-search)\.json$/.test(row.path));
  return {destination:page.url(), index_reads:indexReads,
          index_bytes:indexReads.reduce((total,row) => total + row.bytes, 0)};
}

async function doryRoundTrip(page, requests, context, revised) {
  await page.goto(home + readerDory);
  const link = page.locator("[data-asi-research-edition]");
  if (revised) await page.waitForFunction(() =>
    document.querySelector("[data-asi-research-edition]").hash === "#shared-depth-choices");
  const destination = await link.evaluate(a => a.href);
  const opensTab = (await link.getAttribute("target")) === "_blank";
  const popup = opensTab ? context.waitForEvent("page") : undefined;
  await link.click();
  const active = popup ? await popup : page;
  await active.waitForURL(url => url.href === destination);
  const exact = destination === home + techDory;
  if (exact) {
    await active.waitForFunction(() =>
      document.querySelector("[data-asi-reader-edition]").hash === "#choose-loop-depth");
    await active.locator("[data-asi-reader-edition]").click();
    await active.waitForURL(url => url.href === home + readerDory);
  }
  return {technical_destination:destination, returned_to_exercise:exact};
}

async function condensed(page, requests) {
  const chapter = "chapters/executable-specifications-and-lean-proof-envelope.html";
  await page.goto(home + chapter + "?view=human#core-claim");
  await page.waitForFunction(() => document.documentElement.dataset.asiReaderOverlayProcessed === "true");
  assert(await page.locator("#core-claim").isVisible());
  assert(new URL(page.url()).hash === "#core-claim");
  const matching = await page.locator("html").getAttribute("data-asi-reader-overlay-matching");
  assert(Number(matching) > 0);
  return {destination:page.url(), matching_operations:Number(matching),
          chapter_html_bytes:requests.find(r => r.path === chapter).bytes,
          deferred_bytes:requests.filter(r => r.path.startsWith("assets/condensed/")).reduce((n,r) => n+r.bytes,0)};
}

async function releaseRead(page, requests, revised) {
  await page.goto(home);
  const title = revised ? "Read the brief crossover result" : "Read the crossover and replay";
  const link = page.getByRole("link", {name:title, exact:true});
  const href = await link.evaluate(a => a.href);
  await link.click();
  await page.waitForURL(url => url.href === href);
  const result = page.locator("#release-crossover-decision");
  assert(await result.getByText(/above the frozen 3 ms allowance/).isVisible());
  const relative = new URL(href).pathname.slice(new URL(home).pathname.length);
  const payload = requests.find(r => r.path === relative).bytes;
  if (revised) {
    await page.goto(home+"reader/first-lesson.html#release-placement");
    const exercise = page.locator("#release-placement");
    await exercise.locator("summary").press("Enter");
    assert(await exercise.getByText(/Both placements need to pass the same gates/).isVisible());
  }
  return {destination:href, result_html_bytes:payload, reciprocal_exercise_checked:revised};
}

async function main() {
  const [baseline, live] = process.argv.slice(2);
  assert(baseline && live);
  const browser = await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined});
  const results = [];
  try {
    for (const [edition, dir] of [["previous", baseline], ["revised", live]]) {
      for (const viewport of [{width:1280,height:850}, {width:390,height:844}]) {
        for (const [name, run] of [
          ["first approval", firstLesson],
          ["SciFact claim 1201", lookupCase],
          ["Dory edition round trip", (page,requests,ctx) => doryRoundTrip(page,requests,ctx,edition === "revised")],
          ["saved Condensed anchor", condensed],
          ["historical release result", (page,requests) => releaseRead(page,requests,edition === "revised")],
        ]) results.push(await journey(browser, dir, edition, viewport, name, run));
      }
    }
  } finally {
    await browser.close();
  }
  process.stdout.write(JSON.stringify({results}, null, 2)+"\n");
}
main().catch(error => { console.error(error); process.exitCode = 1; });
