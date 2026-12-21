const fs=require('fs'),vm=require('vm'),root=process.argv[2]+'/explore/',ctx={};
vm.runInNewContext(fs.readFileSync(root+'calculator.js','utf8'),ctx);
const data=JSON.parse(fs.readFileSync(root+'calculator.json')),api=ctx.calculator(data),rows={};
const ids=data.models.map(r=>r.id);
for(const [i,a] of ids.entries()) for(const b of ids.slice(i+1))for(const policy of ['bounded','full']){
 const x=api.comparison([a,b],8192,policy,{});
 rows[[a,b,policy].join('|')]=x.rows.map(r=>[r.blocks,r.applications,r.kv_bytes,r.ffn_stored,r.ffn_selected]);
}
console.log(JSON.stringify(rows));
