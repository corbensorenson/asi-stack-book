const fs=require('node:fs'),path=require('node:path');
const root=process.argv[2];
const read=async file=>new Uint8Array(fs.readFileSync(path.join(root,file)));
const book=JSON.parse(fs.readFileSync(path.join(root,'agent-index.json'))).source_commit;
const body=JSON.parse(fs.readFileSync(0,'utf8'));
rpc(body,book,read).then(x=>console.log(JSON.stringify(x))).catch(()=>{process.exitCode=1});
