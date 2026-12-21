// Shared read-only research operations. Only generator-owned IDs resolve to resources.
const operations={
  search:['Find a lesson or identify missing evidence',{query:'string'}],
  passage:['Read one public passage by volume and heading ID',{id:'string'}],
  inspect_claim:['Read the qualification and next test of a claim, study or forecast',{id:'string'}],
  trace_correction:['Trace the original and revised Atlas decision',{}],
  compare_checkpoints:['Compare distinct checkpoints at an explicit retention and token budget',{first:'string',second:'string',tokens:'integer',retention:'string'}],
  validate_result:['Recompute a public architecture/2 result',{scenario:'object'}],
  prepare_replay:['Get the exact public replay path and digest by filename or path',{id:'string'}],
};
const descriptions=Object.entries(operations).map(([name,[description,fields]])=>{
  const properties={revision:{type:'string',description:'Full book commit from search'}};
  for(const [k,type]of Object.entries(fields))properties[k]={type};
  return {name,description,inputSchema:{type:'object',properties,additionalProperties:false,required:Object.keys(properties).filter(k=>k!=='revision'||name!=='search')},annotations:{readOnlyHint:true,destructiveHint:false}};
});
async function research(name,args,book,read){
  const spec=descriptions.find(x=>x.name===name)?.inputSchema;
  if(!spec||!args||spec.required.some(k=>!Object.hasOwn(args,k))||Object.keys(args).some(k=>!Object.hasOwn(spec.properties,k)))throw Error('Unknown operation or parameters');
  for(const [k,v]of Object.entries(args)){
    const t=spec.properties[k].type;
    if(t==='integer'?!Number.isInteger(v):typeof v!==t||!v||t==='string'&&v.length>320)throw Error('Invalid arguments');
  }
  if((name!=='search'||args.revision!==undefined)&&args.revision!==book)throw Error('Revision mismatch');
  let bytes=0,requests=0;
  const get=async path=>{
    const data=await read(path);bytes+=data.byteLength;requests++;
    const d=JSON.parse(new TextDecoder().decode(data));
    if((d.source_commit||d.book||book)!==book)throw Error('Changed input');
    return d;
  };
  const answer=(source,record,limit,next)=>({revision:book,source,record,limit,next,bytes,requests});
  if(name==='search'){
    const d=await get('explore/seek.json'),q=args.query.trim(),{gap,targets=[]}=investigate(q,d);
    const exact=r=>[r[0],r[1]].some(s=>s.toLowerCase()===q.toLowerCase());
    let rows=d.quick.filter(exact);
    if(!rows.length)rows=targets.map(k=>d.quick.find(x=>x[0]===k)).filter(Boolean);
    if(!gap&&!rows.length)rows=(await get('explore/directory.json')).rows.filter(exact);
    const matches=rows.slice(0,3).map(([id,title,url,kind])=>({id,title,url,kind,lesson:d.lessons[id]}));
    return answer(matches[0]?.url||'/agent-index.json',matches,gap||(matches.length?'Leads only. Read the source before citing.':'No matching record.'),'Use the scoped ID or exact URL.');
  }
  if(name==='passage'){
    if(!/^[a-z0-9_-]+#[a-z0-9_.-]+$/i.test(args.id))throw Error('Use volume#heading');
    const d=await get('agent/sections/'+args.id.replace('#','/')+'.json');
    return answer(d.url,{heading:d.heading,excerpt:d.text.slice(0,2000)},'Excerpt. Check the full passage for tables and conditions.','Inspect the connected claim.');
  }
  if(name==='inspect_claim'||name==='trace_correction'){
    const f=await get('explore/frontier.json');
    if(name==='trace_correction')return answer(f.records[1].source,{history:f.records.slice(0,2),change:f.changes[0]},f.records[1].limit,f.records[1].next);
    const d=f.records.find(x=>x.id===args.id)||(await get('explore/claims.json')).records.find(x=>x.id===args.id);
    if(!d)throw Error('No such claim or study');
    return answer(d.source,d,d.limit,d.next);
  }
  if(name==='prepare_replay'){
    const d=(await get('explore/downloads.json')).records.filter(x=>x.path===args.id||x.title===args.id);
    if(d.length!==1)throw Error('Use one exact replay path');
    const {path,sha256,bytes:size,check,guide,route}=d[0];
    return answer(route,{path,sha256,size,check,guide},'Offline only. A valid archive does not establish the finding.','Check SHA-256, then follow the enclosed guide.');
  }
  const calc=calculator(await get('explore/calculator.json'));
  const c=name==='compare_checkpoints'?calc.verify(calc.comparison([args.first,args.second],args.tokens,args.retention)):calc.verify(args.scenario);
  return answer('/architecture/#compare',c,c.unsupported,'Verify with compare.py --verify comparison.json');
}
async function rpc(body,book,read){
  const {id,method,params}=body;
  const result=value=>({jsonrpc:'2.0',id,result:value});
  if(method==='server/discover')return result({supportedVersions:['2026-07-28'],capabilities:{tools:{}},serverInfo:{name:'asi-stack',version:book}});
  if(method==='initialize')return result({protocolVersion:'2025-03-26',capabilities:{tools:{}},serverInfo:{name:'asi-stack',version:book}});
  if(method==='tools/list')return result({tools:descriptions});
  if(method!=='tools/call')return {jsonrpc:'2.0',id,error:{code:-32601,message:'Read-only operation unavailable'}};
  try{
    const text=JSON.stringify(await research(params.name,params.arguments,book,read));
    if(text.length>62000)throw Error();
    return result({content:[{type:'text',text}]});
  }catch{return result({isError:true,content:[{type:'text',text:'Request rejected. Check the revision, exact ID, assumptions and saved calculation.'}]})}
}
