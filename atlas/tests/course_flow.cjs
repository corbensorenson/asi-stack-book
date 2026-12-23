const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright'),{execFileSync}=require('child_process');
const [base,root,out]=process.argv.slice(2);
const {courses}=JSON.parse(fs.readFileSync(root+'/explore/courses.json'));
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
 const p=await browser.newPage({viewport:{width:390,height:844}}),errors=[];
 p.setDefaultTimeout(6000);
 p.on('pageerror',e=>errors.push(e.message));
 await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
 for(const [name,course] of Object.entries(courses)){
   for(const f of course.pages){
     const text=fs.readFileSync(root+f,'utf8');
     assert.match(text,/class="u-course"/);assert.match(text,/Where I went wrong/);
   }
   await p.goto(new URL(course.guide,base).href);
   const first=p.locator('.u-course').last().getByText('Start',{exact:true});
   await first.click();
   const location=p.url();assert.match(location,/how-neural-networks-learn|from-prompt-to-prediction/);
   await p.locator('#course-done').click();
   await p.locator('.u-course a').first().click();
   await p.getByText('Resume lesson 1',{exact:true}).click();
   assert.equal(p.url(),location);assert.match(await p.locator('.course-state').innerText(),/1 of/);
   await p.getByText('Where I went wrong',{exact:true}).click();
   await p.locator('section:target').first().waitFor();
   await p.goto(location);await p.locator('.u-course').first().getByText('Capstone').click();
   assert.ok(new URL(p.url()).hash);await p.locator('section:target').first().waitFor();
   console.log(name,course.pages.length,'routes, completion, recovery, resume and capstone');
 }
 await p.goto(base+'explore/paths/');
 for(const [id,input,value] of [['builder','retention','full'],['researcher','menu','8']]){
   const form=p.locator('#'+id+'-try');
   await form.locator('[name=prediction]').fill('Private prediction marker');
   await form.locator('.primary').click();
   const before=await form.locator('output').innerText();
   await form.locator('[name='+input+']').selectOption(value);
   await form.locator('.primary').click();
   assert.notEqual(await form.locator('output').innerText(),before);
   const [d]=await Promise.all([p.waitForEvent('download'),form.locator('.export').click()]);
   const file=out+'/'+id+'.json';await d.saveAs(file);
   assert.ok(!fs.readFileSync(file,'utf8').includes('Private prediction marker'));
   console.log(execFileSync('python3',['-ISB','paths.py','--verify',file],{cwd:root+'/explore'}).toString());
 }
 assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
