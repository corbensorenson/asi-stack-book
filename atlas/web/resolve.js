 const key=t=>t.normalize('NFKC').toLowerCase().match(/\d+(?:\.\d+)?|\p{L}+/gu)?.join(' ')||'';
 const tokens=t=>new Set(t.split(' '));
 const hit=(terms,s)=>s.split(' ').some(w=>terms.has(w));
 function investigate(query,d){
   const raw=key(query),literal=tokens(raw),terms=tokens(raw),has=s=>hit(terms,s);
   if(has('unbeatable superintelligence superintelligent outperforming') || (has('always universal')&&has('beat prove guaranteed')))return {gap:'No universal performance or intelligence threshold is established.'};
   if(has('latency speed fastest throughput milliseconds')&&has('device gpu measured laptop hardware'))return {gap:'No matched runtime measurement on that device.'};
   if(has('classroom students people learners human humans staff participants crews agents operators')&&has('study test trial improved improves better faster helped scores finished quicker outcomes benefit learned transfer')){
     return {gap:'No participant or operational benefit is established. Practice is a separate question.',targets:has('try practice rehearse')?['notice-budget']:[]};
   }
   for(const group of d.groups)if(has(group))for(const w of group.split(' '))terms.add(w);
   const stem=s=>s.length>5?s.replace(/(ing|ed|es|s)$/,''):s;
   const stems=new Set([...literal].map(stem));
   const pairs=(rs,set,fn=x=>x)=>rs.flatMap(([id,l,r])=>{
     const left=l.split(' ').map(fn).filter(w=>set.has(w)),right=r.split(' ').map(fn).filter(w=>set.has(w));
     return left.length&&right.length&&new Set([...left,...right]).size>=2?[id]:[];
   });
   const prev=pairs(d.symptoms,literal),base=prev.length?prev:pairs(d.activities,stems,stem);
   const hits=pairs(d.rules,terms);
   const override=(hits.includes('notice-budget')&&has('first')&&has('check'))||(hits.includes('notice-skill')&&has('loss loses rival'));
   const targets=[...new Set(override?[...hits,...base]:[...base,...hits])];
   if(!targets.length)for(const [id,[words]] of Object.entries(d.lessons)){
     if(words.split(' ').filter(w=>literal.has(w)).length>=2&&words.split(' ').filter(w=>terms.has(w)).length>=3)targets.push(id);
   }
   return {targets};
 }
function foldId(s){return s.normalize('NFKC').trim().toLowerCase().replace(/\s+/gu,' ')}
function bucket(s){
 let n=0;for(const c of foldId(s))n=(31*n+c.codePointAt(0))%256;
 return n.toString(16).padStart(2,'0');
}
async function addresses(query,get){
 const chunk=await get('addresses/'+bucket(query)+'.json');
 if(chunk.schema!=='addresses/1')throw Error('Wrong index format');
 const k=foldId(query),items=Object.hasOwn(chunk.entries,k)?chunk.entries[k]:[];
 const exact=items.filter(r=>r[0]===query);
 return exact.length?exact:items;
}
async function resolveQuery(query,d,get,collection=''){
 const norm=key(query);
 const explicit=/^[^\s]+(?:#|:|\/)[^\s]*$/u.test(query);
 const all=await addresses(query,get);
 const ok=r=>!collection||r[3]===collection||collection==='Passage'&&r[3]==='Evidence passage';
 if(all.length){
   const rows=all.filter(ok);
   return {rows,change:!rows.length,why:rows.length>1?'Several records share this address':'Exact record',
     gap:rows.length?'':'This record is outside the selected collection.'};
 }
 if(explicit)return {rows:[],gap:'No such identifier in this edition. Check the ID or reopen the original edition.'};
 const i=d.intents;
 const matches=(a,b)=>[a,b].every(source=>new RegExp('(?:^| )('+source+')').test(norm));
 const question=norm.replace(/^(tell me about|what about|explain|help with|show me|how about|what is|which|i need help with) (the )?/,'');
 if(i&&Object.hasOwn(i.clarify,question))return {rows:[],gap:i.clarify[question],why:'Clarify'};
 const limits=i?.limits.find(([label,a,b])=>matches(a,b));
 const choices=i?.families.filter(([label,a,b])=>matches(a,b))||[];
 const lead=(target)=>d.quick.find(r=>r[0]===target&&ok(r));
 if(limits)return {gap:limits[3],rows:/where do i try|can i practice|can i try/.test(norm)?[lead('notice-budget')].filter(Boolean):[],why:limits[0]};
 if(choices.length){
   const selected=choices.map(row=>lead(row[3])).filter(Boolean);
   if(selected.length)return {rows:selected,why:choices[0][4]};
 }
 const v=key(query),compact=v.replaceAll(' ','');
 const models=d.quick.filter(r=>r[3]==='Model'&&ok(r)&&(['gemma','qwen','deepseek','huginn','ouro'].includes(compact)&&key(r[1]).startsWith(compact)||[r[1],r[0],r[1].replace(/-(pt|it|instruct|base)$/i,'')].some(t=>key(t).replaceAll(' ','')===compact)||
  /^(qwen|gemma|deepseekv)\d+(\.\d+)?$/.test(compact)&&key(r[1]).startsWith(v+' ')));
 if(models.length)return {rows:models,why:'Checkpoint family'};
 const {gap,targets=[]}=investigate(query,d);
 const rows=targets.map(k=>d.quick.find(x=>x[0]===k&&ok(x))).filter(Boolean);
 return {rows,gap,why:'Investigation · practice or analysis'};
}

async function verifiedRead(path,revision,read) {
 if(revision!==trustedEdition.book)throw Error('Revision mismatch');
 async function checked(file,digest){
   if(!digest)throw Error('Changed input');
   let bytes;
   try{bytes=await read(file)}catch{throw Error('Transport failure')}
   const observed=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
   if(observed!==digest)throw Error('Changed input');
   const obj=JSON.parse(new TextDecoder().decode(bytes));
   if((obj.source_commit||obj.book)!==revision)throw Error('Revision mismatch');
   return obj;
 }
 const k=bucket(path);
 const d=await checked('explore/integrity/'+k+'.json',trustedEdition.pins[k]);
 return checked(path,d.entries[path]);
}
