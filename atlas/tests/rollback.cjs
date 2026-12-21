// Switch only a private, process-local server between two already verified disk trees.
const {chromium}=require('playwright'),http=require('http'),path=require('path'),fs=require('fs'),assert=require('node:assert/strict'),crypto=require('crypto');
const [old,root,out]=process.argv.slice(2);
const sha=data=>crypto.createHash('sha256').update(data).digest('hex');
const dirs=[old,root],versions=dirs.map(d=>sha(fs.readFileSync(path.join(d,'explore/manifest.json'))));
let active=0,insert=false;const log=[];
function activate(i,id){
 assert.equal(versions[i],id);active=i;log.push(id);
}
const server=http.createServer((req,res)=>{
 if(req.method!=='GET'){res.writeHead(405);return res.end()}
 const p=decodeURIComponent(new URL(req.url,'http://localhost').pathname.slice(1));
 if(p.split('/').includes('..')){res.writeHead(400);return res.end()}
 const key=p.endsWith('/')||!p?p+'index.html':p;
 const file=path.join(dirs[active],key);
 if(!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404);return res.end()}
 const types={'.html':'text/html','.js':'application/javascript','.css':'text/css','.json':'application/json'};
 res.writeHead(200,{'content-type':(types[path.extname(key)]||'application/octet-stream')+'; charset=utf-8','cache-control':'no-store'});
 if(insert&&key.endsWith('.html'))return res.end(fs.readFileSync(file,'utf8').replace('</head>','<script>window.fixture=true</script></head>'));
 fs.createReadStream(file).pipe(res)
});
(async()=>{
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const base='http://127.0.0.1:'+server.address().port+'/';
 const b=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
 try{
 const ctx=await b.newContext();ctx.setDefaultTimeout(6000);
 const check=async i=>assert.equal(sha(await (await ctx.request.get(base+'explore/manifest.json')).body()),versions[i]);
 const note=await ctx.newPage(),reader=await ctx.newPage();
 const location='reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#parameter-history-reader';
 await reader.goto(base+location);await reader.waitForSelector(':target');
 await note.goto(base+'explore/notebook/?id=atlas-original-proceed-decision');
 await note.locator('#fields textarea').first().fill('Synthetic historical investigation');
 await note.click('#note button.primary');await note.waitForSelector('#shelf button');
 await check(0);assert.throws(()=>activate(1,'incomplete'));await check(0);
 const activeSearch=await ctx.newPage();await activeSearch.goto(base+'explore/search/');
 activate(1,versions[1]);await check(1);await note.reload();await note.waitForSelector('#repair');await note.click('#repair');await note.waitForSelector('#shelf button');
 await note.click('#fresh');await note.locator('#fields textarea').first().fill('Synthetic current investigation');
 await note.click('#note button.primary');await note.locator('#shelf button').nth(1).waitFor();
 const p=await ctx.newPage();
 for(const flag of [false,true]){
   insert=flag;await p.goto(base+'explore/search/');assert.equal(await p.evaluate(()=>!!window.fixture),flag);
   await p.fill('#question','parity-start');await p.click('#ask button');await p.waitForSelector('#hits a');
   assert.ok((await p.locator('#hits h2 a').first().getAttribute('href')).endsWith('#parity-start'))
 }
 insert=false;await p.reload();await p.goto(base+'explore/search/');
 activate(0,versions[0]);await check(0);await reader.reload();assert.equal(reader.url(),base+location);
 await p.fill('#question','parity-start');await p.click('#ask button');await p.waitForSelector('#search-status:text("unavailable")');
 const fresh=await ctx.newPage();await fresh.goto(base+'explore/notebook/');await fresh.waitForSelector('#shelf button');
 assert.equal(await fresh.locator('#shelf button').count(),1);
 assert.equal(await note.locator('#shelf button').count(),2);
 for(const i of [0,1]){
   if(i)activate(1,versions[1]);await check(i);
   const kit='experiments/last_shift/last_shift.zip';
   assert.equal(sha(await (await ctx.request.get(base+kit)).body()),sha(fs.readFileSync(path.join(dirs[i],kit))));
   const cli=path.join(dirs[0],'products/evidence-registry/read_book.py');
   // Local file lookup avoids blocking the event loop that owns the HTTP harness.
   const d=JSON.parse(require('child_process').execFileSync('python3',['-ISB',cli,'--base',require('url').pathToFileURL(dirs[i]).href+'/','--find','parameter-history','--brief']));
   assert.ok(JSON.stringify(d).includes('parameter-history'));
 }
 await note.goto(base+'explore/notebook/');await note.locator('#shelf button').nth(1).waitFor();
 assert.ok((await note.innerText('#shelf')).includes('Synthetic current'));
 await reader.reload();await reader.waitForSelector(':target');await note.screenshot({path:out+'/restored.png'});
 assert.equal(active,1);console.log(JSON.stringify({scope:'isolated loopback',transitions:log,retained:2,legacy:1,installations:0}));
 }finally{await b.close();server.close()}
})().catch(e=>{server.close();console.error(e);process.exitCode=1});
