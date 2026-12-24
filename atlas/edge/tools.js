// Shared read-only research operations. Only generator-owned IDs resolve to resources.
const operations={
  search:[trustedEdition.reading?'Ask a question, quote a phrase or look up an exact book ID.':'Find a lesson or identify missing evidence',{query:'string'}],
  passage:['Read one public passage by volume and heading ID',{id:'string'}],
  inspect_claim:['Read the qualification and next test of a claim, study or forecast',{id:'string'}],
  trace_correction:['Trace a claim or decision by id. Omit id for the baseline correction.',{}],
  compare_checkpoints:['Compare distinct checkpoints at an explicit retention and token budget',{first:'string',second:'string',tokens:'integer',retention:'string'}],
  validate_result:['Verify an evidence-1 packet or recompute a public architecture/2 result',{scenario:'object'}],
  prepare_replay:['Get the exact public replay path and digest by filename or path',{id:'string'}],
};
const descriptions=Object.entries(operations).map(([name,[description,fields]])=>{
  const properties={revision:{type:'string',description:'Full book commit from search'}};
  for(const [k,type]of Object.entries(fields))properties[k]={type};
  if(name==='search')properties.offset={type:'integer',minimum:0};
  const required=Object.keys(properties).filter(k=>!['revision','offset'].includes(k)||name!=='search');
  if(name==='trace_correction')properties.id={type:'string'};
  return {name,description,inputSchema:{type:'object',properties,additionalProperties:false,required},annotations:{readOnlyHint:true,destructiveHint:false}};
});
async function research(name,args,book,read){
  const spec=descriptions.find(x=>x.name===name)?.inputSchema;
  if(!spec)throw Error('Unsupported operation');
  if(name!=='search'&&!args?.revision)throw Error('Revision mismatch');
  if(!args||spec.required.some(k=>!Object.hasOwn(args,k))||Object.keys(args).some(k=>!Object.hasOwn(spec.properties,k)))throw Error('Unknown operation or parameters');
  for(const [k,v]of Object.entries(args)){
    const t=spec.properties[k].type;
    if(t==='integer'?!Number.isInteger(v):typeof v!==t||!v||t==='string'&&v.length>320)throw Error('Invalid arguments');
  }
  if((name!=='search'||args.revision!==undefined)&&args.revision!==book)throw Error('Revision mismatch');
  if(!/^[0-9a-f]{40}$/.test(book))throw Error('Revision mismatch');
  let bytes=0,requests=0;
  const expires=Date.now()+12000;
  // A query may revisit a bucket for a title, a quote and a follow-up
  // match. Share its read within this call only. Verify every use.
  const reads=new Map();
  const get=path=>verifiedRead(path,book,file=>{
    if(!reads.has(file))reads.set(file,Promise.resolve(read(file)).then(data=>{
      bytes+=data.byteLength;requests++;
      if(bytes>8000000||requests>256||Date.now()>expires)throw Error('Transport failure');
      return data;
    }));
    return reads.get(file);
  });
  const local=path=>get('explore/'+path);
  const answer=(source,record,limit,next)=>({revision:book,source,record,limit,next,bytes,requests});
  const metadata=([alias,title,url,kind,hint,op,id=alias,notes])=>({id,title,url,kind,
    ...((kind==='Passage'||kind==='Essay')&&notes?{disclosures:notes.map(([title,key])=>({title,url:url.split('#')[0]+'#'+key}))}:{}),
    ...(['Passage','Activity'].includes(kind)&&url.endsWith('--worked')?{section_url:url.slice(0,-8)}:{}),
    edition:book,provenance:'Reviewed book directory',
    evidence:'Discovery lead. Follow the record to check support.',scope:hint||'Bibliographic or reading lead only.',operation:op||'passage',
    follow:{name:op||'passage',arguments:{revision:book,id}}});
  if(name==='search'){
    const q=args.query.trim();
    if(!q)throw Error('Invalid arguments');
    const d=trustedEdition.reading?{lessons:{}}:await local('seek.json');
    const {gap,rows,why}=trustedEdition.reading
      ? await wordIndex.ranked(q,local)
      : await resolveQuery(q,d,local);
    const start=args.offset??0;
    if(start<0||start&&start>=rows.length)throw Error('Invalid arguments');
    const matches=rows.slice(start,start+20).map(r=>({...metadata(r),signal:why,lesson:d.lessons[r[0]]}));
    return {...answer(matches[0]?.url||'/agent-index.json',matches,gap||(matches.length?'Leads only. Read the source before citing.':'No matching record.'),'Follow a result with the indicated revision.'),total:rows.length,nextOffset:rows.length>start+20?start+20:null};
  }
  if(name==='passage'&&args.id.startsWith('text:')){
    const row=await wordIndex.passage(args.id,local);
    return answer(row.url,row,'Search transcript. Check equations and tables in the original.','Read the linked section before citing.');
  }
  if(name==='passage'||name==='inspect_claim'){
    const rows=await addresses(args.id,local);
    if(!rows.length)throw Error('Missing record');
    if(rows.length>1)throw Error('Ambiguous record');
    const info=metadata(rows[0]),{id,url,kind}=info;
    if(name==='inspect_claim'&&!['Study','Claim','Forecast'].includes(kind))throw Error('Unsupported operation');
    if(kind==='Passage'){
      if(!/^[a-z0-9_-]+#[a-z0-9_.-]+$/i.test(id))throw Error('Missing record');
      const file='agent/sections/'+id.replace('#','/')+'.json';
      const d=await get(file);
      if(!d.url.endsWith(url))throw Error('Changed input');
      const citation=trustedEdition.library?(await local('citations/'+id.split('#')[0]+'.json')).records[id.split('#')[1]]:undefined;
      return answer(url,{...info,citation,heading:d.heading,excerpt:d.text.slice(0,2000),truncated:d.text.length>2000,
        continuation:'/'+file,tables:d.tables?.length||0},'Excerpt. Check the complete packet for tables and conditions.','Read the linked heading before citing.');
    }
    if(['Study','Forecast','Claim'].includes(kind)){
      const key=id.replace(/^(study|claim):/,'');
      const reviewed=url.startsWith('/products/evidence-registry/claim-citations.html#');
      const doc=await local(reviewed?'reviews.json':kind==='Claim'?'claims.json':'frontier.json');
      const record=doc.records.find(d=>d.id===key);
      if(record){
        const packet=record.finding&&(reviewed||kind!=='Claim')?await local('evidence-'+key+'.json'):undefined;
        return answer(record.source,{...info,...record,id,packet},record.limit,record.next);
      }
    }
    if(kind==='Source'&&trustedEdition.library){
      const source=(await local('sources/'+bucket(id.slice(7))+'.json')).entries[id.slice(7)];
      if(!source)throw Error('Missing record');
      return answer(url,{...info,source},source.status,'Read the listed uses and check their limits.');
    }
    if(kind==='Evidence passage'&&id.startsWith('reading:')){
      const key='evidence_passage:'+id.slice(8);
      const entry=(await local('records/'+bucket(key)+'.json')).entries[key];
      if(entry.node.id!==key||'/'+entry.node.url!==url)throw Error('Changed input');
      return answer(url,{...info,...entry,excerpt:entry.node.summary,continuation:url},
                    info.scope,'Read the linked passage and check its scope.');
    }
    if(kind==='Kit'){
      const item=(await local('downloads.json')).records.find(x=>'kit:'+x.anchor.slice(5)===id);
      if(!item)throw Error('Missing record');
      return answer(url,{...info,...item,id},'A file check verifies packaging or syntax only.','Check the digest before opening the files.');
    }
    if(kind==='Guide'){
      const record=await local('guides/'+id.slice(6)+'.json');
      return answer(url,{...info,...record},record.limit,'Use passage on a source ID for its text.');
    }
    if(kind==='Evidence passage'&&id.startsWith('registry:')){
      const item=(await local('records/'+bucket(id)+'.json')).entries[id];
      if(item.id!==id||item.continuation!==url)throw Error('Wrong evidence section');
      return answer(url,{...info,...item},item.limit,'Open the full section and check its scope before citing.');
    }
    if(kind==='Essay'||kind==='Activity')return answer(url,info,info.scope,'Open the named section.');
    if(id.includes(':')){
      const graph=await local('records/'+bucket(id)+'.json'),entry=graph.entries[id];
      if(!entry)return answer(url,info,'Directory record only. No graph payload for this alias.','Follow the indicated location.');
      const excerpt=entry.node.summary||entry.node.title;
      return answer(url,{...info,...entry,excerpt,continuation:entry.node.url?'/'+entry.node.url:url},entry.node.limit||entry.node.state||'Graph relationships locate evidence. They do not establish the claim.','Follow the typed relationships in the linked graph.');
    }
    return answer(url,info,info.scope,'Open the indicated section for full detail.');
  }
  if(name==='trace_correction'){
    const f=await local('frontier.json');
    const id=args.id??'atlas-corrected-decision';
    const changes=f.changes.filter(c=>[c.previous,c.current].includes(id));
    const reviews=args.id?(await local('reviews.json')).records.filter(r=>r.finding&&
      [r.id,'claim:'+r.id,r.event,r.source,r.citation].includes(id)):[];
    if(changes.length+reviews.length>1)throw Error('Ambiguous record');
    if(reviews.length){
      const r=reviews[0];
      return answer(r.source,{history:[{id:r.event,state:r.recorded,scope:r.recorded_scope,sha256:r.original_sha256},r],
        change:{previous:r.event,current:r.id,type:r.decision}},r.limit,r.next);
    }
    if(!changes.length)throw Error('Missing record');
    const [change]=changes,history=[change.previous,change.current].map(key=>{
      const matches=f.records.filter(r=>r.id===key);
      if(matches.length!==1)throw Error('Changed input');
      return matches[0];
    });
    const current=history[1];
    return answer(current.source,{history,change},current.limit,current.next);
  }
  if(name==='validate_result'&&args.scenario.schema==='asi-stack/evidence-1'){
    const s=args.scenario;
    const conflict='Evidence conflict. Check release, study, arm, scope and quotation.';
    if(s.book!==book)throw Error('Revision mismatch');
    if(typeof s.id!=='string'||!/^[a-z0-9_.-]{1,240}$/i.test(s.id))throw Error(conflict);
    const expected=await local('evidence-'+s.id+'.json');
    function equal(a,b){
      if(a===b)return true;
      if(!a||!b||typeof a!=='object'||typeof b!=='object'||Array.isArray(a)!==Array.isArray(b))return false;
      return Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&equal(a[k],b[k]));
    }
    if(!equal(expected,s))throw Error(conflict);
    return answer(expected.source,expected,expected.boundary,expected.next);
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
  }catch(e){
    const reason=['Evidence conflict. Check release, study, arm, scope and quotation.','Revision mismatch','Missing record','Transport failure','Changed input','Unsupported operation','Ambiguous record','Invalid arguments'].includes(e.message)?e.message:
      (params?.name==='validate_result'||params?.name==='compare_checkpoints'?'Invalid scenario':'Unsupported operation');
    return result({isError:true,content:[{type:'text',text:reason}]});
  }
}
