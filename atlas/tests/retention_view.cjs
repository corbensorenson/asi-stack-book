// Verify both the worked link and a return to an unspoiled exercise.
const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const base = process.argv[2];
assert.equal(new URL(base).hostname, '127.0.0.1');

(async () => {
  const browser = await chromium.launch({executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.route('**/*', r => r.request().url().startsWith(base) ? r.continue() : r.abort());
    const url = base+'explore/gemma/';
    await page.goto(url);
    const calculation = page.locator('#calculation');
    assert.equal(await calculation.evaluate(el => el.open), false);
    await page.goto(url+'#calculation');
    await page.waitForFunction(() => document.querySelector('#calculation').open);
    const explanation = await calculation.innerText();
    for (const phrase of ['five local blocks and one global block', '8,192-token sequence',
                          '8 KV heads × 256', '1 KV head × 512', '512 to 128 MiB', '600 MiB budget']) {
      assert.ok(explanation.includes(phrase), phrase);
    }
    const bill = page.locator('#bill');
    assert.match(await bill.innerText(), /832 and 448 MiB .*only Gemma 4 fits/);
    await page.locator('#all-tokens').check();
    assert.match(await bill.innerText(), /3,072 and 2,688 MiB .*neither fits/);
    assert.equal(new URL(await page.locator('#launch').evaluate(a => a.href)).searchParams.get('retention'), 'full');
    await page.goBack();
    await page.waitForFunction(() => !document.querySelector('#calculation').open);
    await page.goto('about:blank');
    await page.goto(url+'#calculation');
    assert.equal(await calculation.evaluate(el => el.open), true);
    const essay = base+'architecture/index.html';
    await page.goto(essay+'#can-the-same-diagram-use-a-different-cache');
    const branch = page.locator('#branches');
    assert.equal(await branch.evaluate(el => el.open), false);
    await page.goto(essay+'#branches');
    await page.waitForFunction(() => document.querySelector('#branches').open);
    const reasoning = await branch.innerText();
    for (const term of ['reconstruct both uses', '128 MiB term would fall to 64',
                        'rotates the key', 'value separately']) assert.ok(reasoning.includes(term), term);
    await page.goBack();
    await page.waitForFunction(() => !document.querySelector('#branches').open);
    await page.goto('about:blank');
    await page.goto(essay+'#branches');
    assert.equal(await branch.evaluate(el => el.open), true);
    assert.deepEqual(errors, []);
    console.log('Bounded and full retention, launch state, return to practice and direct entry passed');
  } finally {
    await browser.close();
  }
})().catch(e => {console.error(e); process.exitCode = 1});
