// Use a precommitted set of destinations. No alternate-answer expansion.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const [folder,panel]=process.argv.slice(2);
const cache=new Map(),get=file=>{
 if(!cache.has(file))cache.set(file,JSON.parse(fs.readFileSync(path.join(folder,file))));
 return cache.get(file);
};
const rank=new Function('addresses',fs.readFileSync(path.join(__dirname,'../web/rank.js'),'utf8')+'\nreturn wordIndex;')(async()=>[]);
(async()=>{
 const questions=fs.readFileSync(panel,'utf8').trim().split('\n').map(line=>line.split('\t'));
 let top=0,ten=0,empty=0;
 for(const [q,want] of questions){
   const {rows}=await rank.ranked(q,get);
   const pages=rows.map(x=>x[2].split('#')[0]);
   assert.equal(pages.length,new Set(pages).size);
   const at=pages.indexOf('/'+want.replace(/\.qmd$/,'.html'))+1;
   top+=at===1;ten+=at>0&&at<=10;empty+=!pages.length;
   if(rows.length)assert.equal((await rank.passage(rows[0][0],get)).url,rows[0][2]);
   console.log([q,want,at||'miss',pages[0]||'empty'].join('\t'));
 }
 console.error({n:questions.length,top,ten,empty});
 assert.equal((await rank.ranked('"fictitiousnonce9184"',get)).rows.length,0);
})();
