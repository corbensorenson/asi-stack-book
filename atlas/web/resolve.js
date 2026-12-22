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
 const words=norm.split(' ');
 const topics=words.filter(x=>Object.hasOwn(i.clarify,x));
 if(topics.includes('context')&&topics.includes('agent'))topics.splice(topics.indexOf('agent'),1);
 const specific=topics.filter(x=>!i.broad.split(' ').includes(x));
 const k=specific.length===1?specific[0]:topics.find(x=>!['test','change','cost'].includes(x))||topics.at(-1);
 if(k&&words.every(w=>w===k||i.broad.split(' ').includes(w)||['test','change','cost','good','cheaper','trial','proof','it','travel','gets','which','should','who','a','do'].includes(w)))return i.clarify[k];
}
async function rank(q,d,get,ok,lead){
 if(!d.subjects)return lead;
 function stem(w){
   if(w.length<=4||w.endsWith('ss'))return w;
   if(/(ies|ied)$/.test(w))return w.slice(0,-3)+'y';
   return w.replace(/s+$/,'').replace(/(?:ing|ed|s|e)$/,'');
 }
 const words=q.split(' '),terms=new Set(words.map(stem));
 function cues(group){
   const scores=[];
   for(const [a,b,row] of d[group]||[]){
     const x=a.filter(w=>terms.has(w)),y=b.filter(w=>terms.has(w));
     const n=new Set([...x,...y]).size;
     if(!ok(row)||!x.length||group==='subjects'&&(!y.length||n<2))continue;
     scores.push([n+x.length*.35+2/(a.length+b.length),row]);
   }
   return scores.sort((a,b)=>b[0]-a[0]);
 }
 const subjects=cues('subjects'),guides=cues('guides'),essay=cues('architecture');
 const model=/\b(qwen|gemma|deepseek|ouro|huginn|mamba|rwkv|mla|deltanet)\b/.test(q);
 if(essay.length&&(model||lead[0]?.[0]==='parameter-history'||essay[0][0]>=4.4&&!lead.length&&essay[0][0]>(guides[0]?.[0]||0))){
   const focus=subjects.filter(x=>/lookup-memory|carry-live/.test(x[1][0])&&x[0]>essay[0][0]);
   return [focus[0]?.[1]||essay[0][1],...lead.slice(0,1),...essay.slice(1,3).map(x=>x[1]),...lead.slice(1)];
 }
 const selected=[...new Set(words.filter(w=>w.length>2&&!d.stop.includes(w)).map(stem))].slice(0,9);
 const posts=await Promise.all(selected.map(t=>get('terms/'+bucket(t,2048)+'.json')));
 const scores=new Map();
 posts.forEach(({entries},j)=>{
   const t=selected[j];
   if(Object.hasOwn(entries,t))for(const [k,w] of entries[t]){
     const [sum,n]=scores.get(k)||[0,0];scores.set(k,[sum+w,n+1]);
   }
 });
 const top=[...scores].map(([k,[s,n]])=>[k,s,s+65*n]).sort((a,b)=>b[2]-a[2]||a[0]-b[0]).slice(0,3).filter(x=>x[1]>=120);
 const candidates=(await Promise.all(top.map(async([k,_,s])=>[s/140,(await get('landing/'+(k%256).toString(16).padStart(2,'0')+'.json')).rows[Math.floor(k/256)]]))).filter(x=>ok(x[1]));
 for(const [score,row] of subjects.slice(0,4)){
   const bonus=Math.min((candidates.find(x=>x[1][2]===row[2])?.[0]||0)*.42,2.5);
   candidates.push([score+bonus,row]);
 }
 candidates.sort((a,b)=>b[0]-a[0]);
 const guide=guides.filter(x=>x[0]>=2.35).slice(0,2).map(x=>x[1]),hits=candidates.map(x=>x[1]);
 const preferred=lead.filter((r,i)=>i===0&&(!['Reader','Chapter'].includes(r[3])||['unit-01','open-research-agenda-and-bibliography-plan'].includes(r[0])));
 if(preferred.length&&hits[0]?.[2]===preferred[0][2])hits.shift();
 if(preferred.length&&guide.length&&(!candidates.length||guides[0][0]+.75>=candidates[0][0]))
   return [...preferred,guide[0],...hits,...guide.slice(1),...lead];
 return [...preferred,...hits.slice(0,1),...guide.slice(0,1),...hits.slice(1),...lead,...guide.slice(1)];
}
async function lexical(query,get,ok){
 const terms=new Set(simple(query).split(' ').filter(x=>x.length>3&&!/^(that|this|what|when|where|which|from|have|does|with|would|about|should|could|there|then|will|their|into|show|need|they|than|your|some|more|make|were|book)$/.test(x)));
 if(!terms.size)return [];
 const hits=(await get('topics.json')).rows.filter(ok).map(row=>[row,[...new Set(row[6].split(' '))].filter(t=>terms.has(t)).length]);
 return hits.filter(x=>x[1]>=Math.min(2,terms.size)).sort((a,b)=>b[1]-a[1]).slice(0,5).map(x=>x[0].slice(0,6));
}
async function resolveQuery(query,d,get,collection=''){
 const i=d.intents,norm=key(query).split(' ').map(w=>i?.variants&&Object.hasOwn(i.variants,w)?i.variants[w]:w).join(' ');
 const explicit=/^[^\s]+(?:#|:|\/)[^\s]*$/u.test(query);
 const [work,version]=reference(query);
 let all=await addresses(work,get);
 const phrase=simple(query);
 if(!all.length&&!explicit&&phrase.split(' ').length<=5&&foldId(query)!==phrase)all=await addresses(phrase,get);
 if(!all.length&&!explicit&&phrase.includes(' ')&&phrase.split(' ').length<=5){
   const word=phrase.split(' ').find(x=>x.length>3);
   if(word)all=(await addresses('~'+word,get)).filter(r=>(' '+simple(r[1])+' ').includes(' '+phrase+' '));
 }
 const ok=r=>!collection||r[3]===collection||collection==='Passage'&&r[3]==='Evidence passage';
 if(all.length){
   const rows=all.filter(ok);
   if(version&&rows.length&&!rows.every(r=>r[4].split(/[, ]/).includes(version)))return {rows,gap:'Edition mismatch. '+version+' is not documented as reviewed. Related work only.',why:'Work match only'};
   return {rows,change:!rows.length,why:rows.length>1?'Several records share this address':'Exact record',
     gap:rows.length?(!explicit&&i?.clarify&&Object.hasOwn(i.clarify,norm)?i.clarify[norm]:''):'This record is outside the selected collection.'};
 }
 if(explicit)return {rows:[],gap:'No such identifier in this edition. Check the ID or reopen the original edition.'};

 const matches=(a,b)=>[a,b].every(source=>new RegExp('(?:^| )('+source+')').test(norm));
 const question=norm.replace(/^(tell me about|what about|explain|help with|show me|how about|what is|which|i need help with) (the )?/,'');
 if(i&&Object.hasOwn(i.clarify,question))return {rows:[],gap:i.clarify[question],why:'Clarify'};
 const clarifyText=i&&clarify(norm,i);
 if(clarifyText)return {rows:[],gap:clarifyText,why:'Clarify'};
 const except=label=>i?.exceptions?.[label]&&new RegExp('(?:^| )'+i.exceptions[label]).test(norm);
 const limits=i?.limits.find(([label,a,b])=>matches(a,b)&&!except(label));
 const choices=[...(i?.families||[]),...(i?.topics||[]).map(([a,b,k,why])=>['topic',a,b,k,why])].filter(([label,a,b])=>matches(a,b)&&(!['architecture','model reference'].includes(label)||!except('model')||except('model-name')))||[];
 const lead=(target)=>d.quick.find(r=>r[0]===target&&ok(r));
 if(limits)return {gap:limits[3],rows:/where do i try|can i practice|can i try/.test(norm)?[lead('notice-budget')].filter(Boolean):[],why:limits[0]};
 const v=key(query),compact=v.replaceAll(' ','');
 const models=d.quick.filter(r=>r[3]==='Model'&&ok(r)&&(['gemma','qwen','deepseek','huginn','ouro'].includes(compact)&&key(r[1]).startsWith(compact)||[r[1],r[0],r[1].replace(/-(pt|it|instruct|base)$/i,'')].some(t=>key(t).replaceAll(' ','')===compact)||
  /^(qwen|gemma|deepseekv)\d+(\.\d+)?$/.test(compact)&&key(r[1]).startsWith(v+' ')));
 if(models.length)return {rows:models,why:'Checkpoint family'};
 const {targets=[]}=investigate(norm,d);
 const ids=choices.length?choices.map(r=>r[3]):targets;
 const leads=ids.filter(k=>k!=='parameter-history'||!except('model')||except('model-name')).map(lead).filter(Boolean);
 const rows=(await rank(norm,d,get,ok,leads)).filter((r,j,a)=>a.findIndex(t=>t[2]===r[2])===j);
 if(rows.length)return {rows,why:choices[0]?.[4]||'Related passage · topic or text match'};
 return {rows:await lexical(query,get,ok),why:'Shared terms in the chapter question or title'};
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
 const k=bucket(path,trustedEdition.buckets);
 const d=await checked('explore/integrity/'+k+'.json',trustedEdition.pins[k]);
 return checked(path,d.entries[path]);
}
