(() => {
 const form=document.getElementById('ask'),q=form.elements.question,kind=form.elements.collection,
 results=document.getElementById('hits'),state=document.getElementById('search-status'),
 rev=document.querySelector('[name=book-revision]').content,resources=new Map();
 const key=t=>t.normalize('NFKC').toLowerCase().match(/\d+(?:\.\d+)?|\p{L}+/gu)?.join(' ')||'';
 async function get(file){
   if(!resources.has(file))resources.set(file,fetch('/explore/'+file).then(async r=>{
     if(!r.ok)throw Error();const d=await r.json();if(d.book!==rev)throw Error();return d;
   }).catch(e=>{resources.delete(file);throw e}));
   return resources.get(file);
 }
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
 const link=(label,url)=>{const a=document.createElement('a');a.textContent=label;a.href=url;return a};
 function show(row,why,lesson){
   const [id,title,url,type,hint]=row,li=document.createElement('li'),h=document.createElement('h2'),meta=document.createElement('small'),info=document.createElement('p');
   meta.textContent=type+' · '+why+' · '+rev.slice(0,9);
   h.append(link(title,url));li.append(meta,h);
   info.textContent=lesson?lesson[1]+'. Compare with '+lesson[2]+'. '+lesson[3]+' '+lesson[4]+'.':hint;
   li.append(info);
   if(id==='parameter-history')li.append(link('Test two 48-layer Gemma 12B stacks','/explore/gemma/'));
   if(type==='Model'||type==='Proof'||type==='Case')li.append(document.createTextNode(' '+id));
   results.append(li);
 }
 let run=0;
 async function search(){
   const seq=++run,query=q.value.trim(),v=key(query),lower=query.toLowerCase();
   results.replaceChildren();state.textContent='';
   if(!v||query.length>300){state.textContent='Enter a question or identifier up to 300 characters.';return}
   state.textContent='Looking in this edition…';
   try{
     const d=await get('seek.json');if(seq!==run)return;
     const {gap,targets=[]}=investigate(query,d);
     const ok=r=>!kind.value||r[3]===kind.value;
     let selected=d.quick.filter(r=>ok(r)&&[r[0],r[1]].some(t=>t.toLowerCase()===lower));
     let why='Exact match';
     if(!selected.length&&!gap){
       const compact=v.replaceAll(' ','');
       selected=d.quick.filter(r=>r[3]==='Model'&&ok(r)&&[r[1],r[0],r[1].replace(/-(pt|it|instruct|base)$/i,'')].some(t=>key(t).replaceAll(' ','')===compact));
       if(!selected.length && /^(qwen|gemma|deepseekv)\d+(\.\d+)?$/.test(lower.replaceAll(' ',''))){
         selected=d.quick.filter(r=>ok(r)&&r[3]==='Model'&&key(r[1]).startsWith(v+' '));
       }
       why='Checkpoint name';
     }
     if(!selected.length){
       selected=targets.map(k=>d.quick.find(r=>r[0]===k&&ok(r))).filter(Boolean);why='Investigation · practice or analysis';
     }
     if(!selected.length&&!gap&&!/^(?:google\/|qwen\/|deepseek-ai\/)/.test(lower)){
       const catalog=await get('directory.json');if(seq!==run)return;
       const words=[...tokens(v)].filter(w=>w.length>2&&!['the','how','and','for','with','can','what','does'].includes(w));
       const scored=[];
       for(const r of [...d.quick,...catalog.rows]){
         if(!ok(r))continue;
         const t=key(r[1]),id=r[0].toLowerCase(),exact=id===lower||id.slice(id.indexOf(':')+1)===lower||r[1].toLowerCase()===lower;
         const score=exact?1000:t===v?90:t.includes(v)?45:words.length>=2&&words.every(w=>t.includes(w))?20:0;
         if(score)scored.push([score,r]);
       }
       scored.sort((a,b)=>b[0]-a[0]);selected=scored.map(x=>x[1]);why=scored[0]?.[0]===1000?'Exact record':'Title match';
     }
     state.textContent=gap||(selected.length?'Showing up to 20 destinations. Check the evidence label before citing.':'No matching record in this edition. Try the checkpoint owner, a shorter title or a chapter ID.');
     for(const r of selected.slice(0,20))show(r,why,d.lessons[r[0]]);
   }catch{state.textContent='Search data unavailable or out of date. Retry or use the book directory below.'}
 }
 function restore(){
   const p=new URLSearchParams(location.search);
   q.value=p.get('q')||'';kind.value=p.get('kind')||'';
   if(q.value)search();else{results.replaceChildren();state.textContent=''}
 }
 form.onsubmit=e=>{e.preventDefault();history.pushState(null,'','?'+new URLSearchParams({q:q.value,kind:kind.value}));search()};
 addEventListener('popstate',restore);restore();
})();
