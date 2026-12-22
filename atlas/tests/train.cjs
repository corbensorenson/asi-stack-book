// Public exercise checks only. Each run uses fresh local browser contexts.
const fs=require('node:fs'), path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('playwright');
const [base,dir]=process.argv.slice(2);
assert.equal(new URL(base).hostname,'127.0.0.1');
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
  const errors=[], packets=[];
  const open=async (width,js=true)=>{
    const p=await browser.newPage({viewport:{width,height:844},javaScriptEnabled:js,permissions:['clipboard-read','clipboard-write']});
    p.setDefaultTimeout(4000);
    p.on('pageerror',e=>errors.push(e.message));
    await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
    return p;
  };
  try{
    for (const width of [390,1366]){
      const p=await open(width);
      await p.goto(base);
      await p.locator('.u-primary').click();
      assert.equal(p.url(),base+'explore/train/');
      await p.evaluate(()=>document.fonts.ready);
      await p.screenshot({path:path.join(dir,'predict-'+width+'.png')});
      const run=p.getByRole('button',{name:'Run both clerks'});
      await run.click();
      assert(await p.locator('#outcomes').isHidden());
      const input=p.locator('#label');
      await p.locator('input[value=different]').check();
      for (const value of ['','0','17','42','1000','1.5']) {
        await input.fill(value); await run.click();
        assert(await p.locator('#outcomes').isHidden(),value);
        assert(await input.evaluate(e=>!e.validity.valid));
      }
      for(const [day,n,expected] of [['Thursday',8,'Keep'],['Thursday',999,'Rebook'],['Friday',1,'Rebook'],['Friday',43,'Keep']]){
        if(day==='Friday'&&n===1)await p.click('#next-day');
        await input.fill(String(n));
        await p.locator('input[value=different]').check();
        await run.click();
        assert.match(await p.locator('#decisions tr:last-child td:last-child').innerText(),new RegExp(expected));
        assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        if(n===8){
          await p.screenshot({path:path.join(dir,'result-'+width+'.png')});
          await p.click('#save-ticket');
          await p.getByText('Saved to your notebook on this device.').waitFor();
          await p.click('#copy-run');
          const url=await p.evaluate(()=>navigator.clipboard.readText());
          assert(!/prediction|notes|different/.test(url));
          const q=await open(width);
          await q.goto(url);assert.equal(await q.locator('#label').inputValue(),'8');
          assert(await q.locator('#outcomes').isHidden());await q.close();
        }
        const [download]=await Promise.all([p.waitForEvent('download'),p.click('#export-run')]);
        const packet=JSON.parse(fs.readFileSync(await download.path()));
        assert.equal(packet.label,n);assert.equal(packet.day,day);
        packets.push(packet);
      }
      await p.click('#cite-ticket');
      const cite=await p.evaluate(()=>navigator.clipboard.readText());
      const src=packets.at(-1).citation;
      assert(cite.includes(src.section)&&cite.includes(src.edition)&&cite.includes(src.url));
      await p.click('button[type=reset]');
      assert(await p.locator('#outcomes').isHidden());
      assert.equal(await input.inputValue(),'8');
      await p.locator('a[href$="#booking-key"]').click();
      await p.locator('#booking-key').waitFor();
      assert.equal(p.url(),new URL(src.url,base).href);
      console.log(width,'first click, invalid labels, 4 runs, share, save, cite, reset, passage OK');
      await p.close();
    }
    const p=await open(390,false);
    await p.goto(base+'explore/train/');
    await p.locator('#worked summary').click();
    assert(await p.locator('#worked .board').isVisible());
    assert(await p.locator('#predict').isHidden());
    fs.writeFileSync(path.join(dir,'packets.json'),JSON.stringify(packets));
    assert.deepEqual(errors,[]);
    console.log('Static worked table, clean browser, 8 exports OK');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
