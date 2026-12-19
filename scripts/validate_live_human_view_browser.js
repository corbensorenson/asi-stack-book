#!/usr/bin/env node
/*
Validate the rendered live-site reading-mode toggle in a real browser.

This script is intentionally post-render: run `quarto render --to html` first.
It uses Playwright when available. If Playwright or its browser executable is
not installed, the default behavior is an explicit skip so CI environments
without browser dependencies do not report a fabricated browser result. Pass
`--strict` to fail instead of skipping when browser automation is unavailable.
*/

const fs = require("fs");
const os = require("os");
const path = require("path");
const crypto = require("crypto");
const { pathToFileURL } = require("url");

const ROOT = path.resolve(__dirname, "..");
const DEFAULT_SITE = path.join(ROOT, "_site");
const DEFAULT_REPORT = path.join(ROOT, "build", "live_human_view_browser_report.json");
const VIEWPORTS = {
  desktop: { width: 1280, height: 900 },
  mobile: { width: 390, height: 844 },
};

const REPORT_INPUTS = ["book_structure.json", "editions/reader_manuscript/current/conclusion_claim_crosswalk.json",
  "scripts/validate_live_human_view_browser.js"];

function ordinary(file) {
  for (let current = file;; current = path.dirname(current)) {
    let stat;
    try { stat = fs.lstatSync(current); }
    catch (error) { if (error.code !== "ENOENT") throw error; }
    if (stat && stat.isSymbolicLink()) {
      throw new Error(`Browser report custody must not traverse a symlink: ${current}`);
    }
    if (current === path.dirname(current)) break;
  }
}

function reportOutsideSite(args) {
  ordinary(args.report);
  const relativeReport = path.relative(args.site, args.report);
  if (relativeReport === "" || (!relativeReport.startsWith(`..${path.sep}`) && relativeReport !== ".." && !path.isAbsolute(relativeReport))) {
    throw new Error("Browser reports and screenshots must stay outside the checked site.");
  }
}

function inputSnapshot(site) {
  const activeAdmission = path.join(ROOT, "build", "chapter-admission-active.json");
  ordinary(activeAdmission);
  try {
    fs.lstatSync(activeAdmission);
    throw new Error("Canonical chapter admission is pending; browser observations are not admissible.");
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
  }
  ordinary(site);
  if (!fs.lstatSync(site).isDirectory()) throw new Error("Browser site must be an ordinary directory.");
  const files = Object.create(null);
  function walk(directory) {
    for (const name of fs.readdirSync(directory).sort()) {
      const file = path.join(directory, name);
      const stat = fs.lstatSync(file);
      if (stat.isSymbolicLink()) throw new Error(`Browser site contains a symlink: ${file}`);
      if (stat.isDirectory()) walk(file);
      else if (stat.isFile()) files[path.relative(site, file).split(path.sep).join("/")] =
        crypto.createHash("sha256").update(fs.readFileSync(file)).digest("hex");
      else throw new Error(`Browser site contains a special filesystem object: ${file}`);
    }
  }
  walk(site);
  if (!Object.hasOwn(files, "index.html")) throw new Error("Browser site index.html is missing.");
  const inputs = Object.create(null);
  for (const relative of REPORT_INPUTS) {
    const file = path.join(ROOT, relative);
    ordinary(file);
    if (!fs.lstatSync(file).isFile()) throw new Error(`Browser report input is not a regular file: ${file}`);
    inputs[relative] = crypto.createHash("sha256").update(fs.readFileSync(file)).digest("hex");
  }
  return { site_sha256: files, input_sha256: inputs };
}

function parseArgs(argv) {
  const args = {
    site: DEFAULT_SITE,
    report: DEFAULT_REPORT,
    strict: false,
    allChapters: false,
    allViewports: false,
  };
  for (let index = 2; index < argv.length; index += 1) {
    const value = argv[index];
    if (value === "--strict") {
      args.strict = true;
    } else if (value === "--all-chapters") {
      args.allChapters = true;
    } else if (value === "--all-viewports") {
      args.allViewports = true;
    } else if (value === "--site") {
      args.site = path.resolve(argv[++index]);
    } else if (value === "--report") {
      args.report = path.resolve(argv[++index]);
    } else {
      throw new Error(`Unknown argument: ${value}`);
    }
  }
  return args;
}

function loadJson(relativePath) {
  return JSON.parse(fs.readFileSync(path.join(ROOT, relativePath), "utf8"));
}

function flattenChapters(structure) {
  return (structure.parts || []).flatMap((part) => part.chapters || []);
}

function renderedPath(siteDir, sourceFile) {
  return path.join(siteDir, sourceFile.replace(/\.qmd$/, ".html"));
}

function appendixTogglePages(structure) {
  const pages = [];
  for (const appendixId of ["corben-source-corpus", "external-sources-and-literature"]) {
    const appendix = (structure.appendices || []).find((record) => record.id === appendixId);
    if (appendix) {
      pages.push({ kind: "appendix", id: appendix.id, sourceFile: appendix.file });
    }
  }
  return pages;
}

function pagesForValidation(structure, allChapters) {
  const chapters = flattenChapters(structure);
  if (allChapters) {
    return chapters
      .map((chapter) => ({
        kind: "chapter",
        id: chapter.id,
        sourceFile: chapter.file,
      }))
      .concat(appendixTogglePages(structure));
  }

  const indexes = new Set([0, Math.floor(chapters.length / 2), chapters.length - 1]);
  return [...indexes]
    .filter((index) => chapters[index])
    .map((index) => ({
      kind: "chapter",
      id: chapters[index].id,
      sourceFile: chapters[index].file,
    }))
    .concat(appendixTogglePages(structure));
}

function viewportsForValidation(allViewports) {
  if (allViewports) {
    return [
      { name: "desktop", size: VIEWPORTS.desktop },
      { name: "mobile", size: VIEWPORTS.mobile },
    ];
  }
  return [{ name: "desktop", size: VIEWPORTS.desktop }];
}

function readerPagesForValidation(crosswalk, allUnits) {
  const units = crosswalk.units || [];
  if (allUnits) return units;
  const indexes = new Set([0, Math.floor(units.length / 2), units.length - 1]);
  return [...indexes].filter((index) => units[index]).map((index) => units[index]);
}

function candidateModuleRoots() {
  const roots = [];
  for (const key of ["NODE_PATH", "CODEX_PLAYWRIGHT_NODE_MODULES", "CODEX_NODE_MODULES"]) {
    const value = process.env[key];
    if (!value) continue;
    roots.push(...value.split(path.delimiter).filter(Boolean));
  }
  roots.push(path.join(ROOT, "node_modules"));
  roots.push(
    path.join(
      os.homedir(),
      ".cache",
      "codex-runtimes",
      "codex-primary-runtime",
      "dependencies",
      "node",
      "node_modules"
    )
  );
  return [...new Set(roots)];
}

function loadPlaywright(strict = false) {
  if (strict) {
    // A publication gate must exercise the repository's locked runtime; an
    // ambient global install must not conceal missing CI provisioning.
    const candidate = path.join(ROOT, "ci", "browser", "node_modules", "playwright");
    try {
      const expected = loadJson("ci/browser/package.json").devDependencies.playwright;
      if (require(path.join(candidate, "package.json")).version !== expected) return null;
      return require(candidate);
    } catch (_) {
      return null;
    }
  }
  try {
    return require("playwright");
  } catch (_) {
    // Continue to known local/runtime module roots.
  }
  for (const root of candidateModuleRoots()) {
    const candidate = root.endsWith("playwright") ? root : path.join(root, "playwright");
    if (!fs.existsSync(candidate)) continue;
    try {
      return require(candidate);
    } catch (_) {
      // Keep trying candidates.
    }
  }
  return null;
}

function candidateBrowserExecutables() {
  const candidates = [];
  if (process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE) {
    candidates.push(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE);
  }
  candidates.push(
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe"
  );
  return [...new Set(candidates)].filter((candidate) => fs.existsSync(candidate));
}

async function launchChromium(playwright) {
  try {
    return await playwright.chromium.launch({ headless: true });
  } catch (managedError) {
    for (const executablePath of candidateBrowserExecutables()) {
      try {
        const args =
          process.env.PLAYWRIGHT_CHROMIUM_NO_SANDBOX === "1"
            ? ["--no-sandbox"]
            : [];
        return await playwright.chromium.launch({
          headless: true,
          executablePath,
          args,
        });
      } catch (_) {
        // Keep trying candidates; preserve the managed-browser error if none work.
      }
    }
    throw managedError;
  }
}

async function visibleCount(page, selector) {
  return page.$$eval(selector, (elements) =>
    elements.filter((element) => {
      const style = window.getComputedStyle(element);
      const rect = element.getBoundingClientRect();
      return style.display !== "none" && style.visibility !== "hidden" && rect.width > 0 && rect.height > 0;
    }).length
  );
}

async function waitForMode(page, mode) {
  await page.waitForFunction(
    (expected) => document.documentElement.getAttribute("data-asi-reading-mode") === expected,
    mode,
    { timeout: 5000 }
  );
}

async function validateResponsiveLayout(page, pageId, mode) {
  const metrics = await page.evaluate(() => {
    const doc = document.documentElement;
    const body = document.body;
    const viewportWidth = window.innerWidth;
    const viewportHeight = window.innerHeight;
    const scrollWidth = Math.max(doc.scrollWidth, body ? body.scrollWidth : 0);
    const clientWidth = doc.clientWidth;
    const toggle = document.querySelector(".asi-reading-mode");
    const toggleRect = toggle ? toggle.getBoundingClientRect() : null;
    const toggleStyle = toggle ? window.getComputedStyle(toggle) : null;
    const buttons = Array.from(document.querySelectorAll("[data-asi-reading-choice]")).map((button) => {
      const rect = button.getBoundingClientRect();
      const style = window.getComputedStyle(button);
      return {
        choice: button.getAttribute("data-asi-reading-choice") || "",
        text: button.textContent ? button.textContent.trim() : "",
        visible:
          style.display !== "none" &&
          style.visibility !== "hidden" &&
          rect.width > 0 &&
          rect.height > 0,
        rect: {
          left: rect.left,
          right: rect.right,
          top: rect.top,
          bottom: rect.bottom,
          width: rect.width,
          height: rect.height,
        },
        clipped_horizontally: rect.left < -1 || rect.right > viewportWidth + 1,
        text_overflow_px: Math.max(0, button.scrollWidth - button.clientWidth),
      };
    });
    const readerLink = document.querySelector(".asi-reading-mode__reader-link");
    const readerLinkRect = readerLink ? readerLink.getBoundingClientRect() : null;
    const label = document.querySelector(".asi-reading-mode__label");
    const labelStyle = label ? window.getComputedStyle(label) : null;
    const labelRect = label ? label.getBoundingClientRect() : null;
    return {
      viewport_width: viewportWidth,
      viewport_height: viewportHeight,
      client_width: clientWidth,
      scroll_width: scrollWidth,
      horizontal_overflow_px: Math.max(0, scrollWidth - clientWidth),
      toggle_visible:
        Boolean(toggle) &&
        toggleStyle.display !== "none" &&
        toggleStyle.visibility !== "hidden" &&
        toggleRect.width > 0 &&
        toggleRect.height > 0,
      toggle_rect: toggleRect
        ? {
            left: toggleRect.left,
            right: toggleRect.right,
            top: toggleRect.top,
            bottom: toggleRect.bottom,
            width: toggleRect.width,
            height: toggleRect.height,
          }
        : null,
      toggle_clipped_horizontally: toggleRect ? toggleRect.left < -1 || toggleRect.right > viewportWidth + 1 : true,
      buttons,
      label: labelRect ? {
        height: labelRect.height,
        line_height: parseFloat(labelStyle.lineHeight),
        text_overflow_px: Math.max(0, label.scrollWidth - label.clientWidth),
      } : null,
      reader_link: readerLinkRect
        ? {
            text: readerLink.textContent ? readerLink.textContent.trim() : "",
            href: readerLink.href || "",
            visible: window.getComputedStyle(readerLink).visibility !== "hidden" && readerLinkRect.width > 0 && readerLinkRect.height > 0,
            clipped_horizontally: readerLinkRect.left < -1 || readerLinkRect.right > viewportWidth + 1,
            text_overflow_px: Math.max(0, readerLink.scrollWidth - readerLink.clientWidth),
          }
        : null,
    };
  });

  if (metrics.horizontal_overflow_px > 2) {
    throw new Error(`${pageId}: ${mode} view has ${metrics.horizontal_overflow_px}px horizontal page overflow.`);
  }
  if (!metrics.toggle_visible) throw new Error(`${pageId}: ${mode} view reading-mode control is not visible.`);
  if (metrics.toggle_clipped_horizontally) throw new Error(`${pageId}: ${mode} view reading-mode control is clipped horizontally.`);
  if (metrics.label && (metrics.label.height > metrics.label.line_height * 1.2 || metrics.label.text_overflow_px > 2)) {
    throw new Error(`${pageId}: ${mode} view Edition label wraps or overflows.`);
  }
  if (metrics.buttons.length < 2) throw new Error(`${pageId}: ${mode} view did not render both reading-mode buttons.`);
  for (const button of metrics.buttons) {
    if (!button.visible) throw new Error(`${pageId}: ${mode} view reading-mode button ${button.choice} is not visible.`);
    if (button.clipped_horizontally) {
      throw new Error(`${pageId}: ${mode} view reading-mode button ${button.choice} is clipped horizontally.`);
    }
    if (button.text_overflow_px > 2) {
      throw new Error(`${pageId}: ${mode} view reading-mode button ${button.choice} has ${button.text_overflow_px}px text overflow.`);
    }
  }
  if (!metrics.reader_link || !metrics.reader_link.visible) throw new Error(`${pageId}: ${mode} view reader-edition link is not visible.`);
  if (metrics.reader_link.clipped_horizontally) throw new Error(`${pageId}: ${mode} view reader-edition link is clipped horizontally.`);
  if (metrics.reader_link.text_overflow_px > 2) throw new Error(`${pageId}: ${mode} view reader-edition link text overflows.`);
  return metrics;
}

async function validateControlAccessibility(browser, fileUrl, reportPath) {
  const records = [];
  for (const width of [320, 390, 430]) {
    for (const scale of [1, 2]) {
      const page = await browser.newPage({ viewport: { width, height: 844 } });
      try {
        await page.goto(`${fileUrl}?view=human`, { waitUntil: "networkidle" });
        await waitForMode(page, "human");
        await page.evaluate((factor) => {
          document.documentElement.style.fontSize = `${factor * 100}%`;
        }, scale);
        // Text enlargement changes Quarto's fixed header height. Its
        // ResizeObserver updates body padding asynchronously; tabbing before
        // that update can focus a link that is shifted out of view afterward.
        // Observe the completed layout without scrolling or changing the UI.
        await page.waitForFunction(() => {
          const header = document.querySelector("header.fixed-top");
          return document.fonts.status === "loaded" && (!header ||
            parseFloat(window.getComputedStyle(document.body).paddingTop) === header.clientHeight);
        }, null, { timeout: 5000 });
        const metrics = await validateResponsiveLayout(page, `control-${width}-${scale}`, "human");
        const choices = page.locator(".asi-reading-mode button, .asi-reading-mode__reader-link");
        await choices.first().focus();
        for (let index = 0; index < await choices.count(); index += 1) {
          if (index > 0) await page.keyboard.press("Tab");
          // Keyboard scrolling may animate under Quarto's smooth-scroll rule.
          // Observe its settled result without forcing a scroll ourselves.
          try {
            await page.waitForFunction((choiceIndex) => {
              const element = document.querySelectorAll(".asi-reading-mode button, .asi-reading-mode__reader-link")[choiceIndex];
              if (!element || element !== document.activeElement) return false;
              const rect = element.getBoundingClientRect();
              const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
              return rect.top >= -1 && rect.bottom <= window.innerHeight + 1 && hit && (hit === element || element.contains(hit));
            }, index, { timeout: 2000 });
          } catch (error) {
            const focus = await choices.nth(index).evaluate((element) => {
              const rect = element.getBoundingClientRect();
              const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
              return { active: element === document.activeElement, top: rect.top, bottom: rect.bottom,
                viewport_height: window.innerHeight, scroll_y: window.scrollY,
                unobscured: Boolean(hit) && (hit === element || element.contains(hit)) };
            });
            throw new Error(`control-${width}-${scale}: keyboard focus ${index} did not become visible: ${JSON.stringify(focus)}; ${error.message}`);
          }
          const focus = await choices.nth(index).evaluate((element) => {
            const rect = element.getBoundingClientRect();
            const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
            return { active: element === document.activeElement, top: rect.top, bottom: rect.bottom,
              unobscured: Boolean(hit) && (hit === element || element.contains(hit)) };
          });
          // Browser scrolling rounds CSS subpixels; allow one pixel at an edge
          // while independently checking that the focused control receives hits.
          if (!focus.active || !focus.unobscured || focus.top < -1 || focus.bottom > 845) {
            throw new Error(`control-${width}-${scale}: keyboard focus ${index} is missing or obscured: ${JSON.stringify(focus)}`);
          }
        }
        const shot = path.join(path.dirname(reportPath), `edition-control-${width}-${scale}x.png`);
        await page.locator(".asi-reading-mode").screenshot({ path: shot });
        records.push({ width, text_scale: scale, metrics, keyboard_controls: await choices.count(), screenshot: shot });
      } catch (error) {
        const shot = path.join(path.dirname(reportPath), `failure-control-${width}-${scale}x.png`);
        await page.screenshot({ path: shot }).catch(() => {});
        error.failure_screenshot = shot;
        throw error;
      } finally {
        await page.close();
      }
    }
  }
  return records;
}

async function validateReaderPage(page, fileUrl, unit, viewportName) {
  await page.goto(fileUrl, { waitUntil: "domcontentloaded" });
  await page.waitForSelector(".asi-edition-switch", { timeout: 5000 });
  const metrics = await page.evaluate(() => {
    const doc = document.documentElement;
    const control = document.querySelector(".asi-edition-switch");
    const controlRect = control ? control.getBoundingClientRect() : null;
    const researchLink = document.querySelector("[data-asi-research-edition]");
    const current = document.querySelector('.asi-edition-switch [aria-current="page"]');
    const h1 = document.querySelector("main.content h1");
    const main = document.querySelector("main.content");
    const skip = document.querySelector('.asi-reader-skip[href="#quarto-document-content"]');
    return {
      horizontal_overflow_px: Math.max(0, doc.scrollWidth - doc.clientWidth),
      control_visible: Boolean(controlRect) && controlRect.width > 0 && controlRect.height > 0,
      control_clipped: controlRect ? controlRect.left < -1 || controlRect.right > window.innerWidth + 1 : true,
      research_href: researchLink ? researchLink.href : "",
      research_text: researchLink && researchLink.textContent ? researchLink.textContent.trim() : "",
      current_text: current && current.textContent ? current.textContent.trim() : "",
      title: h1 && h1.textContent ? h1.textContent.trim() : "",
      main_present: Boolean(main),
      skip_link_present: Boolean(skip),
      research_link_label: researchLink ? researchLink.getAttribute("aria-label") || researchLink.textContent.trim() : "",
    };
  });
  if (metrics.horizontal_overflow_px > 2) throw new Error(`${unit.unit_id}: reader ${viewportName} has horizontal overflow.`);
  if (!metrics.control_visible || metrics.control_clipped) throw new Error(`${unit.unit_id}: reader edition control is absent or clipped.`);
  if (!metrics.main_present || !metrics.skip_link_present) throw new Error(`${unit.unit_id}: reader landmarks or skip link are missing.`);
  if (!metrics.research_href || !metrics.research_link_label) throw new Error(`${unit.unit_id}: research-edition return link is inaccessible.`);
  if (metrics.current_text !== "Human Reader") throw new Error(`${unit.unit_id}: Human Reader current-edition state is missing.`);
  if (!metrics.title.includes(unit.title)) throw new Error(`${unit.unit_id}: rendered title differs from the crosswalk.`);
  const expectedSource = "https://github.com/corbensorenson/asi-stack-book/blob/main/editions/reader_manuscript/current/"
    + unit.public_path.replace(/^reader\//, "").replace(/\.html$/, ".qmd");
  const sourceLinks = await page.locator('.toc-actions a').evaluateAll(
    (links) => links.filter(link => link.textContent.trim() === "View source").map(link => link.href)
  );
  if (sourceLinks.length === 0 || sourceLinks.some(href => href !== expectedSource)) {
    throw new Error(`${unit.unit_id}: rendered View source link does not match its manuscript path.`);
  }
  const status = page.locator("details.research-status");
  if (await status.count() !== 1) throw new Error(`${unit.unit_id}: research status disclosure is missing or duplicated.`);
  const summary = status.locator(":scope > summary");
  await summary.focus();
  if (!(await summary.evaluate((el) => el === document.activeElement))) {
    throw new Error(`${unit.unit_id}: research status summary cannot receive focus.`);
  }
  await page.keyboard.press("Enter");
  if (!(await status.evaluate((el) => el.open))) {
    throw new Error(`${unit.unit_id}: Enter did not open research status.`);
  }
  await page.keyboard.press("Tab");
  if (!(await status.locator("a").first().evaluate((el) => el === document.activeElement))) {
    throw new Error(`${unit.unit_id}: Tab did not reach the first technical owner.`);
  }
  await page.keyboard.press("Shift+Tab");
  await page.keyboard.press("Space");
  if (await status.evaluate((el) => el.open)) {
    throw new Error(`${unit.unit_id}: Space did not close research status.`);
  }
  metrics.research_status_keyboard_operable = true;
  return { unit_id: unit.unit_id, viewport: viewportName, url: fileUrl, checks: metrics };
}

async function validateRenderedDiagrams(page, pageId, mode) {
  const collectMetrics = () =>
    page.evaluate(() => {
      const diagrams = Array.from(document.querySelectorAll('.cell-output-display svg[id^="mermaid"], svg[id^="mermaid"]')).map(
        (diagram) => {
          const rect = diagram.getBoundingClientRect();
          const style = window.getComputedStyle(diagram);
          const contentCount = diagram.querySelectorAll("path, rect, polygon, circle, ellipse, line, text, g.node, g.edgePath").length;
          const textCount = diagram.querySelectorAll("text").length;
          const visible =
            style.display !== "none" &&
            style.visibility !== "hidden" &&
            rect.width > 80 &&
            rect.height > 20 &&
            contentCount > 5;
          return {
            id: diagram.id || "",
            width: rect.width,
            height: rect.height,
            visible,
            content_count: contentCount,
            text_count: textCount,
          };
        }
      );
      return {
        diagram_count: diagrams.length,
        visible_diagram_count: diagrams.filter((diagram) => diagram.visible).length,
        diagrams,
      };
    });

  try {
    await page.waitForFunction(
      () =>
        Array.from(document.querySelectorAll('.cell-output-display svg[id^="mermaid"], svg[id^="mermaid"]')).some(
          (diagram) => {
            const rect = diagram.getBoundingClientRect();
            const style = window.getComputedStyle(diagram);
            const contentCount = diagram.querySelectorAll("path, rect, polygon, circle, ellipse, line, text, g.node, g.edgePath").length;
            return (
              style.display !== "none" &&
              style.visibility !== "hidden" &&
              rect.width > 80 &&
              rect.height > 20 &&
              contentCount > 5
            );
          }
        ),
      null,
      { timeout: 7000 }
    );
  } catch (error) {
    const metrics = await collectMetrics();
    throw new Error(`${pageId}: ${mode} view did not render a visible Mermaid diagram before timeout: ${JSON.stringify(metrics)}`);
  }

  // A rendered SVG can still compress every label to a few pixels. Measure
  // displayed text in the default view, before a reader requests an overview.
  const problems = await page.evaluate(() => {
    const issues = [];
    for (const diagram of document.querySelectorAll(".cell-output-display svg.mermaid-js")) {
      const rect = diagram.getBoundingClientRect();
      const frame = diagram.parentElement;
      if (!rect.width || !rect.height || !frame.matches("[data-diagram-source]")) continue;
      const view = diagram.viewBox.baseVal;
      const scale = Math.min(rect.width / view.width, rect.height / view.height);
      const labels = Array.from(diagram.querySelectorAll(".nodeLabel, .edgeLabel, text"))
        .filter(node => node.textContent.trim() && node.getBoundingClientRect().width);
      if (!labels.length || !Number.isFinite(scale) ||
          labels.some(node => parseFloat(getComputedStyle(node).fontSize) * scale < 14)) {
        issues.push(diagram.id + " has missing or compressed labels");
      }
      // Four custom figures already label and focus their outer containers.
      if (frame.closest(".asi-key-figure") || frame.scrollWidth <= frame.clientWidth + 2) continue;
      const button = frame.previousElementSibling?.querySelector("button");
      if (frame.tabIndex !== 0 || !frame.getAttribute("aria-label") ||
          !button?.getBoundingClientRect().width || button.disabled) {
        issues.push(diagram.id + " lacks a keyboard scroll region or overview");
      }
    }
    return issues;
  });
  if (problems.length) throw new Error(`${pageId}: ${mode} view: ${problems.join(", ")}`);
  const metrics = await collectMetrics();

  if (metrics.visible_diagram_count < 1) {
    throw new Error(`${pageId}: ${mode} view has no visible rendered Mermaid diagram.`);
  }
  return metrics;
}

async function validateReaderOverlayPayload(page, pageId) {
  await page.waitForFunction(() => document.documentElement.dataset.asiReaderOverlayProcessed === "true");
  const payload = await page.evaluate(() => window.asiReaderOverlayPayload);
  if (!payload) throw new Error(`${pageId}: Condensed view is missing its reader overlay payload.`);
  if (payload.manifest_path !== "editions/reader_overlays/v1_0/manifest.json") {
    throw new Error(`${pageId}: reader overlay payload has unexpected manifest path.`);
  }
  if (!Array.isArray(payload.operations)) throw new Error(`${pageId}: reader overlay operations are not an array.`);
  if (payload.operation_count !== payload.operations.length) {
    throw new Error(`${pageId}: reader overlay operation_count does not match operations length.`);
  }
  return payload;
}

async function validateReaderOverlayRuntime(page, pageId, payload) {
  const metrics = await page.evaluate(() => {
    const root = document.documentElement;
    const numberAttr = (name) => Number(root.getAttribute(name) || "0");
    return {
      processed: root.getAttribute("data-asi-reader-overlay-processed") === "true",
      total: numberAttr("data-asi-reader-overlay-total"),
      matching: numberAttr("data-asi-reader-overlay-matching"),
      applied: numberAttr("data-asi-reader-overlay-applied"),
      skipped: numberAttr("data-asi-reader-overlay-skipped"),
      skipped_ids: root.getAttribute("data-asi-reader-overlay-skipped-ids") || "",
      applied_nodes: document.querySelectorAll(".asi-reader-overlay-only").length,
      original_wrappers: document.querySelectorAll(".asi-reader-overlay-original").length,
    };
  });
  if (!metrics.processed) throw new Error(`${pageId}: reader overlay payload was not processed.`);
  if (metrics.total !== payload.operations.length) {
    throw new Error(`${pageId}: reader overlay runtime total does not match delivered operations length.`);
  }
  if (metrics.matching !== metrics.applied + metrics.skipped) {
    throw new Error(`${pageId}: reader overlay runtime matching count does not equal applied plus skipped.`);
  }
  if (metrics.applied !== metrics.applied_nodes) {
    throw new Error(`${pageId}: reader overlay runtime applied count does not match inserted overlay nodes.`);
  }
  return metrics;
}

async function validateIntentFigure(page, fileUrl) {
  const figure = page.locator("#fig-intent-to-artifact-trace img");
  const expected = new URL("../assets/diagrams/intent-to-artifact-trace.svg", fileUrl).href;
  await figure.scrollIntoViewIfNeeded({ timeout: 5000 });
  const placement = await figure.evaluate(async (img, url) => {
    await img.decode();
    const box = img.closest(".asi-key-figure");
    if (!box || box.tabIndex !== 0 || box.getAttribute("role") !== "region" ||
        !box.getAttribute("aria-label")?.trim() || img.currentSrc !== url || !img.alt.trim()) {
      throw new Error("Intent diagram needs a named focusable region, matching source and alt text.");
    }
    const width = img.clientWidth;
    if (!width || !img.clientHeight || document.documentElement.scrollWidth > innerWidth + 1) {
      throw new Error("Intent diagram is hidden or overflows the chapter.");
    }
    box.focus();
    if (document.activeElement !== box) throw new Error("Intent diagram region did not take focus.");
    return { width, region_width: box.clientWidth, overflow: box.scrollWidth - box.clientWidth };
  }, expected);
  if (placement.overflow > 1) {
    await page.keyboard.press("ArrowRight");
    await page.waitForFunction(() => document.activeElement.scrollLeft > 0, null, { timeout: 2000 });
  }
  // An <img> hides its internal SVG geometry. Measure that same local file at the displayed width.
  const svg = await page.context().browser().newPage({ javaScriptEnabled: false });
  try {
    await svg.route(/^https?:/, route => route.abort());
    await svg.setViewportSize({ width: placement.width, height: Math.ceil(placement.width * 1190 / 560) });
    await svg.goto(expected);
    const metrics = await svg.evaluate(async () => {
      await document.fonts.ready;
      const root = document.documentElement;
      const scale = root.getScreenCTM().a;
      const panels = [...root.querySelectorAll(":scope > rect")].map(r => r.getBBox());
      const lines = [...root.querySelectorAll(":scope > text")];
      if (panels.length !== 7 || lines.length < 25) throw new Error("Incomplete intent diagram.");
      const canvas = panels.shift();
      let bottom = 0, minimum = Infinity, inset = Infinity;
      for (const label of lines) {
        const box = label.getBBox();
        const style = getComputedStyle(label);
        const panel = panels.find(r => box.y < r.y + r.height && box.y + box.height > r.y) || canvas;
        const clearance = Math.min(box.x - panel.x, box.y - panel.y,
          panel.x + panel.width - box.x - box.width, panel.y + panel.height - box.y - box.height);
        const size = parseFloat(style.fontSize) * scale;
        if (box.width <= 0 || size < 15 || style.visibility !== "visible" || !Number(style.opacity) ||
            clearance < 0 || box.y < bottom) throw new Error("Clipped or unreadable label " + label.textContent);
        bottom = box.y + box.height;
        inset = Math.min(inset, clearance * scale);
        minimum = Math.min(minimum, size);
      }
      return { labels: lines.length, minimum_font_px: minimum, minimum_inset_px: inset };
    });
    return { ...placement, ...metrics };
  } finally {
    await svg.close();
  }
}

async function validateChapterPage(page, fileUrl, pageId) {
  const record = { page_id: pageId, url: fileUrl, checks: {} };
  await page.goto(`${fileUrl}?view=human`, { waitUntil: "domcontentloaded" });
  await waitForMode(page, "human");
  await page.waitForSelector(".asi-reading-mode", { timeout: 5000 });
  const overlayPayload = await validateReaderOverlayPayload(page, pageId);
  const overlayRuntime = await validateReaderOverlayRuntime(page, pageId, overlayPayload);
  await page.waitForSelector(".asi-core-claim-marker", { state: "attached", timeout: 5000 });
  await page.waitForSelector(".asi-support-boundary-human--claim", { state: "attached", timeout: 5000 });

  const liveSections = await page.locator('section[data-asi-live-section="true"]').count();
  const humanBlocks = await page.locator(".asi-human-only").count();
  const claimMarkers = await page.locator(".asi-core-claim-marker").count();
  const supportBoilerplate = await page.locator(".asi-support-boilerplate-ai").count();
  const liveVisibleHuman = await visibleCount(page, 'section[data-asi-live-section="true"]');
  const humanVisibleHuman = await visibleCount(page, ".asi-human-only");
  const claimMarkersVisibleHuman = await visibleCount(page, ".asi-core-claim-marker");
  const claimTextVisibleHuman = await visibleCount(page, ".asi-core-claim-text");
  const supportBoilerplateVisibleHuman = await visibleCount(page, ".asi-support-boilerplate-ai");
  const supportBoundaryVisibleHuman = await visibleCount(page, ".asi-support-boundary-human");
  const liveTocVisibleHuman = await visibleCount(page, '#TOC [data-asi-live-toc-link="true"]');
  const humanStatus = await page.locator("[data-asi-reading-mode-status]").textContent();
  const humanLayout = await validateResponsiveLayout(page, pageId, "human");
  const humanDiagrams = await validateRenderedDiagrams(page, pageId, "human");

  record.checks.human_url_mode = {
    live_sections: liveSections,
    human_blocks: humanBlocks,
    core_claim_markers: claimMarkers,
    support_boilerplate_phrases: supportBoilerplate,
    visible_live_sections: liveVisibleHuman,
    visible_human_blocks: humanVisibleHuman,
    visible_core_claim_markers: claimMarkersVisibleHuman,
    visible_core_claim_text: claimTextVisibleHuman,
    visible_support_boilerplate_phrases: supportBoilerplateVisibleHuman,
    visible_human_support_boundaries: supportBoundaryVisibleHuman,
    visible_live_toc_links: liveTocVisibleHuman,
    reader_overlay_operations: overlayPayload.operations.length,
    reader_overlay_runtime: overlayRuntime,
    status_text: humanStatus || "",
    layout: humanLayout,
    diagrams: humanDiagrams,
  };

  if (liveSections <= 0) throw new Error(`${pageId}: no live-only sections were marked.`);
  if (humanBlocks <= 0) throw new Error(`${pageId}: no human-only bridge block rendered.`);
  if (claimMarkers <= 0) throw new Error(`${pageId}: no core claim markers were wrapped for reading-mode control.`);
  if (liveVisibleHuman !== 0) throw new Error(`${pageId}: Human view left ${liveVisibleHuman} live-only sections visible.`);
  if (liveTocVisibleHuman !== 0) throw new Error(`${pageId}: Human view left ${liveTocVisibleHuman} live-only TOC links visible.`);
  if (humanVisibleHuman <= 0) throw new Error(`${pageId}: Human view did not show the human-only bridge.`);
  if (claimMarkersVisibleHuman !== 0) throw new Error(`${pageId}: Human view left ${claimMarkersVisibleHuman} raw core claim markers visible.`);
  if (claimTextVisibleHuman <= 0) throw new Error(`${pageId}: Human view hid the core claim text with the marker.`);
  if (supportBoilerplate > 0 && supportBoilerplateVisibleHuman !== 0) throw new Error(`${pageId}: Human view left ${supportBoilerplateVisibleHuman} repeated support boilerplate phrases visible.`);
  if (supportBoundaryVisibleHuman <= 0) throw new Error(`${pageId}: Human view did not show the compact evidence-boundary phrase.`);
  if (!(humanStatus || "").includes("Human view active.")) throw new Error(`${pageId}: Human view status text did not update.`);

  await page.locator('[data-asi-reading-choice="ai"]').click();
  await waitForMode(page, "ai");
  const disclosure = page.locator("#chapter-status details.chapter-record");
  const summary = disclosure.locator(":scope > summary");
  const table = disclosure.locator("table");
  if (await summary.count() !== 1 || !(await summary.isVisible()) ||
      !/Revision \d{4}-\d{2}-\d{2}/.test(await summary.innerText()) ||
      await table.count() !== 1 || await table.isVisible()) {
    throw new Error(`${pageId}: expected one closed chapter record with a dated summary`);
  }
  await summary.focus();
  await page.keyboard.press("Enter");
  if (!(await table.isVisible()) || !(await table.innerText()).includes("Manuscript maturity")) {
    throw new Error(`${pageId}: Enter did not reveal chapter metadata`);
  }
  await page.keyboard.press("Space");
  if (await table.isVisible() || !(await summary.evaluate(node => node === document.activeElement))) {
    throw new Error(`${pageId}: closing the chapter record failed or lost focus`);
  }
  record.checks.chapter_record_keyboard_operable = true;
  const liveVisibleAi = await visibleCount(page, 'section[data-asi-live-section="true"]');
  const humanVisibleAi = await visibleCount(page, ".asi-human-only");
  const claimMarkersVisibleAi = await visibleCount(page, ".asi-core-claim-marker");
  const supportBoilerplateVisibleAi = await visibleCount(page, ".asi-support-boilerplate-ai");
  const supportBoundaryVisibleAi = await visibleCount(page, ".asi-support-boundary-human");
  const aiStatus = await page.locator("[data-asi-reading-mode-status]").textContent();
  const aiLayout = await validateResponsiveLayout(page, pageId, "ai");
  const aiDiagrams = await validateRenderedDiagrams(page, pageId, "ai");
  record.checks.ai_click_mode = {
    visible_live_sections: liveVisibleAi,
    visible_human_blocks: humanVisibleAi,
    visible_core_claim_markers: claimMarkersVisibleAi,
    visible_support_boilerplate_phrases: supportBoilerplateVisibleAi,
    visible_human_support_boundaries: supportBoundaryVisibleAi,
    status_text: aiStatus || "",
    url: page.url(),
    layout: aiLayout,
    diagrams: aiDiagrams,
  };
  if (liveVisibleAi <= 0) throw new Error(`${pageId}: AI view did not restore live-only sections.`);
  if (humanVisibleAi !== 0) throw new Error(`${pageId}: AI view left ${humanVisibleAi} human-only bridge blocks visible.`);
  if (claimMarkersVisibleAi <= 0) throw new Error(`${pageId}: AI view did not restore raw core claim markers.`);
  if (supportBoilerplate > 0 && supportBoilerplateVisibleAi <= 0) throw new Error(`${pageId}: AI view did not restore repeated support boilerplate phrases.`);
  if (supportBoundaryVisibleAi !== 0) throw new Error(`${pageId}: AI view left ${supportBoundaryVisibleAi} compact human evidence-boundary phrases visible.`);
  if (!page.url().includes("view=ai")) throw new Error(`${pageId}: AI click did not update the URL mode.`);
  if (!(aiStatus || "").includes("AI/research view active.")) throw new Error(`${pageId}: AI view status text did not update.`);

  await page.locator('[data-asi-reading-choice="human"]').click();
  await waitForMode(page, "human");
  record.checks.human_click_url = page.url();
  if (!page.url().includes("view=human")) throw new Error(`${pageId}: Human click did not update the URL mode.`);

  await page.goto(fileUrl, { waitUntil: "domcontentloaded" });
  await waitForMode(page, "human");
  record.checks.local_storage_persistence = "human";

  await page.goto(`${fileUrl}?view=ai`, { waitUntil: "domcontentloaded" });
  await waitForMode(page, "ai");
  record.checks.ai_url_mode = {
    visible_live_sections: await visibleCount(page, 'section[data-asi-live-section="true"]'),
    visible_human_blocks: await visibleCount(page, ".asi-human-only"),
    visible_core_claim_markers: await visibleCount(page, ".asi-core-claim-marker"),
    visible_support_boilerplate_phrases: await visibleCount(page, ".asi-support-boilerplate-ai"),
    visible_human_support_boundaries: await visibleCount(page, ".asi-support-boundary-human"),
    layout: await validateResponsiveLayout(page, pageId, "ai-url"),
    diagrams: await validateRenderedDiagrams(page, pageId, "ai-url"),
  };
  if (pageId === "intent-to-execution-contracts") {
    record.checks.intent_figure = await validateIntentFigure(page, fileUrl);
  }
  if (record.checks.ai_url_mode.visible_live_sections <= 0) throw new Error(`${pageId}: ?view=ai did not show live-only sections.`);
  if (record.checks.ai_url_mode.visible_human_blocks !== 0) throw new Error(`${pageId}: ?view=ai did not hide human bridge blocks.`);
  if (record.checks.ai_url_mode.visible_core_claim_markers <= 0) throw new Error(`${pageId}: ?view=ai did not show raw core claim markers.`);
  if (supportBoilerplate > 0 && record.checks.ai_url_mode.visible_support_boilerplate_phrases <= 0) throw new Error(`${pageId}: ?view=ai did not show repeated support boilerplate phrases.`);
  if (record.checks.ai_url_mode.visible_human_support_boundaries !== 0) throw new Error(`${pageId}: ?view=ai did not hide compact human evidence-boundary phrases.`);

  return record;
}

async function validateAppendixPage(page, fileUrl, pageId) {
  const record = { page_id: pageId, url: fileUrl, checks: {} };
  await page.goto(`${fileUrl}?view=human`, { waitUntil: "domcontentloaded" });
  await waitForMode(page, "human");
  await page.waitForSelector(".asi-reading-mode", { timeout: 5000 });
  const overlayPayload = await validateReaderOverlayPayload(page, pageId);
  const overlayRuntime = await validateReaderOverlayRuntime(page, pageId, overlayPayload);
  const status = await page.locator("[data-asi-reading-mode-status]").textContent();
  record.checks.human_url_mode = {
    reader_overlay_operations: overlayPayload.operations.length,
    reader_overlay_runtime: overlayRuntime,
    status_text: status || "",
    layout: await validateResponsiveLayout(page, pageId, "human"),
  };
  if (!(status || "").includes("Human view active.")) throw new Error(`${pageId}: Human view status text did not update.`);
  await page.locator('[data-asi-reading-choice="ai"]').click();
  await waitForMode(page, "ai");
  record.checks.ai_click_url = page.url();
  record.checks.ai_click_layout = await validateResponsiveLayout(page, pageId, "ai");
  if (!page.url().includes("view=ai")) throw new Error(`${pageId}: AI click did not update appendix URL mode.`);
  return record;
}

async function runBrowserValidation(playwright, args) {
  const before = inputSnapshot(args.site);
  const structure = loadJson("book_structure.json");
  const readerCrosswalk = loadJson("editions/reader_manuscript/current/conclusion_claim_crosswalk.json");
  const pageSelection = args.allChapters ? "all-chapters" : "sample";
  const pages = pagesForValidation(structure, args.allChapters);
  const readerPages = readerPagesForValidation(readerCrosswalk, args.allChapters);
  const viewports = viewportsForValidation(args.allViewports);
  const missing = pages
    .map((record) => renderedPath(args.site, record.sourceFile))
    .filter((htmlPath) => !fs.existsSync(htmlPath));
  if (missing.length) {
    throw new Error(`Rendered HTML is missing. Run quarto render --to html first. Missing: ${missing.join(", ")}`);
  }

  const browser = await launchChromium(playwright);
  const records = [];
  const readerRecords = [];
  let controlRecords = [];
  try {
    fs.mkdirSync(path.dirname(args.report), { recursive: true });
    const controlSample = pages.find((sample) => sample.kind === "chapter");
    if (controlSample) {
      controlRecords = await validateControlAccessibility(
        browser, pathToFileURL(renderedPath(args.site, controlSample.sourceFile)).href, args.report
      );
    }
    for (const viewport of viewports) {
      const page = await browser.newPage({ viewport: viewport.size });
      try {
        for (const sample of pages) {
          const htmlPath = renderedPath(args.site, sample.sourceFile);
          const fileUrl = pathToFileURL(htmlPath).href;
          const record =
            sample.kind === "chapter"
              ? await validateChapterPage(page, fileUrl, sample.id)
              : await validateAppendixPage(page, fileUrl, sample.id);
          record.viewport = viewport.name;
          record.viewport_size = viewport.size;
          records.push(record);
        }
        for (const unit of readerPages) {
          const readerPath = path.join(args.site, unit.public_path);
          if (!fs.existsSync(readerPath)) throw new Error(`Rendered Human Reader HTML is missing: ${readerPath}`);
          readerRecords.push(await validateReaderPage(page, pathToFileURL(readerPath).href, unit, viewport.name));
        }
      } catch (error) {
        const shot = path.join(path.dirname(args.report), `failure-${viewport.name}.png`);
        await page.screenshot({ path: shot }).catch(() => {});
        error.failure_screenshot = shot;
        throw error;
      } finally {
        await page.close();
      }
    }
  } finally {
    await browser.close();
  }

  if (JSON.stringify(inputSnapshot(args.site)) !== JSON.stringify(before)) {
    throw new Error("Browser inputs/site changed during checking; no current report can be certified.");
  }
  return {
    schema_version: "0.2",
    ...before,
    status: "pass",
    page_selection: pageSelection,
    viewport_selection: args.allViewports ? "all-viewports" : "desktop",
    viewports: viewports.map((viewport) => ({ name: viewport.name, ...viewport.size })),
    edition_control_accessibility: controlRecords,
    browser_version: browser.version(),
    site_dir: args.site,
    validated_pages: records,
    validated_reader_pages: readerRecords,
    // Backward-compatible alias for consumers created before --all-chapters.
    sampled_pages: records,
    non_claims: [
      "This browser smoke test validates rendered reading-mode interaction, Human Reader edition navigation, responsive layout fit, basic landmarks, and rendered Mermaid visibility only.",
      "It does not claim a major-version reader release, ebook, PDF, DOCX, audiobook, accessibility conformance, editorial approval, or support-state promotion exists.",
    ],
  };
}

function writeReport(reportPath, report) {
  ordinary(reportPath);
  fs.mkdirSync(path.dirname(reportPath), { recursive: true });
  const stage = `${reportPath}-stage-${crypto.randomBytes(12).toString("hex")}`;
  let descriptor;
  try {
    descriptor = fs.openSync(stage, "wx", 0o600);
    fs.writeFileSync(descriptor, `${JSON.stringify(report, null, 2)}\n`, "utf8");
    fs.fsyncSync(descriptor);
    fs.closeSync(descriptor);
    descriptor = undefined;
    ordinary(reportPath);
    fs.renameSync(stage, reportPath);
  } finally {
    if (descriptor !== undefined) fs.closeSync(descriptor);
    if (fs.existsSync(stage)) fs.unlinkSync(stage);
  }
}

(async () => {
  const args = parseArgs(process.argv);
  reportOutsideSite(args);
  const playwright = loadPlaywright(args.strict);
  if (!playwright) {
    const report = {
      schema_version: "0.2",
      status: args.strict ? "fail" : "skipped",
      reason: args.strict ? "Locked Playwright is unavailable or mismatched; run npm ci --ignore-scripts --prefix ci/browser." : "Playwright is not available in the current Node environment.",
    };
    writeReport(args.report, report);
    console.log(`Live Human view browser validation ${args.strict ? "failed" : "skipped"}: ${report.reason}`);
    process.exit(args.strict ? 1 : 0);
  }

  try {
    const report = await runBrowserValidation(playwright, args);
    writeReport(args.report, report);
    console.log(
      `Live/Reader browser validation passed: ${report.validated_pages.length} technical and ${report.validated_reader_pages.length} reader page-view pairs exercised (${report.page_selection}, ${report.viewport_selection}).`
    );
  } catch (error) {
    const message = error && error.stack ? error.stack : String(error);
    writeReport(args.report, {
      schema_version: "0.2",
      status: "fail",
      error: message,
      failure_screenshot: error.failure_screenshot || null,
    });
    const unavailable = /Executable doesn't exist|browserType\.launch|Host system is missing dependencies|install-deps/i.test(message);
    if (unavailable && !args.strict) {
      console.log(`Live Human view browser validation skipped: ${message.split("\n")[0]}`);
      process.exit(0);
    }
    console.error("Live Human view browser validation failed:");
    console.error(message);
    process.exit(1);
  }
})();
