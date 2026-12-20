#!/usr/bin/env node
/* Browser coverage of the public search, paper and evidence paths. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require(require.resolve("playwright", {
  paths: [path.join(__dirname, "..", "ci", "browser")],
}));

const live = process.argv[2] === "--live";
const site = path.resolve(process.argv[2] || "_site");
const root = "https://corbensorenson.github.io/asi-stack-book/";
const inlineMathPaper = "papers/treellm.html";
const displayMathPaper = "papers/deterministic_capability_compilation.html";
const mathPapers = [
  inlineMathPaper,
  "papers/reflexive_router_whitepaper.html",
  "papers/learning_compute_topology.html",
  displayMathPaper,
];

async function serveCandidate(context) {
  // Keep Quarto's canonical origin so same-page links keep their normal
  // navigation behavior. The browser receives only bytes from the candidate.
  await context.route("**/*", async route => {
    const url = route.request().url();
    if (!url.startsWith(root)) return route.abort();
    const relative = decodeURIComponent(new URL(url).pathname.slice(new URL(root).pathname.length));
    let target = path.resolve(site, relative);
    if (!target.startsWith(site + path.sep) && target !== site) return route.fulfill({ status: 404 });
    if (fs.statSync(target, { throwIfNoEntry: false })?.isDirectory()) target = path.join(target, "index.html");
    if (!fs.statSync(target, { throwIfNoEntry: false })?.isFile()) return route.fulfill({ status: 404 });
    return route.fulfill({ path: target });
  });
}

async function checkSourceIndex(context) {
  const page = await context.newPage();
  try {
    await page.setViewportSize({width: 320, height: 840});
    await page.goto(root + "products/evidence-registry/knowledge-graph/works.html");
    const group = page.getByLabel("Document group");
    const role = page.getByLabel("Source role");
    const rows = page.locator("article:not([hidden])");
    const count = await rows.count();
    await role.selectOption("Derived synthesis");
    assert.equal(await rows.count(), 6);
    await group.selectOption("Standards and specifications");
    assert.equal(await rows.count(), 0);
    await page.getByRole("button", {name: "Clear filters"}).press("Enter");
    assert.equal(await rows.count(), count);
    await page.getByLabel("Filter entries").fill("ext_deepseek_r1_2025");
    assert.equal(await rows.count(), 1);
    assert.match(await rows.innerText(), /Inventory venue — Nature/);
    assert.match(await rows.innerText(), /Bibliography venue — arXiv/);
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  } finally {
    await page.close();
  }
}

async function checkPaperLibrary(context) {
  const page = await context.newPage();
  try {
    await page.setViewportSize({ width: 320, height: 830 });
    await page.goto(root + "papers/index.html");
    const form = page.locator("#paper-filters");
    const results = page.locator(".paper-entry:visible");
    const kind = form.getByLabel("Source role");
    const terms = form.getByRole("searchbox");
    const owner = form.getByLabel("Owner chapter");
    const total = await results.count();
    const manifest = JSON.parse(fs.readFileSync(path.join(__dirname, "../papers/paper_library.json"), "utf8"));
    assert.equal(total, manifest.records.length);
    await terms.fill("compression");
    assert(await results.count() > 0 && await results.count() < total);
    await terms.fill("");
    await kind.selectOption("Derived synthesis");
    const derived = manifest.records.filter(row => row.lineage_role === "derived_book_synthesis");
    assert.deepEqual((await results.locator("h3 a:first-child").evaluateAll(
      links => links.map(a => a.href.split("/").pop()).sort()
    )), derived.map(row => row.source_id + ".html").sort());
    await kind.selectOption("Project working paper");
    await terms.fill("Circle Math");
    const drafts = manifest.records.filter(row => row.author_credit === "Circle Math");
    assert.equal(drafts.length, 8);
    assert.deepEqual(await results.locator("h3 a:first-child").evaluateAll(
      links => links.map(a => a.href.split("/").pop()).sort()
    ), drafts.map(row => row.source_id + ".html").sort());
    await owner.selectOption("../chapters/resource-economics-and-token-budgets.html");
    assert.deepEqual(await results.locator(".paper-id").allTextContents(),
      ["circle_hindsight", "circle_observation"]);
    await terms.fill("Answerability Atlas");
    assert.equal(await results.count(), 1);
    assert.match(await results.innerText(), /Answerability Atlas Project/);
    await results.locator("summary").press("Enter");
    assert(await results.locator('details a[href$="/resource-economics-and-token-budgets.html"]').isVisible());
    await terms.fill("no-such-manuscript");
    assert.equal(await results.count(), 0);
    assert.match(await form.getByRole("status").innerText(), /No matches/);
    await form.getByRole("button", { name: "Clear filters" }).press("Enter");
    await form.getByText(`Showing ${total} of ${total} papers.`).waitFor();
    assert.equal(await results.count(), total);
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  } finally {
    await page.close();
  }
}

async function search(browser, root, query, expected) {
  const page = await browser.newPage();
  await page.setViewportSize({ width: 1280, height: 860 });
  try {
    await page.goto(root);
    await page.locator("#quarto-search button").first().click();
    const input = page.locator("input.aa-Input:visible").first();
    const start = performance.now();
    await input.fill(query);
    const result = page.locator("li.aa-Item a.search-result-link").first();
    await result.waitFor();
    assert.match(await result.getAttribute("href"), expected, query);
    const resultUrl = new URL(await result.evaluate(link => link.href));
    assert.deepEqual(resultUrl.searchParams.getAll("q"), [query]);
    const firstUseful = performance.now() - start;
    const timing = await page.evaluate(async () => {
      const resource = performance.getEntriesByType("resource").find(entry => entry.name.endsWith("/search.json"));
      const bytes = await (await fetch("search.json")).text();
      const start = performance.now();
      JSON.parse(bytes);
      return { fetch_ms: resource?.duration, standalone_parse_ms: performance.now() - start };
    });
    await input.focus();
    if (!(await page.locator('li.aa-Item[aria-selected="true"]').count())) await page.keyboard.press("ArrowDown");
    const navigation = page.waitForRequest(request =>
      request.isNavigationRequest() && new URL(request.url()).pathname === resultUrl.pathname);
    await page.keyboard.press("Enter");
    assert.deepEqual(new URL((await navigation).url()).searchParams.getAll("q"), [query]);
    await page.waitForURL(expected);
    const target = decodeURIComponent(new URL(page.url()).hash.slice(1));
    assert(await page.locator("#" + target.replace(".", "\\.")).first().isVisible(), query);
    if (resultUrl.searchParams.get("view") === "ai") {
      await page.goto(resultUrl.href);
      await page.reload();
      assert.deepEqual(new URL(page.url()).searchParams.getAll("q"), [query]);
      assert.equal(new URL(page.url()).hash, resultUrl.hash);
      assert(await page.locator("#" + target.replace(".", "\\.")).first().isVisible(), query);
    }
    console.log(JSON.stringify({ query, first_useful_ms: Math.round(firstUseful), ...timing }));
  } finally {
    await page.close();
  }
}

async function checkCompactResearchLinks(context) {
  const page = await context.newPage();
  try {
    for (const [label, destination, anchor] of [
      ["Compare release observers on your own trace", "compare-your-release-trace.json", "compare-your-release-trace"],
      ["Why SciFact releases fail citation certification", "citation-certification-failures.json", "citation-certification-failures"],
      ["Choose a Dory serving depth", "eligible-depth-policy.json", "eligible-depth-policy"],
    ]) {
      await page.goto(root);
      const studies = page.locator("#when-a-request-times-out-after-it-takes-effect details summary")
        .filter({hasText: "Browse results, study limits and replays"});
      assert(await studies.isVisible());
      if (!await studies.evaluate(el => el.parentElement.open)) await studies.press("Enter");
      const link = page.getByRole("link", {name: label, exact: true});
      assert(await link.isVisible());
      const [response] = await Promise.all([
        page.waitForResponse(reply => reply.url().endsWith("/anchors/" + destination)),
        link.click(),
      ]);
      assert(response.ok());
      const payload = await response.json();
      assert.equal(new URL(payload.url).hash, "#" + anchor);
      if (anchor === "compare-your-release-trace") {
        assert.equal(payload.analyzer.citation, payload.url);
        assert(payload.analyzer.url.endsWith("/release-trace.py"));
      } else if (anchor === "citation-certification-failures") {
        const deciding = payload.evidence.find(row => row.id === "evidence_passage:scifact-certification-failures");
        assert.equal(deciding.certification_failures.totals.three.unjudged_paper, 57);
        assert.equal(deciding.comparison.totals.three.unsupported, 81);
        const flows = deciding.certification_failures.paired_outcomes;
        assert.equal(flows.held.justified, 2);
        assert.equal(flows.unjudged_paper.justified, 1);
        assert(payload.text.includes("at most zero additional failed certifications"));
      } else {
        assert.equal(payload.citation_roles.selection, payload.url);
        assert(payload.citation_roles.observations.endsWith("#fixed-checkpoint-depth-measurement"));
        assert.equal(payload.fixed_checkpoint.rows.length, 6);
        assert.equal(payload.compact_citation, payload.url.split("/products/")[0] +
          "/agent/passages/products/evidence-registry/dory-serving-depth/anchors/eligible-depth-policy.json");
        assert.deepEqual(payload.fixed_checkpoint.worked_lookup_screen.eligible_depths, [1, 2, 4]);
        assert.equal(payload.fixed_checkpoint.worked_lookup_screen.selected_depth, 1);
      }
    }
  } finally {
    await page.close();
  }
}

async function checkResearchFacets(context) {
  const page = await context.newPage();
  const registry = root + "products/evidence-registry/";
  try {
    await page.goto(root);
    await page.locator("#quarto-search button").first().click();
    const input = page.locator("input.aa-Input:visible").first();
    const scope = page.getByRole("combobox", { name: "Search scope" });
    const hits = page.locator("li.aa-Item a.search-result-link");
    await input.fill("scheduler");
    await hits.first().waitFor();
    assert.match(await hits.first().getAttribute("href"), /study-forward-transfer\.html/);
    await scope.selectOption("history");
    await page.waitForFunction(() => {
      const hits = Array.from(document.querySelectorAll("li.aa-Item a.search-result-link"));
      return hits.length && hits.every(hit => new URL(hit.href).pathname.endsWith("/F_changelog.html"));
    });
    await scope.selectOption("reading");
    await page.waitForFunction(() => {
      const hits = Array.from(document.querySelectorAll("li.aa-Item a.search-result-link"));
      return hits.length && hits.every(hit => !new URL(hit.href).pathname.endsWith("/F_changelog.html"));
    });
    await scope.selectOption("evidence");
    await input.fill("production operator minutes");
    const evidence = hits.filter({ hasText: /Verifier revision checks and measured work/ }).first();
    await evidence.waitFor();
    assert.match(await evidence.innerText(), /outside measurement|no active operator time was measured/i);

    const caseId = "evidence_case:receiver-availability--pair-064";
    const graph = registry + "knowledge-graph/?node=" + encodeURIComponent(caseId);
    await page.goto(graph);
    const record = page.locator("#record");
    const copy = record.getByRole("button", {name: "Copy citation"});
    await copy.waitFor();
    const citation = await copy.getAttribute("data-copy-citation");
    assert.match(citation, /#run-receiver-availability--case-pair-064\n/);
    assert.match(citation, /Evidence revision — [a-f0-9]{40}/);
    assert.match(citation, /\nScope — /);
    await copy.click();
    await record.getByText(/Citation copied|Citation selected for copying/).waitFor();
    await record.getByRole("link", {name: "Open in the book", exact: true}).click();
    const row = page.locator("#run-receiver-availability--case-pair-064");
    assert(await row.isVisible());
    await row.getByRole("link", {name: "Open in the graph", exact: true}).click();
    assert.equal(new URL(page.url()).searchParams.get("node"), caseId);

    await page.goto(registry + "research-comparisons.html#receiver-placement");
    const comparison = page.locator("#receiver-placement");
    assert(await comparison.getByText(/48 of 288 paired cells.*each verified 80/).isVisible());
    const copies = await comparison.getByRole("button", {name: "Copy citation"})
      .evaluateAll(buttons => buttons.map(button => button.dataset.copyCitation));
    assert(copies.includes(citation));

    const graphRoute = registry + "knowledge-graph/?node=";
    for (const [id, fragment] of [
      ["evidence_case:paired-release-observers--click-exact-down-separate", "run-paired-release-observers--case-click-exact-down-separate"],
      ["evidence_passage:circle_public_consumer_gate_promotion_overclaim_rejected", "circle_public_consumer_gate_promotion_overclaim_rejected"],
    ]) {
      await page.goto(graphRoute + encodeURIComponent(id));
      await copy.waitFor();
      const text = await copy.getAttribute("data-copy-citation");
      assert(text.includes("#" + fragment + "\n") && /\nScope — .+/.test(text));
      await copy.click();
      await record.getByText(/Citation copied|Citation selected for copying/).waitFor();
      await record.getByRole("link", {name: "Open in the book", exact: true}).click();
      await page.locator('[id="' + fragment + '"]').waitFor({state: "visible"});
    }
    await page.goto(graphRoute + encodeURIComponent("evidence_passage:atlas-original-proceed-decision"));
    await record.getByText(/0\.052142/).waitFor();
    await record.getByRole("link", {name: "Answerability Atlas baseline correction at budget 128", exact: true}).click();
    assert.equal(new URL(page.url()).searchParams.get("node"), "evidence_passage:atlas-corrected-decision");
    await record.getByRole("link", {name: "Answerability Atlas original proceed decision (superseded)", exact: true}).waitFor();
    await record.getByRole("link", {name: "Corrected comparator pool and Table 5"}).click();
    const atlas = page.locator("#completing-the-comparator-pool");
    await atlas.waitFor({state: "visible"});
    assert.match(await atlas.innerText(), /0\.035299/);
    const proof = "proof_target:lean:circle_contracts.public_consumer_gate.fixture_bridge";
    await page.goto(graphRoute + encodeURIComponent(proof));
    await record.getByRole("link", {name: "Open in the book", exact: true}).click();
    const proofBoundary = page.locator('[id="proof-circle-calculus-and-proof-carrying-ai-contracts.mechanism.003"]');
    assert.match(await proofBoundary.innerText(), /finite/);
    await proofBoundary.getByRole("link", {name: "Open the formal target in the graph"}).click();
    assert.equal(new URL(page.url()).searchParams.get("node"), proof);
    await page.goto(graphRoute + encodeURIComponent("study:verifier-rollout"));
    await record.getByRole("link", {name: "Verifier revision checks and measured work", exact: true}).click();
    await record.getByRole("heading", {name: "Outside measurement", exact: true}).waitFor();
    assert.match(await record.innerText(), /Outside measurement.*operator time/s);
    await record.getByRole("link", {name: "Open in the book", exact: true}).click();
    assert.equal(new URL(page.url()).hash, "#verifier-measurement-boundary");
    assert.match(await page.locator("#verifier-measurement-boundary").locator("..").innerText(), /Labor decision/);
  } finally {
    await page.close();
  }
}

async function checkEquationScroll(page, selector) {
  const equations = page.locator(selector);
  const index = await equations.evaluateAll(elements =>
    elements.findIndex(el => el.scrollWidth - el.clientWidth > 40));
  assert(index >= 0, `expected a wide equation for ${selector}`);
  const equation = equations.nth(index);
  await equation.focus();
  assert(await equation.evaluate(el => document.activeElement === el));
  await equation.press("ArrowRight");
  await page.waitForFunction(el => el.scrollLeft > 0, await equation.elementHandle(), { timeout: 5000 });
  const reachesBothEnds = await equation.evaluate(el => {
    const math = el.querySelector("mjx-math");
    el.scrollLeft = 0;
    const start = math.getBoundingClientRect().left >= el.getBoundingClientRect().left - 1;
    el.scrollLeft = el.scrollWidth;
    return start && math.getBoundingClientRect().right <= el.getBoundingClientRect().right + 1;
  });
  assert(reachesBothEnds, `equation clipped for ${selector}`);
}

async function addRenderedMathFixture(page) {
  // Reproduce the CHTML output structure without fetching third-party assets
  // during candidate validation. The live pass waits for MathJax itself.
  await page.evaluate(() => {
    for (const kind of ["inline", "display"]) {
      const paragraph = document.createElement("p");
      const wrapper = document.createElement("span");
      wrapper.className = "math " + kind;
      const container = document.createElement("mjx-container");
      container.className = "MathJax";
      container.setAttribute("jax", "CHTML");
      container.tabIndex = 0;
      if (kind === "display") container.setAttribute("display", "true");
      const math = document.createElement("mjx-math");
      math.style.cssText = "display:inline-block; inline-size:48em";
      math.textContent = "Equation";
      container.append(math);
      wrapper.append(container);
      paragraph.append(wrapper);
      document.querySelector("main.content").prepend(paragraph);
    }
  });
}

async function checkKnowledgeGraph(context, root) {
  const page = await context.newPage();
  const requests = [];
  const errors = [];
  page.on("request", request => requests.push(new URL(request.url()).pathname));
  page.on("pageerror", error => errors.push(error.message));
  try {
    const route = root + "products/evidence-registry/knowledge-graph/";
    await page.setViewportSize({ width: 390, height: 820 });
    await page.goto(route);
    await page.getByRole("heading", { name: "Receipt", exact: true }).waitFor();
    assert(await page.getByRole("heading", { name: "Evidence limit", exact: true }).isVisible());
    await page.getByRole("combobox", { name: "Record type" }).selectOption("source");
    await page.getByRole("searchbox", { name: "Search the graph" }).fill("e-means");
    await page.getByRole("button", { name: "Search", exact: true }).click();
    await page.locator("#results a").first().click();
    await page.getByRole("heading", { name: /^e-means: outperforming k-means/i }).waitFor();
    assert(await page.getByText("Assigned chapters (2)", { exact: true }).isVisible());
    await page.getByRole("searchbox", { name: "Search the graph" }).fill("source:answerability_atlas_synthesis");
    await page.getByRole("button", { name: "Search", exact: true }).click();
    await page.locator("#results a").first().click();
    await page.getByRole("heading", { name: /^What an Answerability Atlas Can and Cannot Do/i }).waitFor();
    assert.equal(await page.getByRole("link", { name: "Open in the book" }).getAttribute("href"),
      root + "papers/answerability_atlas_synthesis.html");
    await page.getByRole("link", { name: "Verifier rollout", exact: true }).click();
    await page.getByRole("heading", { name: "Which scope earns a verifier rollout?" }).waitFor();
    assert.equal(await page.getByText("Study runs (4)", { exact: true }).count(), 1);
    await page.reload();
    await page.getByRole("heading", { name: "Which scope earns a verifier rollout?" }).waitFor();
    const tasks = JSON.parse(fs.readFileSync(path.join(__dirname, "../experiments/knowledge_graph_navigation/retrieval_tasks.json")));
    for (const task of tasks) {
      await page.getByRole("combobox", { name: "Record type" }).selectOption(task.kind);
      await page.getByRole("searchbox", { name: "Search the graph" }).fill(task.query);
      await page.getByRole("button", { name: "Search", exact: true }).click();
      const hits = await page.locator("#results a").evaluateAll(links => links.slice(0, 3).map(link => link.dataset.node));
      assert(hits.includes(task.target), `graph search missed ${task.query}`);
    }

    await page.goto(route + "?node=reader_unit%3Aunit-09");
    await page.getByRole("link", { name: "Stable Capability Fields", exact: true }).click();
    await page.getByRole("heading", { name: "Stable Capability Fields", exact: true }).waitFor();
    const claims = page.locator("#record .relations > details > summary").filter({ hasText: /^Claims \(\d+\)$/ });
    const core = claims.locator("..").locator("li > a").first();
    assert.equal(await core.getAttribute("data-node"), "claim:stable-capability-fields.core");
    await core.click();
    await page.getByRole("link", { name: "Which scope earns a verifier rollout?", exact: true }).click();
    await page.getByRole("link", { name: "Absolute floor and equal memoization", exact: true }).click();
    await page.getByRole("heading", { name: "Evidence limit", exact: true }).waitFor();

    await page.goto(route + "?node=chapter%3Avirtual-context-abi");
    const sources = page.locator("#record .relations > details > summary").filter({ hasText: /^Source mappings \(\d+\)$/ });
    const group = sources.locator("..");
    await sources.waitFor();
    if (!(await group.evaluate(node => node.open))) await sources.click();
    assert.equal(await group.locator(":scope > ul > li > a[data-node='source:ext_emeans_2026']").count(), 0);
    await group.getByRole("button", { name: "Show more links" }).click();
    await group.getByText(/^Showing 20 of \d+$/).waitFor();
    await group.getByRole("searchbox", { name: "Filter source mappings" }).fill("source:ext_emeans_2026");
    await group.getByRole("button", { name: "Filter links" }).click();
    await group.locator("a[data-node='source:ext_emeans_2026']:visible").first().waitFor();
    await group.getByText("Passage review · reviewed", { exact: true }).first().waitFor();
    await group.getByRole("button", { name: "Clear" }).click();
    await group.getByText(/^Showing 20 of \d+$/).waitFor();

    // A graph edge can exist without a usable location. Check the rendered
    // controls independently from the archive, including the local note path.
    for (const [source, target] of [
      ["ext_ml_reproducibility_program_2021", null],
      ["relational_dimension_compiler", "papers/relational_dimension_compiler.html#"],
      ["ext_openai_prompt_caching_docs_2026", "appendices/H_external_sources.html#reading-ext_openai_prompt_caching_docs_2026"],
    ]) {
      await page.goto(route + "?node=" + encodeURIComponent("source:" + source));
      const summary = page.locator("#record .relations > details > summary").filter({ hasText: /^Chapter mappings \(/ });
      await summary.waitFor();
      const mappings = summary.locator("..");
      if (!(await mappings.evaluate(node => node.open))) await summary.press("Enter");
      if (target) {
        const passage = mappings.locator(`a[href*="${target}"]`).first();
        await passage.waitFor({ state: "visible" });
        assert((await passage.getAttribute("href")).startsWith(root + target));
      } else {
        const interval = new RegExp(source + "\\.md#L[0-9]+-L[0-9]+");
        const note = mappings.locator("details").filter({ hasText: interval }).first();
        await note.locator("summary").press("Enter");
        await note.getByText(interval).first().waitFor({ state: "visible" });
      }
    }

    await page.goto(route + "?node=source%3Aviea");
    async function openGroup(name) {
      const summary = page.locator("#record .relations > details > summary").filter({hasText:name});
      await summary.waitFor();
      const panel = summary.locator("..");
      if (!(await panel.evaluate(node => node.open))) await summary.press("Enter");
      return panel;
    }
    const original = await openGroup(/^Original chapter targets \(4\)$/);
    await original.locator('a[data-node="historical_chapter:07"]').click();
    await page.getByRole("heading", {name:"Original chapter 07 · Virtual Context Memory"}).waitFor();
    const archive = page.getByRole("link", {name:"Read the original chapter"});
    assert.match(await archive.getAttribute("href"), /\/blob\/[a-f0-9]{40}\/chapters\/07_virtual_context_memory\.qmd$/);
    const today = await openGroup(/^Where to read today/);
    await today.locator('a[data-node="chapter:virtual-context-abi"]').click();
    await page.getByRole("heading", {name:/The Virtual Context ABI/}).first().waitFor();

    await page.goto(route+"?node=claim%3Afailure-modes-of-ungoverned-intelligence.failure_mode.002");
    const measured = await openGroup(/^Local model results/);
    assert.equal(await measured.locator('a[data-node="local_experiment:review-memory"]').count(), 1);
    const exercise = await openGroup(/^Worked exercises/);
    assert.match(await exercise.getByRole("link", {name:"Try the exercise"}).getAttribute("href"),
      /chapters\/durable-semantic-memory-and-knowledge-lattices\.html#review-memory$/);
    await exercise.getByText(/No change to claim support/).waitFor();
    const related = await openGroup(/^Readings for earlier dependencies/);
    await related.getByText("memory-engineering-vcm.core", {exact:true}).waitFor();
    await related.getByText(/original claim ID has no exact match/).waitFor();
    assert.equal(await related.locator('a[data-node="claim:virtual-context-abi.core"]').count(),1);

    await page.goto(route+"?node=claim_record%3Aclaim_atom_registry%3Ainter-stack-protocols-identity-and-economic-exchange.core");
    const duties = await openGroup(/^Readings for earlier dependencies \(3\)$/);
    assert.equal(await duties.getByText("human-collaboration-and-dispute-resolution", {exact:true}).count(),2);
    await duties.getByText("privacy-rights-and-legal-constraints", {exact:true}).waitFor();
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    assert(requests.some(pathname => /\/nodes\/[0-9a-f]{2}\.json$/.test(pathname)));
    assert(requests.some(pathname => /\/relationships\/\d+\.json$/.test(pathname)));
    assert(!requests.some(pathname => pathname.endsWith("/graph.json.gz")), "lookup downloaded the complete graph");
    assert.deepEqual(errors, []);
    console.log("Knowledge graph search, evidence trail, full relationships, reviewed references, and shareable links passed.");
  } finally {
    await page.close();
  }
}

async function checkStudyCases(context) {
  const page = await context.newPage({ viewport: { width: 390, height: 820 } });
  try {
    const url = root + "products/evidence-registry/study-forward-transfer.html";
    await page.goto(url);
    const run = page.locator("#run-transfer-factorial");
    const drawer = run.locator("details[data-study-cases]");
    assert.equal(await drawer.evaluate(el => el.open), false);
    await drawer.locator("summary").click();
    const filter = drawer.getByLabel("Filter paired cases");
    await filter.selectOption("exhausted");
    const rows = drawer.locator("tbody tr:visible");
    assert(await rows.count() > 0 && await rows.count() < 256);
    assert(await rows.evaluateAll(values => values.every(el => el.hasAttribute("data-exhausted"))));
    await filter.selectOption("adverse");
    assert(await rows.count() > 0 && await rows.evaluateAll(values => values.every(el => el.hasAttribute("data-adverse"))));
    const target = await drawer.locator("tbody tr:not([data-adverse])").first().getAttribute("id");
    await page.evaluate(id => { location.hash = id; }, target);
    await page.locator(`#${target}`).waitFor({ state: "visible" });
    assert.equal(await filter.inputValue(), "all");
    await page.reload();
    await page.locator(`#${target}`).waitFor({ state: "visible" });
  } finally {
    await page.close();
  }
}

async function checkHomeFigures(page, javaScriptEnabled) {
  for (const id of ["architecture-at-a-glance", "dependency-spine", "chapter-roles"]) {
    const figure = page.locator(`#${id} .cell-output-display figure`);
    assert(await figure.locator("figcaption").isVisible(), id);
    if (!javaScriptEnabled) {
      assert(!await figure.locator("pre.mermaid").isVisible(), id + " exposes diagram code");
      continue;
    }
    // Wait for the shared ID rewrite. A reference can work before it runs and break afterward.
    const chart = figure.locator("svg[data-asi-ids-namespaced]");
    await chart.waitFor({ state: "visible" });
    const state = await chart.evaluate(svg => {
      const region = svg.closest(".cell-output-display");
      const resolves = attribute => {
        const ids = (svg.getAttribute(attribute) || "").trim().split(/\s+/);
        return ids.every(id => {
          const node = document.getElementById(id);
          return node && svg.contains(node) && node.textContent.trim().length > 0;
        });
      };
      return { name: resolves("aria-labelledby"), description: resolves("aria-describedby"),
        fits: region.scrollWidth <= region.clientWidth + 1 };
    });
    assert.deepEqual(state, { name: true, description: true, fits: true }, id);
  }
}

async function checkResearchStarts(browser) {
  const cases = [
    ["Diagnose a model failure", "teacher-scale", "See what happened", /97.3%/],
    ["Evaluate a paper", "reader-citation-veto", "Work out the price", /prevents 20 failures/],
    ["Decide whether to ship an AI change", "the-change-that-worked", "Check the recovery", /Pause the second rollout/],
  ];
  for (const javaScriptEnabled of [false, true]) {
    const context = await browser.newContext({ javaScriptEnabled });
    try {
      await serveCandidate(context);
      const page = await context.newPage();
      for (const [width, height] of [[320, 640], [390, 844]]) {
        await page.setViewportSize({ width, height });
        for (const url of [root, root + "reader/"]) {
          assert((await page.goto(url)).ok());
          if (url === root) await checkHomeFigures(page, javaScriptEnabled);
          const first = page.getByRole("link", {name:"Try the puzzle", exact:true});
          for (const [label, hash] of [["Try the puzzle", "#train-puzzle"], ["Run the experiment", "#run-booking"],
                                      ["Inspect the evidence", "#booking-result"]]) {
            const link = page.getByRole("link", {name:label, exact:true});
            assert((await link.getAttribute("href")).endsWith("first-lesson.html" + hash));
          }
          const rect = await first.boundingBox();
          assert(rect && rect.y >= 0 && rect.y + rect.height <= height, JSON.stringify({ url, width, rect }));
          await first.press("Enter");
          await page.waitForURL(target => target.hash === "#train-puzzle");
          const puzzle = page.locator("#train-puzzle");
          assert.match(await puzzle.innerText(), /Change one number/);
          const check = puzzle.locator("summary").first();
          if (!await check.evaluate(el => el.parentElement.open)) await check.press("Enter");
          assert.match(await puzzle.innerText(), /Rename 42 to 8/);
          assert((await page.goto(url)).ok());
          if (url === root) {
            const permission = page.locator("#the-asi-stack details summary").first();
            await permission.press("Enter");
            assert(await page.getByText("Hold the pair.", {exact: true}).isVisible());
            await permission.press("Enter");
          }
          const start = page.locator("#research-start");
          assert.deepEqual(await start.getByRole("link").allTextContents(), cases.map(([label]) => label));
          for (const [label, anchor] of cases) {
            const link = start.getByRole("link", { name: label, exact: true });
            // Fractional CSS pixels at the bottom edge may round to a visible pixel.
            // Center the scrolled link before checking the whole target.
            await link.evaluate(node => node.scrollIntoView({block: "center", behavior: "instant"}));
            const box = await link.boundingBox();
            assert(box && box.x >= 0 && box.y >= 0 && box.x + box.width <= width + 1 &&
              box.y + box.height <= height, JSON.stringify({ url, width, javaScriptEnabled, label, box }));
            assert((await link.getAttribute("href")).endsWith("#" + anchor));
          }
        }
      }
      for (const mode of javaScriptEnabled ? ["human", "ai"] : ["ai"]) {
        const chapter = "chapters/executable-specifications-and-lean-proof-envelope.html";
        assert((await page.goto(root + chapter + "?view=" + mode + "#two-desks")).ok());
        const test = page.locator("main #two-desks");
        await test.waitFor();
        assert(await test.locator("a[href$='practice.zip']").isVisible());
        assert.equal(await test.locator("xpath=ancestor::*[contains(@class, 'asi-reader-overlay-original')]").count(), 0);
        assert(await page.locator("main #common-response .math.display").count() >= 1);
      }
      await page.emulateMedia({ forcedColors: "active" });
      await page.setViewportSize({ width: 320, height: 640 });
      assert((await page.goto(root + "appendices/B_glossary.html")).ok());
      const invoice = page.getByRole("region", { name: "Six decisions about one invoice" });
      await invoice.focus();
      assert(await invoice.evaluate(node => node === document.activeElement));
      assert.equal(await invoice.locator("tbody tr").count(), 6);
      await invoice.press("ArrowRight");
      // Poll from the test runner so this check also works without page scripts.
      const deadline = Date.now() + 5000;
      while (Date.now() < deadline && !await invoice.evaluate(node => node.scrollLeft > 0)) {
        await new Promise(resolve => setTimeout(resolve, 50));
      }
      assert(await invoice.evaluate(node => node.scrollLeft > 0), "Invoice table did not scroll");
      const example = page.locator("#invoice-decisions a[href$='#concept-qualification']");
      await example.press("Enter");
      await page.waitForURL(url => url.hash === "#concept-qualification");
      assert(await page.locator("#concept-qualification").isVisible());
      await page.goBack();
      await invoice.waitFor({ state: "visible" });
      for (const [label, anchor, prompt, answer] of cases) {
        await page.goto(root + "reader/");
        const link = page.locator("#research-start").getByRole("link", { name: label });
        await link.focus();
        await link.press("Enter");
        await page.waitForURL(url => url.hash === "#" + anchor);
        const section = page.locator("#" + anchor);
        const summary = section.locator("summary").filter({ hasText: prompt });
        const verdict = section.locator("details p").filter({ hasText: answer }).first();
        assert.equal(await verdict.count(), 1);
        assert(!await verdict.isVisible(), label);
        await summary.focus();
        assert(await summary.evaluate(node => node === document.activeElement));
        await summary.press("Enter");
        await verdict.waitFor({ state: "visible" });
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), anchor);
        await page.goBack();
        await page.locator("#research-start").waitFor();
      }
    } finally {
      await context.close();
    }
  }
}

async function checkEditorialRoutes(context) {
  const page = await context.newPage();
  try {
    await page.setViewportSize({ width: 390, height: 820 });
    await page.goto(root);
    const entry = page.locator("#book-start");
    const labels = ["Read the argument", "Inspect the experiment", "Mine this for your project"];
    const primaryLinks = entry.locator(".book-route strong a");
    assert.deepEqual(await primaryLinks.allTextContents(), labels);
    const disclosure = page.locator("#the-asi-stack details").first();
    assert.equal(await disclosure.getAttribute("open"), null);
    await disclosure.locator("summary").press("Enter");
    const intro = await disclosure.innerText();
    assert.match(intro, /grant covers one/);
    assert.match(intro, /four local paths/);
    const routes = await primaryLinks.evaluateAll(links => links.map(link => link.href));
    for (const href of routes) {
      const response = await page.goto(href);
      assert(response.ok(), href);
    }

    const trace = [
      ["system-boundaries-and-authority", "authority"],
      ["intent-to-execution-contracts", "command"],
      ["runtime-adapters-tool-permissions-and-human-approval", "runtime"],
      ["governed-operations-incident-command-and-graceful-degradation", "recovery"],
    ];
    for (const [chapter, step] of trace) {
      await page.goto(root + `chapters/${chapter}.html#grant-to-effect-${step}`);
      assert(await page.locator(`#grant-to-effect-${step}`).isVisible(), step);
    }

    const registry = root + "products/evidence-registry/";
    const claim = "circle-calculus-and-proof-carrying-ai-contracts.mechanism.003";
    await page.goto(registry + "knowledge-graph/?node=" + encodeURIComponent("claim:" + claim));
    const citation = page.locator("#record").getByRole("link", { name: "Open in the book", exact: true });
    await citation.click();
    const span = page.locator(`[id="${claim}"]`);
    assert(await span.isVisible());
    assert.match(await span.innerText(), /one pinned Circle/i);
    const result = await span.getByRole("link", { name: "Exact result" }).evaluate(link => link.href);
    assert((await page.goto(result)).ok(), result);
  } finally {
    await page.close();
  }
}

async function checkFirstLesson(context) {
  const page = await context.newPage();
  const requests = [];
  page.on("request", request => requests.push(request.url()));
  try {
    await page.goto(root);
    assert(!requests.some(url => url.includes("/assets/condensed/")));
    await page.getByRole("link", {name: "Read the argument", exact: true}).click();
    await page.waitForURL(url => url.pathname.endsWith("/reader/first-lesson.html") && url.hash === "#first-sitting");
    const exercise = page.locator("#first-sitting");
    assert.equal(await exercise.locator("details").getAttribute("open"), null);
    await exercise.locator("summary").press("Enter");
    assert(await exercise.getByText(/Hold the two-file patch/).isVisible());
    await page.goto(root + "reader/first-lesson.html#release-placement");
    const edition = page.getByRole("link", {name: "AI / researcher", exact: true});
    await page.waitForFunction(() => document.querySelector("[data-asi-research-edition]").hash === "#compare-your-release-trace");
    await edition.click();
    await page.waitForURL(url => url.hash === "#compare-your-release-trace");
    await page.locator("#compare-your-release-trace").getByRole("link", {name:"Try the Reader exercise"}).click();
    await page.waitForURL(url => url.hash === "#release-placement");

    const technical = "chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.html";
    await page.goto(root + technical + "?view=ai#shared-depth-choices");
    const reader = page.locator("[data-asi-reader-edition]");
    await page.waitForFunction(() => document.querySelector("[data-asi-reader-edition]").hash === "#choose-loop-depth");
    await reader.click();
    await page.waitForURL(url => url.hash === "#choose-loop-depth");
    await page.waitForFunction(() => document.querySelector("[data-asi-research-edition]").hash === "#shared-depth-choices");

    await page.goto(root);
    await page.locator("#quarto-search button").first().click();
    const input = page.locator("input.aa-Input:visible").first();
    const before = requests.length;
    await input.fill("SciFact claim 83");
    const result = page.locator("li.aa-Item a.search-result-link").first();
    await result.waitFor();
    assert.match(await result.getAttribute("href"), /#run-fresh-citation-retrieval--case-83$/);
    assert(requests.slice(before).some(url => url.includes("/case-lookup/")));
    assert(!requests.slice(before).some(url => new URL(url).pathname.endsWith("/search.json")));
  } finally {
    await page.close();
  }
}

async function assertReaderFocus(page, selector) {
  const result = await page.evaluate(selector => {
    const link = document.activeElement;
    if (!link.matches(selector)) return link.outerHTML.slice(0, 110);
    // A wrapped link's bounding box includes the gap between its lines.
    const lines = [...link.getClientRects()].filter(r => r.width && r.height);
    if (!lines.length) return "empty focus target";
    for (const rect of lines) {
      const top = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
      if (!top || !link.contains(top)) return "line " + JSON.stringify(rect) + " behind " + top?.outerHTML.slice(0, 100);
    }
    return "";
  }, selector);
  assert(!result, page.url() + " expected focus on " + selector + ", got " + result);
}

async function checkSharedCourseDecision(page) {
  const training = "training/experimental-training-science.html#ticket-choice";
  const inference = "inference/experimental-inference.html#journey-capstone";
  assert((await page.goto(root + training)).ok());
  await page.locator('#ticket-choice a[href$="#journey-capstone"]').press("Enter");
  await page.waitForURL(root + inference);
  const caseStudy = page.locator("#journey-capstone");
  const answer = caseStudy.locator("details").first();
  assert.equal(await answer.getAttribute("open"), null);
  await answer.locator("summary").press("Enter");
  assert(await answer.locator("table").isVisible());
  const rows = await answer.locator("tbody tr").allTextContents();
  assert.equal(rows.length, 3);
  assert.match(rows[0], /Arithmetic\s+27\s+27/);
  assert.match(rows[2], /Tickets only\s+27\s+8/);
  const overflow = await page.evaluate(() =>
    document.documentElement.scrollWidth - document.documentElement.clientWidth);
  assert(overflow <= 2, "Ticket choices overflow the page");
  await caseStudy.locator('a[href$="#ticket-choice"]').press("Enter");
  await page.waitForURL(root + training);
}

async function checkCurrentUnits(browser) {
  const map = JSON.parse(fs.readFileSync(path.join(site, "reader/route-map.json")));
  const units = [...new Set(map.routes.map(row => row.reader_path))].sort();
  assert.equal(units.length, 26);
  for (const [width, javaScriptEnabled] of [[320, false], [390, true], [1280, true]]) {
    const context = await browser.newContext({
      javaScriptEnabled, viewport: {width, height: 810}, forcedColors: "active", reducedMotion: "reduce",
    });
    await serveCandidate(context);
    try {
      const page = await context.newPage();
      await checkSharedCourseDecision(page);
      for (const [i, unit] of units.entries()) {
        const url = root + "reader/" + unit;
        assert((await page.goto(url)).ok(), url);
        await page.keyboard.press("Tab");
        await assertReaderFocus(page, ".asi-reader-skip");
        await page.keyboard.press("Enter");
        assert(await page.locator("main").evaluate(node => node === document.activeElement), unit);
        await page.keyboard.press("Tab");
        await assertReaderFocus(page, "[data-asi-research-edition]");
        if (!javaScriptEnabled) {
          await page.keyboard.press("Tab");
          await assertReaderFocus(page, ".asi-edition-switch a[href='../index.html']");
        }

        // Check the actual disclosure order and whether the sticky heading covers focus.
        const status = page.locator("details.research-status");
        assert.equal(await page.locator("main :is(#source-crosswalk, #claim-ledger, #implementation-exercise)").count(), 0, unit);
        const summary = status.locator("summary");
        assert(!(await status.evaluate(node => node.open)), unit);
        await summary.focus();
        await page.keyboard.press("Space");
        assert(await status.evaluate(node => node.open), unit);
        await page.keyboard.press("Tab");
        await assertReaderFocus(page, ".research-status a[href]");
        await page.keyboard.press("Shift+Tab");
        await assertReaderFocus(page, ".research-status summary");
        await page.keyboard.press("Enter");
        assert(!(await status.evaluate(node => node.open)), unit);
        await page.keyboard.press("Tab");
        assert.equal(await status.locator("a:focus").count(), 0, unit);

        if (unit.includes("unit-26-")) {
          const next = page.locator("details").filter({has: page.getByText("Choose the next check", {exact:true})}).last();
          assert.equal(await next.getAttribute("open"), null);
          await next.locator("summary").first().press("Enter");
          assert(await next.getByText(/Keep the request identity/).isVisible());
        }
        const nav = page.locator(".page-navigation a.pagination-link");
        const expected = [i ? units[i - 1] : "quickstart.html", units[i + 1]].filter(Boolean);
        assert.deepEqual(await nav.evaluateAll(links => links.map(a => a.href)),
          expected.map(p => root + "reader/" + p), unit);
        await nav.first().focus();
        if (expected.length === 2) await page.keyboard.press("Tab");
        await assertReaderFocus(page, ".page-navigation a.pagination-link");
        await page.keyboard.press("Enter");
        await page.waitForURL(root + "reader/" + expected.at(-1));
      }
      if (width === 390) await checkReaderSearch(page, units[1]);
      if (width !== 1280) await checkChapterReflow(page, units, javaScriptEnabled);
      console.log("Reader skip, status, focus and chapter navigation", width, javaScriptEnabled, units.length);
    } finally {
      await context.close();
    }
  }
}

async function checkReaderSearch(page, unit) {
  await page.goto(root + "reader/" + unit);
  for (let i = 0; i < 4; i++) await page.keyboard.press("Tab");
  await assertReaderFocus(page, ".quarto-search-button");
  await page.keyboard.press("Enter");
  await page.locator("input.aa-Input:visible").first().waitFor();
  await assertReaderFocus(page, "input.aa-Input");
  await page.keyboard.type("MATH-500");
  const result = page.locator("li.aa-Item a.search-result-link").first();
  await result.waitFor();
  assert.match(await result.getAttribute("href"), /unit-19-[^#]+#choose-loop-depth$/);
  if (!await page.locator('li.aa-Item[aria-selected="true"]').count()) await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Enter");
  await page.waitForURL(url => url.hash === "#choose-loop-depth");
  await page.waitForFunction(() => document.querySelector("[data-asi-research-edition]")?.hash === "#shared-depth-choices");
  await page.locator("[data-asi-research-edition]").press("Enter");
  await page.waitForURL(url => url.hash === "#shared-depth-choices");
  await page.waitForFunction(() => document.querySelector("[data-asi-reader-edition]")?.hash === "#choose-loop-depth");
  await page.locator("[data-asi-reader-edition]").press("Enter");
  await page.waitForURL(url => url.pathname.includes("/reader/") && url.hash === "#choose-loop-depth");
  assert(await page.locator("#choose-loop-depth").isVisible());
}

async function checkChapterReflow(page, units, javaScriptEnabled) {
  const routes = [
    "reader/" + units[0], "reader/" + units[1], "reader/" + units[9],
    "chapters/the-efficient-asi-hypothesis.html?view=ai",
    "chapters/verification-bandwidth-and-context-adequacy.html?view=ai",
  ];
  for (const [width, scale] of [[390, 1], [320, 1], [320, 2]]) {
    await page.setViewportSize({width, height: 810});
    for (const route of routes) {
      assert((await page.goto(root + route)).ok(), route);
      const reader = route.startsWith("reader/");
      if (javaScriptEnabled && !reader) await page.locator(".asi-reading-mode").waitFor();
      const metrics = await page.evaluate(async scale => {
        const doc = document.documentElement;
        if (scale === 2) doc.style.setProperty("font-size", "200%", "important");
        document.querySelectorAll("main details").forEach(node => { node.open = true; });
        await document.fonts.ready;
        const visible = selector => [...document.querySelectorAll(selector)].filter(n => n.clientWidth);
        const trouble = [];
        const controls = visible(".asi-edition-switch a, .asi-reading-mode button, .asi-reading-mode a");
        const text = visible("main h1, main h2, main p, main summary, main figcaption").filter(n => n.clientHeight && !n.closest("svg, table, .asi-reader-diagram"));
        for (const n of [...text, ...controls]) {
          const box = n.getBoundingClientRect();
          if (box.left < -2 || box.right > doc.clientWidth + 2 || n.scrollWidth > n.clientWidth + 3) {
            trouble.push(n.outerHTML.slice(0, 85));
          }
        }
        // Page width alone misses labels that wrap one letter per line.
        const headers = visible("main table th").filter(n => n.textContent.trim().length > 7);
        for (const n of headers) {
          const css = getComputedStyle(n);
          const width = n.clientWidth - parseFloat(css.paddingLeft) - parseFloat(css.paddingRight);
          if (width < 4 * parseFloat(css.fontSize)) trouble.push(n.textContent.slice(0, 60));
        }
        return {overflow: doc.scrollWidth - doc.clientWidth, text: text.length, headings: headers.length,
          controls: controls.length, font: parseFloat(getComputedStyle(doc).fontSize), trouble: trouble.slice(0, 4)};
      }, scale);
      const where = route + " " + width + "px at " + scale + "× " + JSON.stringify(metrics);
      assert(metrics.text && metrics.overflow <= 2 && !metrics.trouble.length, where);
      if (scale === 2) assert(metrics.font >= 32, where);
      if (reader || javaScriptEnabled) assert(metrics.controls > 0, where);
      if (route === routes[0]) {
        const diagram = page.locator(".asi-reader-diagram").first();
        const description = await diagram.getAttribute("aria-describedby");
        assert(description && await page.locator("#" + description).isVisible(), where);
        if (javaScriptEnabled) await diagram.locator("svg").first().waitFor();
      } else {
        assert(metrics.headings > 0, where);
      }
      if (route === routes[1] && width === 320 && scale === 2) {
        const frame = page.getByRole("region", {name: "Hypothetical priced costs for three update routes"});
        await frame.focus();
        await assertReaderFocus(page, ".asi-reader-table");
        const remaining = () => frame.evaluate(el => el.scrollWidth - el.clientWidth - el.scrollLeft);
        assert(await remaining() > 0, where);
        // Consecutive keys can coalesce during smooth keyboard scrolling.
        const deadline = Date.now() + 10000;
        while (await remaining() > 1 && Date.now() < deadline) {
          await page.keyboard.press("ArrowRight", {delay: 40});
        }
        assert(await remaining() <= 1, where);
      }
    }
  }
  console.log("Chapter reflow and last cost column", javaScriptEnabled, routes.length);
}

async function checkEditionRecovery(browser) {
  const chapter = root + "chapters/the-efficient-asi-hypothesis.html";
  const unit = root + "reader/chapters/unit-02-the-efficient-asi-hypothesis.html";
  const pairs = JSON.parse(fs.readFileSync(path.join(site, "passage-editions.json"))).pairs;
  const context = await browser.newContext({viewport: {width: 390, height: 810}, reducedMotion: "reduce"});
  await serveCandidate(context);
  // Neither side should depend on a second request to choose the right passage.
  const requests = [];
  await context.route(/\/(route-map|passage-editions)\.json(?:\?|$)/, route => {
    requests.push(route.request().url());
    return route.fulfill({status: 404});
  });
  await context.addInitScript(() => {
    Object.defineProperty(window, "localStorage", {
      get() { throw new DOMException("Storage disabled", "SecurityError"); },
    });
  });
  try {
    const page = await context.newPage();
    const check = async (mode, hash) => {
      await page.waitForFunction(mode => document.documentElement.dataset.asiReadingMode === mode, mode);
      const url = new URL(page.url());
      assert.equal(url.searchParams.get("view"), mode);
      assert.equal(url.searchParams.get("case"), "revisit");
      assert.equal(url.hash, hash);
      const pressed = page.locator('[data-asi-reading-choice][aria-pressed="true"]');
      assert.equal(await pressed.getAttribute("data-asi-reading-choice"), mode);
      assert.equal(await page.locator("#source-crosswalk").isVisible(), mode === "ai");
      assert.equal(await page.locator("[data-asi-reader-edition]").getAttribute("href"), unit);
      assert(await page.locator(hash || "#core-claim").isVisible());
    };
    await page.goto(chapter + "?case=revisit&view=human#core-claim");
    await check("human", "#core-claim");
    await page.evaluate(() => { location.hash = "source-crosswalk"; });
    await check("ai", "#source-crosswalk");
    await page.goBack();
    await check("human", "#core-claim");
    await page.goForward();
    await check("ai", "#source-crosswalk");
    await page.locator('[data-asi-reading-choice="human"]').press("Enter");
    await check("human", "");
    await page.reload();
    await check("human", "");
    await page.goto(chapter + "?case=revisit&view=human#chapter-status");
    await check("ai", "#chapter-status");
    assert(await page.locator("details.chapter-record").evaluate(node => node.open));
    await page.goto(chapter + "?case=revisit&view=ai#human-reading-path");
    await check("human", "#human-reading-path");

    for (const {reader, technical} of pairs) {
      await page.goto(root + technical);
      const section = page.locator("#" + technical.split("#")[1]);
      assert(await section.isVisible(), technical);
      if (technical.startsWith("chapters/")) {
        assert.equal(await page.locator("[data-asi-reader-edition]").getAttribute("href"), root + reader, technical);
      } else {
        assert(await section.evaluate((n, url) => [...n.querySelectorAll("a")].some(a => a.href === url), root + reader), technical);
      }
      await page.goto(root + reader);
      assert(await page.locator("#" + reader.split("#")[1]).isVisible(), reader);
      const reverse = page.locator("[data-asi-research-edition]");
      assert.equal(await reverse.getAttribute("href"), root + technical, reader);
    }
    assert.deepEqual(requests, []);
    console.log("History, storage disabled and paired passages", pairs.length);
  } finally {
    await context.close();
  }

  const plain = await browser.newContext({javaScriptEnabled: false, viewport: {width: 320, height: 810}});
  await serveCandidate(plain);
  try {
    const page = await plain.newPage();
    await page.goto(chapter + "?view=human#source-crosswalk");
    assert(await page.locator("#source-crosswalk").isVisible());
    const note = page.locator("#edition-link");
    assert.match(await note.innerText(), /full technical chapter.*evidence limits/);
    await note.locator("a").press("Enter");
    await page.waitForURL(unit);
    await page.locator(".research-status summary").press("Enter");
    assert(await page.locator(".research-status").getByText(/Current boundary/).first().isVisible());
  } finally {
    await plain.close();
  }
}

async function checkReaderAccess(context) {
  const page = await context.newPage();
  const registry = root + "products/evidence-registry/";
  try {
    await page.goto(root);
    await page.getByRole("link", {name:"Choose a short decision", exact:true}).click();
    await page.waitForURL(url => url.pathname.endsWith("/reader/quickstart.html") && url.hash === "#short-decisions");
    for (const id of ["guided-change", "guided-observation", "guided-replacement"]) {
      await page.locator("#" + id).waitFor({state:"visible"});
    }
    await page.goto(registry + "reader-skill.html");
    const skill = await page.getByRole("link", {name:"Plain Markdown instructions"}).evaluate(link =>
      fetch(link.href).then(response => response.text()));
    assert.match(skill, /name: asi-stack-reader/);
    const zip = await page.getByRole("link", {name:"Download the reader skill"}).evaluate(link =>
      fetch(link.href).then(response => response.arrayBuffer()).then(buffer => Array.from(new Uint8Array(buffer, 0, 4))));
    assert.deepEqual(zip, [80, 75, 3, 4]);
    await page.getByRole("link", {name:"Check a saved citation"}).click();
    const expected = [
      ["study:crossed-receiver", "Follow-up under different or additional conditions"],
      ["evidence_passage:atlas-original-proceed-decision", "Correction already recorded at the saved revision"],
      ["evidence_passage:emeans-retrieval-rebuild", "Editorial or navigation change"],
      ["evidence_passage:cram-replacement-decision", "Record absent from saved revision"],
    ];
    for (const [record, title] of expected) {
      await page.getByLabel("Record ID").fill(record);
      await page.getByRole("button", {name:"Compare revisions"}).click();
      await page.locator("#history-output h2").filter({hasText:title}).waitFor();
      assert.equal(new URL(page.url()).searchParams.get("record"), record);
    }
    await page.getByLabel("Record ID").fill("evidence_passage:emeans-retrieval-rebuild");
    await page.getByLabel("What changed in your intended use?").selectOption("consumer");
    await page.getByRole("button", {name:"Compare revisions"}).press("Enter");
    await page.getByRole("heading", {name:"Hold this inference"}).waitFor();
    assert.match(await page.locator("#history-output").innerText(), /Consumer or decision changed/);
    assert.equal(new URL(page.url()).searchParams.has("setting"), false);
    await page.getByLabel("What changed in your intended use?").selectOption("");
    await page.getByRole("button", {name:"Compare revisions"}).press("Enter");
    await page.getByRole("heading", {name:"Keep the recorded scope"}).waitFor();
  } finally {
    await page.close();
  }
}

async function checkReplayDownload(archive, filename) {
  const payload = await archive.evaluate(async link => {
    const data = await (await fetch(link.href)).arrayBuffer();
    const hash = await crypto.subtle.digest("SHA-256", data);
    return Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2, "0")).join("");
  });
  const local = fs.readFileSync(path.resolve(__dirname, "../experiments", filename));
  assert.equal(payload, require("node:crypto").createHash("sha256").update(local).digest("hex"));
}

// Enumerate actual actions in each possible world, intersect by observed reply.
// The exercise itself uses a closed-form decision rule.
async function checkDispatch(context) {
  const page = await context.newPage();
  try {
    await page.setViewportSize({width:320, height:720});
    const response = await page.goto(root + "experiments/intelligence_development/dispatch.html");
    assert(response.ok());
    await page.getByLabel("Portal copy").press("ArrowRight");
    assert.equal(await page.locator("#verdict").innerText(), "One seat is enough");
    await page.getByRole("button", {name:"Reset"}).press("Enter");
    await page.waitForFunction(() => document.querySelector("#board").dataset.open === "no");
    const options = await page.evaluate(() => {
      const form = document.querySelector("form");
      const results = [];
      for (const source of ["copy", "clerk"])
        for (const grant of ["dispatch", "none"])
          for (const spare of ["no", "yes"])
            for (let lag = 0; lag <= 6; lag++) {
              const inputs = { source, grant, spare, lag };
              for (const [name, value] of Object.entries(inputs)) form.elements.namedItem(name).value = value;
              form.dispatchEvent(new Event("input", {bubbles:true}));
              results.push({...inputs, actual:document.querySelector("#board").dataset.open,
                verdict:document.querySelector("#verdict").innerText,
                width:document.documentElement.scrollWidth});
            }
      return results;
    });
    assert.equal(options.length, 56);
    for (const {source, grant, spare, lag, actual, verdict, width} of options) {
      const groups = new Map();
      for (const priority of ["Leena","waiting"]) {
        const reply = source === "clerk" ? priority : "no upload";
        const actions = [
          {name:priority, granted:grant === "dispatch", finish:55+lag+1},
          {name:"standby", granted:spare === "yes", finish:56},
        ].filter(a => a.granted && a.finish <= 60).map(a => a.name);
        const previous = groups.get(reply) ?? actions;
        groups.set(reply, previous.filter(a => actions.includes(a)));
      }
      const choices = [...groups.values()];
      const possible = choices.every(actions => actions.length > 0);
      const oneSeat = choices.every(actions => actions.some(a => a !== "standby"));
      assert.equal(actual, possible ? "yes" : "no");
      assert.equal(verdict, oneSeat ? "One seat is enough" :
        possible ? "Both rides can be confirmed" : "No guaranteed confirmation");
      assert(width <= 320, "Dispatch exercise overflows a phone screen");
    }
  } finally {
    await page.close();
  }
}

async function checkCapacityExplorer(context) {
  const page = await context.newPage();
  try {
    await page.setViewportSize({width:320, height:720});
    assert((await page.goto(root + "experiments/review_capacity/explore.html")).ok());
    const form = page.locator("form");
    assert(await form.isVisible());
    assert.equal(await form.locator("select").count(), 8);
    await page.getByLabel("Offers per shift").selectOption("4");
    assert.match(await page.locator("output").innerText(), /Direction unresolved/);
    const routed = page.locator("tbody tr").nth(2);
    assert.match(await routed.innerText(), /1\.801/);
    await page.getByLabel("Review slots").selectOption("8");
    assert.match(await routed.innerText(), /3\.504/);
    await page.getByRole("button", {name:"Restore starting case"}).press("Enter");
    await page.waitForFunction(() => document.querySelector("output").textContent.includes("2.477"));
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    const states = await page.evaluate(() => {
      const controls = Array.from(document.querySelectorAll("select"));
      const rows = document.querySelectorAll("tbody tr");
      const labels = new Set();
      for (let i=0; i<256; i++) {
        controls.forEach((node, j) => node.selectedIndex = (i >> j) & 1);
        controls[0].dispatchEvent(new Event("change", {bubbles:true}));
        const text = document.getElementById("finding").textContent;
        if (text.includes("NaN") || rows.length !== 5 ||
            Array.from(document.querySelectorAll("td")).some(node => !Number.isFinite(Number(node.textContent)))) {
          throw Error("Bad capacity cell " + i);
        }
        labels.add(controls.map(node => node.value).join("-"));
      }
      return labels.size;
    });
    assert.equal(states, 256);
    console.log("Capacity explorer, 256 conditions and keyboard reset passed.");
  } finally {
    await page.close();
  }
}

async function checkStudyReplays(context) {
  const manifest = JSON.parse(fs.readFileSync(path.resolve(__dirname, "../products/research_studies.json")));
  const studies = manifest.studies.filter(study => study.download);
  assert(studies.length >= 4);
  const page = await context.newPage();
  try {
    for (const study of studies) {
      const run = manifest.runs.find(row => row.id === study.featured_run);
      const target = "products/evidence-registry/study-" + study.id + ".html";
      const anchor = "#run-" + run.id;
      await search(context, root, run.aliases[0],
        new RegExp(target.replace(".html", "\\.html") + "[^#]*" + anchor + "$"));
      assert((await page.goto(root + target + anchor)).ok());
      assert((await page.locator(anchor).innerText()).includes(run.result_sha256));
      const panel = page.locator("#inspect-comparison");
      await checkReplayDownload(panel.locator('a[href$=".zip"]'), study.download);
      await panel.getByText("Open the worked example").press("Enter");
      await page.waitForURL(root + study.worked_example);
      assert(await page.locator("#" + study.worked_example.split("#")[1]).isVisible());
      await page.goBack();
      assert(await panel.isVisible());
      await page.getByText("Return to the Evidence Registry", {exact:true}).first().press("Enter");
      await page.waitForURL(root + "products/evidence-registry/index.html");
    }
  } finally {
    await page.close();
  }
}

async function checkCompressionStudy(page) {
  await page.goto(root + "#review-experiments");
  await page.locator('#review-experiments a[href$="#compression-study"]').click();
  const study = page.locator("#compression-study");
  await study.waitFor();
  assert.equal(await study.locator("table tbody tr").count(), 4);
  await checkReplayDownload(study.locator('a[href$="compression.zip"]'), "compression/compression.zip");
  for (const id of ["compression-boundary", "compression-refresh", "compression-handoff"]) {
    await study.locator('a[href$="#' + id + '"]').click();
    const example = page.locator("#" + id);
    await example.waitFor();
    assert(await example.locator("table tbody tr").count() >= 2);
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 2));
    await example.locator('a[href$="#compression-study"]').click();
    await study.waitFor();
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 2));
  }
}

async function checkFourReviews(context) {
  const page = await context.newPage();
  try {
    const hub = "chapters/failure-modes-of-ungoverned-intelligence.html#four-reviews";
    for (const width of [390, 1280]) {
      await page.setViewportSize({width, height: 844});
      await page.goto(root + "#review-experiments");
      await page.locator('#review-experiments a[href$="#four-reviews"]').click();
      await page.locator("#four-reviews").waitFor();
      await checkReplayDownload(page.locator('#review-study a[href$="review-study.zip"]'),
        "review_study/review-study.zip");
      const download = page.locator('#four-reviews a[href$="four_failures.py"]');
      const resource = await download.evaluate(link => link.href);
      assert.equal(resource, root + "experiments/decision_lab/four_failures.py");
      const source = await page.evaluate(async url => (await fetch(url)).text(), resource);
      assert.equal(source, fs.readFileSync(path.resolve(__dirname, "../experiments/decision_lab/four_failures.py"), "utf8"));
      for (const anchor of ["review-memory", "review-intent", "review-learning", "review-cost"]) {
        await page.locator(`#four-reviews a[href$="#${anchor}"]`).click();
        const example = page.locator("#" + anchor);
        await example.waitFor();
        const measured = example.locator("#" + anchor + "-observed");
        await measured.waitFor();
        assert(await measured.locator("table tbody tr").count() >= 3);
        assert.equal(await measured.locator('a[href$="#review-study"]').count(), 1);
        assert(await example.evaluate(el => el.getBoundingClientRect().right <= innerWidth + 2),
          `Exercise ${anchor} extends outside the ${width}px viewport`);
        await example.locator('a[href$="#four-reviews"]').first().click();
        await page.locator("#four-reviews").waitFor();
        assert(page.url().includes(hub.split("#")[0]));
      }
      await checkCompressionStudy(page);
    }
    console.log("Four reviews, compression routes, return links and exact downloads passed on phone and desktop.");
  } finally {
    await page.close();
  }
}

async function checkLastShift(browser) {
  const chapter = root + "chapters/open-research-agenda-and-bibliography-plan.html";
  const reader = root + "reader/chapters/unit-26-integrated-reference-architecture-project-theseus-and-the-living-research-method.html";
  for (const [width, javaScriptEnabled] of [[390, true], [1280, true], [390, false]]) {
    const ctx = await browser.newContext({viewport:{width, height:850}, javaScriptEnabled, reducedMotion:"reduce"});
    await serveCandidate(ctx);
    try {
      let page = await ctx.newPage();
      page.setDefaultTimeout(8000);
      async function visible(anchor, mode, direct = true) {
        if (mode && javaScriptEnabled) {
          await page.waitForFunction(() => !!document.documentElement.dataset.asiReadingMode);
          assert.equal(await page.locator("html").getAttribute("data-asi-reading-mode"), mode, page.url());
        }
        const section = page.locator("main #" + anchor);
        assert.equal(await section.count(), 1);
        assert(await section.isVisible(), [width, mode, anchor, page.url()].join(" "));
        if (direct) {
          assert.equal(new URL(page.url()).hash, "#" + anchor);
          await page.waitForFunction(id => {
            const rect = document.getElementById(id).getBoundingClientRect();
            return rect.top < innerHeight && rect.bottom > 0;
          }, anchor);
        }
        return section;
      }
      if (javaScriptEnabled) {
        await page.goto(root + "chapters/living-book-methodology.html?view=ai");
        await page.locator('[data-asi-reading-choice="human"]').click();
        await page.locator('.page-navigation a[href*="open-research-agenda-and-bibliography-plan"]').first().click();
        await page.waitForURL(chapter + "*");
        await visible("last-shift", "human", false);
        await visible("four-labs", "human", false);
        await page.reload();
        await visible("last-shift", "human", false);
      }
      for (const mode of javaScriptEnabled ? ["human", "ai"] : ["human"]) {
        await page.goto(chapter + "?view=" + mode + "#last-shift");
        const task = await visible("last-shift", mode);
        const prompt = task.locator("details summary").first();
        if (!await prompt.evaluate(el => el.parentElement.open)) await prompt.press("Enter");
        const link = task.locator('details a[href$="#four-labs"]').first();
        await link.click();
        const labs = await visible("four-labs", mode);
        assert.equal(await labs.locator('a[href$=".zip"]').count(), 4);
        await page.goBack();
        await visible("last-shift", mode);
        await page.goForward();
        await visible("four-labs", mode);
        await page.reload();
        await visible("four-labs", mode);
        await page.goto("about:blank");
        await page.goto(chapter + "?view=" + mode + "#four-labs");
        await visible("four-labs", mode);
        assert.equal(await page.locator("main #source-crosswalk #last-shift").count(), 0);
      }
      await page.goto(reader + "#last-shift");
      const unit = await visible("last-shift");
      assert.match(await unit.innerText(), /A rider.s paper appeal/);
      const toTechnical = unit.locator('a[href$="open-research-agenda-and-bibliography-plan.html#last-shift"]');
      const popup = await toTechnical.getAttribute("target") === "_blank" ? ctx.waitForEvent("page") : null;
      await toTechnical.click();
      if (popup) page = await popup;
      await page.waitForURL(chapter + "*");
      await visible("last-shift");
      // Follow the decision table in the rendered book. A valid fragment
      // alone cannot tell us if a reader can see the way back.
      await page.goto(chapter + "?view=human#last-shift-kit");
      const shift = await visible("last-shift-kit", "human");
      const kit = shift.locator('a[href$="last_shift.zip"]');
      assert(await kit.isVisible());
      const zipPath = "experiments/last_shift/last_shift.zip";
      assert.equal(await kit.evaluate(el => el.href), root + zipPath);
      const decision = JSON.parse(fs.readFileSync(path.join(site, "agent/decisions/last_shift.json")));
      assert.equal(decision.source_commit, JSON.parse(fs.readFileSync(path.join(site, "agent-index.json"))).source_commit);
      assert.equal(decision.replay.sha256, require("node:crypto").createHash("sha256")
        .update(fs.readFileSync(path.join(site, zipPath))).digest("hex"));
      const destinations = await shift.locator("table a, a[href*='/training/'], a[href*='/inference/'], a[href*='/reader/']")
        .evaluateAll(links => links.map(el => el.href));
      assert.equal(new Set(destinations).size, 23);
      for (const url of destinations) {
        await page.goto(url);
        const anchor = new URL(url).hash.slice(1);
        const topic = await visible(anchor, undefined, false);
        const back = topic.locator('a[href$="open-research-agenda-and-bibliography-plan.html#last-shift-kit"]');
        assert.equal(await back.count(), 1, url);
        assert(await back.isVisible(), url);
        assert.equal((await back.evaluate(el => el.href)).split("?")[0].split("#")[0], chapter);
      }
      await page.goto(reader + "#last-shift");
      const handoff = page.locator('main #last-shift a[href$="#last-shift-kit"]');
      const newTab = await handoff.getAttribute("target") === "_blank" ? ctx.waitForEvent("page") : null;
      await handoff.click();
      if (newTab) page = await newTab;
      await page.waitForURL(chapter + "*");
      await visible("last-shift-kit");
      console.log("Last shift visible by navigation and direct links", width, javaScriptEnabled);
    } finally {
      await ctx.close();
    }
  }
}

async function checkThreeDecisions(browser) {
  for (const width of [390,1360]) for (const javaScriptEnabled of [true,false]) {
    const ctx = await browser.newContext({viewport:{width,height:870},javaScriptEnabled,reducedMotion:"reduce"});
    await serveCandidate(ctx);
    try {
      const page = await ctx.newPage();
      await page.goto(root + "experiments/intelligence_development/decisions.html");
      await page.evaluate(() => document.documentElement.style.fontSize="150%");
      async function fits() {
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      }
      await fits();
      const summaries = page.locator("summary");
      assert.equal(await summaries.count(),5);
      await page.keyboard.press("Tab");
      assert.equal(await page.evaluate(()=>document.activeElement.hash),"#booking");
      if (javaScriptEnabled) {
        await page.locator("#rename").press("Space");
        assert.match(await page.locator("#ticket").innerText(),/8, keep/);
        const slots = page.locator("#slots button");
        assert.equal(await slots.count(),7);
        for (const [i,id] of [2,4,5,6,7,8,9].entries()) {
          await slots.nth(i).press("Enter");
          assert((await page.locator("#draw").innerText()).includes("Inspect case "+id));
          await fits();
        }
        await page.locator("#lookup").press("Enter");
        assert.equal(await page.locator("#readback").innerText(),"Read revision 5");
      } else {
        assert.equal(await page.locator("button:visible").count(),0);
      }
      for (let i=0;i<5;i++) {
        const summary=summaries.nth(i);
        await summary.press(i%2?"Enter":"Space");
        assert(await summary.evaluate(el=>el.parentElement.open && getComputedStyle(el).outlineStyle!=="none"));
      }
      await fits();
      const revealed = await page.locator("main").innerText();
      for (const phrase of ["8 in LS-26","1/84","1/7","revision 5","Pickup is unobserved","LS-19"]) {
        assert(revealed.includes(phrase), phrase);
      }
      if (javaScriptEnabled) {
        for (const button of await page.getByRole("button",{name:"Reset"}).all()) await button.press("Enter");
        assert.equal(await page.locator('details[open], [aria-pressed="true"]').count(),0);
        assert.equal(await page.locator("#effect").innerText(),"Hidden");
      }
    } finally { await ctx.close(); }
  }
}

async function checkBuilderPaths(browser) {
  const hub = "appendices/research-experiment-templates.html";
  const index = JSON.parse(fs.readFileSync(path.join(site,"agent/sections.json")));
  const packets = new Map(index.volumes.flatMap(v => v.sections.map(s => [v.path+"#"+s.anchor,s.file])));
  const cases = [
  [
    "chapters/routing-heads-and-specialist-cores.html",
    "spend-one-unit",
    "selector-menu"
  ],
  [
    "chapters/integrated-reference-architecture.html",
    "missing-reply",
    "retry-effect-check"
  ],
  [
    "chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.html",
    "two-shortest-paths",
    "cram-learned-constraint-search"
  ],
  [
    "chapters/fast-generation-architectures.html",
    "one-ticket-clock",
    "choose-a-generation-mode"
  ],
  [
    "chapters/benchmark-ratchets-and-anti-goodhart-evidence.html",
    "reopen-the-screen",
    "atlas-baseline-correction"
  ]
];
  function checkPacket(target) {
    assert(packets.has(target), "Unindexed section "+target);
    const packet = JSON.parse(fs.readFileSync(path.join(site,packets.get(target))));
    assert.equal(packet.source_commit,index.source_commit);
    assert.equal(packet.url,root+target);
    return packet;
  }
  for (const [width,javaScriptEnabled] of [[390,true],[1360,true],[390,false]]) {
    const ctx = await browser.newContext({viewport:{width,height:870},javaScriptEnabled,reducedMotion:"reduce"});
    await serveCandidate(ctx);
    const page=await ctx.newPage();
    page.setDefaultTimeout(6000);
    try {
      for (const entry of ["reader/", "reader/first-lesson.html", "index.html"]) {
        await page.goto(root+entry);
        const start = page.getByRole("link", {name:"Choose a task", exact:true});
        assert(await start.isVisible());
        const rect = await start.boundingBox();
        assert(rect.y >= 0 && rect.y + rect.height <= 870, "Task link below fold at "+entry);
        assert.equal(await start.evaluate(a=>a.href),root+hub+"#five-paths");
        const popup = await start.getAttribute("target") === "_blank" ?
          ctx.waitForEvent("page", {timeout:6000}) : null;
        await start.press("Enter");
        const destination = popup ? await popup : page;
        await destination.waitForURL(root+hub+"#five-paths", {timeout:6000});
        await destination.reload();
        assert(await destination.locator("main #five-paths").isVisible());
        assert.equal(await destination.locator('main #five-paths a[href$="desk.zip"]').first().evaluate(a=>a.href),
                     root+"experiments/last_shift/desk.zip");
        if (popup) await destination.close();
      }
      const routes=await page.locator("main #five-paths section[id^=path-]").evaluateAll(sections =>
        sections.map(s=>[s.id,Array.from(s.querySelectorAll("a[href]"),a=>a.href)
          .filter(h=>h.includes(".html#")&&!h.includes("research-experiment-templates.html#"))]));
      assert.deepEqual(routes.map(r=>r[1].length),[2,5,6,6,7]);
      for(const id of await page.locator('main section[id^="audit-"]').evaluateAll(els=>els.map(e=>e.id))) {
        const packet = checkPacket(hub+"#"+id);
        assert(packet.text.length>200,id);
        const row=page.locator("main #"+id);
        assert(await row.isVisible());
        assert(await row.locator("p a[href]").count()>=1,id);
      }
      assert.equal(await page.locator('main section[id^="audit-"]').count(),10);
      const arithmetic="experiments/builder_transfer/frontiers.py";
      const download=page.locator('main #fund-one-test a[href$="frontiers.py"]');
      assert.equal(await download.evaluate(a=>a.href),root+arithmetic);
      for (const id of ["fund-one-test","frontier-gate","editor-test","review-test","scale-test"]) {
        const packet=checkPacket(hub+"#"+id);
        assert(packet.text.length>200,id);
        const section=page.locator("main #"+id);
        assert(await section.isVisible(),id);
        if (!id.endsWith("-test") || id==="fund-one-test") continue;
        const reveal=section.locator("details summary").first();
        await reveal.press("Enter");
        assert(await reveal.evaluate(s=>s.parentElement.open), id);
        const region=section.locator(".asi-experiment-table");
        await region.focus();
        assert(await region.evaluate(node=>node===document.activeElement), id);
        if (width===390) {
          await region.press("ArrowRight");
          const until=Date.now()+3000;
          while (Date.now()<until && !await region.evaluate(el=>el.scrollLeft>0)) {
            await new Promise(done=>setTimeout(done,40));
          }
          assert(await region.evaluate(el=>el.scrollLeft>0),id);
        }
        const table=region.locator("table").first();
        assert(await table.isVisible(),id);
      }
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),
             "Research exercises overflow the viewport");
      if (!javaScriptEnabled) {
        for (const id of ["fund-one-test", "editor-test", "review-test", "scale-test"]) {
          // Test a cold deep link. The tab used for the keyboard exercise
          // has an active table and can retain its previous scroll position.
          const direct = await ctx.newPage();
          await direct.goto(root + hub + "#" + id);
          const heading = direct.locator("main #" + id + " > :is(h2,h3)").first();
          // Poll from the runner because scripts are disabled in this context.
          const deadline = Date.now() + 3000;
          let top, toolbar;
          do {
            ({ top, toolbar } = await heading.evaluate(el => ({
              top: el.getBoundingClientRect().top,
              toolbar: document.querySelector("#quarto-header").getBoundingClientRect().bottom,
            })));
            if (top >= toolbar && top < 200) break;
            await new Promise(done => setTimeout(done, 40));
          } while (Date.now() < deadline);
          assert(top >= toolbar && top < 200, `Hidden static heading: ${id} at ${top}, toolbar ${toolbar}`);
          await direct.close();
        }
      }
      if (width===1360) {
        const source=fs.readFileSync(path.join(site,arithmetic));
        assert(source.equals(fs.readFileSync(path.join(site,"latest",arithmetic))));
      }
      for(const [id,targets] of routes) {
        checkPacket(hub+"#"+id);
        for(const url of targets) {
          checkPacket(url.slice(root.length));
          await page.goto(url);
          const section=page.locator("main "+new URL(url).hash);
          assert(await section.isVisible(), url);
          const back=section.locator('a[href$="#'+id+'"]');
          assert.equal(await back.count(),1,url);
          assert(await back.isVisible(), url);
          assert.equal(await back.evaluate(a=>a.href),root+hub+"#"+id);
        }
      }
      for (const [file,task,deep] of cases) {
        checkPacket(file+"#"+task);
        for(const mode of javaScriptEnabled?["ai","human"]:["human"]) {
          await page.goto(root+file+"?view="+mode);
          if (javaScriptEnabled) await page.waitForFunction(m=>document.documentElement.dataset.asiReadingMode===m,mode);
          const opening=page.locator("main #"+task);
          assert(await opening.isVisible(),file);
          assert((await opening.boundingBox()).y<870,file);
          const reveal=opening.locator("details summary").first();
          await reveal.press("Enter");
          assert(await reveal.evaluate(el=>el.parentElement.open));
          const visit=opening.locator('a[href$="#'+deep+'"]').first();
          assert(await visit.isVisible(),file);
          await visit.click();
          const back=page.locator('main #'+deep+' a[href$="#'+task+'"]').first();
          assert(await back.isVisible(),file+" "+mode);
          await back.click();
          assert.equal(new URL(page.url()).hash,"#"+task);
        }
      }
      console.log("Five paths, 26 returns, ten audits and five opening decisions",width,javaScriptEnabled);
    } finally {await ctx.close();}
  }
}

async function main() {
  const browser = await chromium.launch({
    executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined,
  });
  try {
    if (process.argv[2] === "--probe-browser") {
      const page = await browser.newPage();
      await page.setContent("<title>Local rehearsal</title>");
      assert.equal(await page.title(), "Local rehearsal");
      console.log("Local rehearsal browser", browser.version());
      return;
    }
    const context = await browser.newContext();
    if (!live) {
      await serveCandidate(context);
      if (process.argv[3] === "--graph-only") {
        await checkKnowledgeGraph(context, root);
        return;
      }
      await checkDispatch(context);
      await checkCapacityExplorer(context);
      await checkStudyReplays(context);
      if (process.argv[3] === "--studies-only") return;
      await checkFourReviews(context);
      await checkLastShift(browser);
      await checkThreeDecisions(browser);
      await checkBuilderPaths(browser);
      if (process.argv[3] === "--exercises-only") return;
      await checkResearchStarts(browser);
      await checkCurrentUnits(browser);
      await checkEditionRecovery(browser);
    }
    await checkReaderAccess(context);
    if (!live || process.env.ASI_CHECK_FIRST_LESSON === "1") await checkFirstLesson(context);
    if (!live || process.env.ASI_CHECK_COMPACT_RESEARCH === "1") await checkCompactResearchLinks(context);
    await search(context, root, "SciFact claim 83", /study-citation-retrieval\.html[^#]*#run-fresh-citation-retrieval--case-83$/);
    await search(context, root, "SciFact claim 7", /study-citation-retrieval\.html[^#]*#run-three-paper-selection--case-7$/);
    await search(context, root, "click-exact-down-separate", /study-matched-release\.html[^#]*#run-paired-release-observers--case-click-exact-down-separate$/);
    await search(context, root, "circle_public_consumer_gate_promotion_overclaim_rejected", /proof-declarations\.html[^#]*#circle_public_consumer_gate_promotion_overclaim_rejected$/);
    await search(context, root, "hd-17", /study-forward-transfer\.html[^#]*#task-hd-17$/);
    await search(context, root, "MATH-500", /unit-19-routing-and-replaceable-cognitive-substrates\.html[^#]*#choose-loop-depth$/);
    await search(context, root, "last-loop KV caching", /fast-generation-architectures\.html[^#]*#loop-kv-serving$/);
    await search(context, root, "115.2", /resource-economics-and-token-budgets\.html[^#]*#repair-cost-threshold$/);
    await search(context, root, "POMDP", /dictionary\.html[^#]*#term-partially-observable-markov-decision-process$/);
    await search(context, root, "ext_cram_2026", /H_external_sources\.html[^#]*#ext_cram_2026$/);
    await search(context, root, "virtual-context-abi.core", /C_claim_evidence_matrix\.html[^#]*#virtual-context-abi\.core$/);
    await search(context, root, "e-means", /virtual-context-abi\.html[^#]*#release-note-index-rebuild$/);
    if (!live) {
      await search(context, root, "Verifier freshness with a separate revision authority process",
        /study-verifier-rollout\.html[^#]*#run-verifier-process-boundary$/);
      await search(context, root, "Verifier revision checks and measured work",
        /stable-capability-fields\.html\?view=ai&[^#]*#verifier-measurement-boundary$/);
      await search(context, root + "reader/", "Two shipment receipts from a shared webhook",
        /unit-15-verification-bandwidth-claim-ledgers-and-proof\.html[^#]*#what-this-establishes$/);
      await search(context, root + "papers/", "H-Net dynamic chunking and batched serving cost",
        /replaceable-cognitive-substrates-beyond-transformer-monoculture\.html[^#]*#h-net-learns-the-sequence-hierarchy$/);
      await search(context, root + "papers/", "0.035299",
        /answerability_atlas_synthesis\.html[^#]*#completing-the-comparator-pool$/);
      await checkPaperLibrary(context);
      await checkSourceIndex(context);
      await checkKnowledgeGraph(context, root);
      await checkStudyCases(context);
      await checkEditorialRoutes(context);
      await checkResearchFacets(context);
    }

    const page = await context.newPage();
    await page.setViewportSize({ width: 1280, height: 860 });
    const chapter = root + "chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.html";
    await page.goto(chapter);
    if (!live) {
      const graphLink = page.getByRole("link", { name: "Explore in graph", exact: true });
      await page.waitForFunction(link => {
        const url = new URL(link.href);
        return url.searchParams.get("node") === "chapter:replaceable-cognitive-substrates-beyond-transformer-monoculture";
      }, await graphLink.elementHandle());
      await graphLink.click();
      await page.getByRole("heading", { name: "Replaceable Cognitive Substrates: Beyond Transformer Monoculture", exact: true }).waitFor();
      await page.goto(root + "appendices/H_external_sources.html");
      assert.equal(await page.locator("[data-asi-reader-edition]").getAttribute("href"), root + "reader/");
      await page.goto(chapter);
    }
    await page.locator('[data-asi-reading-choice="human"]').click();
    await page.goto(chapter + "#source-crosswalk");
    assert(await page.locator("#source-crosswalk").isVisible(), "copied citation is hidden");
    await page.goto(chapter + "?test=reading-preference", { waitUntil: "load" });
    assert.equal(await page.locator("html").getAttribute("data-asi-reading-mode"), "human");

    for (const [paper, fragment] of [["bugbrain", "#introduction"], ["treellm", "#introduction"]]) {
      await page.goto(root + "papers/" + paper + ".html");
      const link = page.locator(`main a[href$="${fragment}"]`).filter({ hasText: /^Introduction$/ }).first();
      await link.click();
      await page.waitForURL(url => url.hash === fragment, { timeout: 5000 }).catch(error => {
        throw new Error(`${paper}: ${page.url()} after clicking ${fragment}. ${error.message}`);
      });
      assert(await page.locator(fragment).isVisible());
    }

    for (const [width, scale] of [[1280, 1], [390, 1], [320, 1], [320, 2]]) {
      await page.setViewportSize({ width, height: 820 });
      for (const route of ["", "reader/", "reader/quickstart.html", "products/evidence-registry/",
          ...(!live ? ["products/evidence-registry/knowledge-graph/"] : []),
          "papers/bugbrain.html", ...mathPapers]) {
        await page.goto(root + route);
        if (scale === 2) await page.addStyleTag({ content: "html {font-size:200% !important}" });
        if (live && mathPapers.includes(route)) {
          await page.locator("mjx-container").first().waitFor({ state: "attached" });
          await page.evaluate(async () => { await window.MathJax.startup.promise; });
        }
        if (scale === 2 && route === inlineMathPaper && live) {
          await checkEquationScroll(page, 'main mjx-container:not([display="true"])');
        }
        if (scale === 2 && route === displayMathPaper) {
          if (!live) {
            await addRenderedMathFixture(page);
            await checkEquationScroll(page, 'main mjx-container:not([display="true"])');
          }
          await checkEquationScroll(page, 'main mjx-container[display="true"]');
        }
        const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
        assert(overflow <= 2, `${route || "book home"} at ${width}px and ${scale}× text overflows by ${overflow}px`);
      }
    }
    await page.goto(root + "papers/bugbrain.html");
    const table = page.locator(".paper-table").filter({ has: page.locator("table") }).first();
    await table.focus();
    assert(await table.evaluate(el => document.activeElement === el));
    console.log("Exact citation search, keyboard selection, copied links, paper contents, table focus, equation scrolling and reflow passed.");
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
