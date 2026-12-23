// Operate the private reading profile by keyboard alone. Check real reading order separately.
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const base=process.argv[2];
assert.match(base,/^http:\/\/127\.0\.0\.1:\d+\/$/);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
 for(const width of [390,1366]){
 const p=await b.newPage({viewport:{width,height:850},reducedMotion:'reduce'});
 const faults=[];p.on('pageerror',e=>faults.push(e.message));
 await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
 p.setDefaultTimeout(6000);
 const press=k=>p.keyboard.press(k);
 async function tab(css,text){
   for(let i=0;i<50;i++){
    const active=await p.evaluate(([sel,text])=>{
     const a=document.activeElement;
     if(!a.matches(sel)||text&&!a.innerText.includes(text))return null;
     const r=a.getBoundingClientRect(),s=getComputedStyle(a);
     return [a.matches(':focus-visible'),r.width>0&&r.height>0,s.outlineStyle,s.outlineWidth];
    },[css,text]);
    if(active){assert.ok(active[0]&&active[1]&&active[2]!=='none'&&parseFloat(active[3])>0,css);console.log(width,css,i,active.join(' '));return}
    await press('Tab');
   }
   throw Error('Cannot reach '+css+' from '+p.url());
 }
 await p.goto(base);
 await tab('.u-menu summary');await press('Enter');await p.waitForSelector('.u-menu[open]');
 await press('Tab');await press('Escape');assert(await p.locator('.u-menu summary').evaluate(e=>e===document.activeElement&&!e.parentNode.open));
 await tab('.u-primary');await press('Enter');await p.waitForURL('**/explore/train/');
 await tab('#label');await press('ControlOrMeta+a');await press('8');await press('Tab');await press('ArrowDown');
 assert(await p.locator('[value=different]').isChecked());
 await tab('form button','Run both');await press('Enter');await p.waitForSelector('#outcomes');
 await tab('#save-ticket');await press('Enter');await p.locator('#trip-message').filter({hasText:'Saved'}).waitFor();
 await p.goto(base+'explore/search/');await tab('#question');await p.keyboard.type('verification');await press('Enter');
 await p.waitForSelector('#hits h2 a');await tab('#hits h2 a');await press('Enter');await p.waitForURL(u=>u.pathname!='/explore/search/');
 await p.goto(base+'chapters/asi-is-a-stack-not-a-model.html');
 await p.waitForFunction(()=>document.querySelector('#reading-tools button'));
 await tab('.u-skip');await press('Enter');await p.waitForURL(u=>u.hash==='#quarto-document-content');
 if(!await p.locator('#reading-tools button').first().isVisible()){await tab('.atlas-reader summary');await press('Enter')}
 await tab('#reading-tools button','Saved passages');await press('Enter');await p.waitForSelector('dialog[open]');
 assert(await p.evaluate(()=>document.activeElement.closest('dialog')!==null));await press('Escape');
 await p.waitForSelector('dialog[open]',{state:'hidden'});assert(await p.evaluate(()=>document.activeElement.innerText==='Saved passages'));
 await p.goto(base+'architecture/#compare');await tab('#save-pair');await press('Enter');
 await p.locator('#pair-status').filter({hasText:'Saved'}).waitFor();
 assert.deepEqual(faults,[]); console.log(width,'all keyboard tasks passed');await p.close();
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
