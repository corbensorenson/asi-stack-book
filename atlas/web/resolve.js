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
function bucket(s,mod=256){
 let n=0;for(const c of foldId(s))n=(31*n+c.codePointAt(0))%mod;
 return n.toString(16).padStart(2,'0');
}
async function addresses(query,get){
 const chunk=await get('addresses/'+bucket(query,1024)+'.json');
 if(chunk.schema!=='addresses/1')throw Error('Wrong index format');
 const k=foldId(query),items=Object.hasOwn(chunk.entries,k)?chunk.entries[k]:[];
 const exact=items.filter(r=>r[0]===query);
 return exact.length?exact:items;
}
function simple(x){return x.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().match(/[\p{L}\p{N}]+/gu)?.join(' ')||''}
function reference(q){
 const m=q.match(/^(?:arxiv:\s*|https?:\/\/(?:www\.)?arxiv\.org\/(?:abs|pdf)\/)?(\d{4}\.\d{4,5})(v\d+)?(?:\.pdf)?(?:[#?].*)?$/i);
 return m?[m[1],m[2]?.toLowerCase()]:[q.replace(/^(https?:\/\/(dx\.)?doi\.org\/|doi:\s*)/i,'')];
}
function clarify(norm,i){
 const topics=norm.split(' ').filter(x=>Object.hasOwn(i.clarify,x));
 if(topics.length!==1)return;
 const k=topics[0],rest=norm.split(' ').filter(w=>w!==k&&!/^(can|please|i|we|you|us|me|here|how|what|do|does|should|would|will|about|more|the|a|an|my|this|that|our|is|it|with|to|help|explain|tell|mean|much|many|need|revisit|require|handle|work|get|costs|of|for|give|on|in)$/.test(w));
 if(!rest.length)return i.clarify[k];
}
async function lexical(query,get,ok){
 const terms=new Set(simple(query).split(' ').filter(x=>x.length>3&&!/^(that|this|what|when|where|which|from|have|does|with|would|about|should|could|there|then|will|their|into|show|need|they|than|your|some|more|make|were|book)$/.test(x)));
 if(!terms.size)return [];
 const hits=(await get('topics.json')).rows.filter(ok).map(row=>[row,[...new Set(row[6].split(' '))].filter(t=>terms.has(t)).length]);
 return hits.filter(x=>x[1]>=Math.min(2,terms.size)).sort((a,b)=>b[1]-a[1]).slice(0,5).map(x=>x[0].slice(0,6));
}
async function resolveQuery(query,d,get,collection=''){
 const norm=key(query);
 const explicit=/^[^\s]+(?:#|:|\/)[^\s]*$/u.test(query);
 const [work,version]=reference(query);
 let all=await addresses(work,get);
 const phrase=simple(query);
 if(!all.length&&!explicit&&foldId(query)!==phrase)all=await addresses(phrase,get);
 if(!all.length&&!explicit&&phrase.includes(' ')&&phrase.split(' ').length<=15){
   const word=phrase.split(' ').find(x=>x.length>3);
   if(word)all=(await addresses('~'+word,get)).filter(r=>(' '+simple(r[1])+' ').includes(' '+phrase+' '));
 }
 const ok=r=>!collection||r[3]===collection||collection==='Passage'&&r[3]==='Evidence passage';
 if(all.length){
   const rows=all.filter(ok);
   if(version&&rows.length&&!rows.every(r=>r[4].split(/[, ]/).includes(version)))return {rows,gap:'Edition mismatch. '+version+' is not documented as reviewed. Related work only.',why:'Work match only'};
   return {rows,change:!rows.length,why:rows.length>1?'Several records share this address':'Exact record',
     gap:rows.length?'':'This record is outside the selected collection.'};
 }
 if(explicit)return {rows:[],gap:'No such identifier in this edition. Check the ID or reopen the original edition.'};
 const i=d.intents;
 const matches=(a,b)=>[a,b].every(source=>new RegExp('(?:^| )('+source+')').test(norm));
 const question=norm.replace(/^(tell me about|what about|explain|help with|show me|how about|what is|which|i need help with) (the )?/,'');
 if(i&&Object.hasOwn(i.clarify,question))return {rows:[],gap:i.clarify[question],why:'Clarify'};
 const clarifyText=i&&clarify(norm,i);
 if(clarifyText)return {rows:[],gap:clarifyText,why:'Clarify'};
 const limits=i?.limits.find(([label,a,b])=>matches(a,b));
 const choices=[...(i?.families||[]),...(i?.topics||[]).map(([a,b,k,why])=>['topic',a,b,k,why])].filter(([label,a,b])=>matches(a,b))||[];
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
 let rows=targets.map(k=>d.quick.find(x=>x[0]===k&&ok(x))).filter(Boolean);
 if(!rows.length&&!gap){
   rows=await lexical(query,get,ok);
   if(rows.length)return {rows,why:'Shared terms in the chapter question or title'};
 }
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
