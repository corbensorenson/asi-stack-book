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
 const chunk=await get('addresses/'+bucket(query,2048)+'.json');
 if(chunk.schema!=='addresses/1')throw Error('Wrong index format');
 const k=foldId(query),items=Object.hasOwn(chunk.entries,k)?chunk.entries[k]:[];
 const exact=items.filter(r=>r[0]===query);
 // The directory prefixes claim keys and appends a purpose to download names.
 // Accept the original exact keys as well. Keep all files sharing one name.
 if(trustedEdition.reading&&!exact.length)return items.filter(([id,title,,kind])=>
   foldId(id)===k||foldId(title)===k||
   (kind==='Claim'&&foldId(id)==='claim:'+k)||
   (kind==='Kit'&&foldId(title.split(' · ',1)[0])===k));
 return exact.length?exact:items;
}
function simple(x){return x.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().match(/[\p{L}\p{N}]+/gu)?.join(' ')||''}
function reference(q){
 const m=q.match(/^(?:arxiv:\s*|https?:\/\/(?:www\.)?arxiv\.org\/(?:abs|pdf)\/)?(\d{4}\.\d{4,5})(v\d+)?(?:\.pdf)?(?:[#?].*)?$/i);
 return m?[m[1],m[2]?.toLowerCase()]:[q.replace(/^(https?:\/\/(dx\.)?doi\.org\/|doi:\s*)/i,'')];
}
function namedSense(norm,i){
 const broad=new Set(i.broad.split(' '));
 for(const phrase of Object.keys(i.clarify)){
   if(!phrase.includes(' '))continue;
   const query=' '+norm+' ',term=' '+phrase+' ';
   if(query.includes(term)&&query.replace(term,' ').trim().split(/ +/).every(w=>!w||broad.has(w)))return phrase;
 }
}
function clarify(norm,i,offer=false){
 const broad=new Set(i.broad.split(' '));
 const words=norm.split(' ').map(w=>!Object.hasOwn(i.clarify,w)&&w.endsWith('s')&&Object.hasOwn(i.clarify,w.slice(0,-1))?w.slice(0,-1):w)
   .map(w=>Object.hasOwn(i.senseForms,w)?i.senseForms[w]:w);
 const topics=words.filter(x=>Object.hasOwn(i.clarify,x));
 let k=topics.find(w=>!broad.has(w))||topics.find(w=>i.specific.split(' ').includes(w))||topics[0];
 for(let j=1;j<words.length;j++){
   const b=words[j];
   if(['a','an','the','my','our'].includes(words[j-1])&&topics.includes(b)&&
      words.every(w=>w===b||broad.has(w)))k=b;
 }
 if(!offer)return k&&words.every(w=>w===k||broad.has(w))?k:undefined;
 // Offer competing senses without suppressing lightly qualified matches.
 const noun=words.find((w,j)=>j&&['a','an','the','my','our','this','that'].includes(words[j-1])&&topics.includes(w));
 const subject=noun||k;
 const remaining=new Set(words.filter(w=>w!==subject&&!broad.has(w)));
 if(subject&&words.length<=11&&remaining.size<=(noun?2:1)&&!/\d/.test(norm)&&
    (noun||new Set(topics.filter(w=>!broad.has(w))).size<=1))return subject;
}
function readingRequest(query,rules){
 if(!rules)return query;
 if(rules.framing){
   const pattern=new RegExp(rules.framing);
   const intro=query.match(/^([A-Za-z ]+)[.!?]\s+([\s\S]+)$/);
   if(intro&&pattern.test(key(intro[1])))return intro[2];
   const tail=query.match(/^([\s\S]+[?!.])\s+([A-Za-z ]+)[.!]?$/);
   if(tail&&pattern.test(key(tail[2])))return tail[1];
 }
 const pair=query.match(/^([A-Za-z '’]+[.!])\s+([\s\S]+)$/);
 if(!pair)return query;
 const lead=key(pair[1]),advice=lead.match(new RegExp(rules.advice));
 if(!advice||new RegExp(rules.keep).test(lead))return query;
 if(!new RegExp(rules.reading).test(lead.slice(advice[0].length)))return query;
 const subject=key(pair[2]);
 if(subject.split(' ').length<5||new RegExp(rules.dependent).test(subject))return query;
 return pair[2];
}
function questionSubject(query,i,full){
 const parts=query.split(/[.?!]\s+/);
 if(parts.length===1)return full;
 const light=new Set((i.broad+' and am').split(' '));
 const keep=new Set('not never no only without real every all actual observed measured'.split(' '));
 const core=[];
 for(const part of parts){
   const words=key(part).split(' ').filter(Boolean).map(w=>Object.hasOwn(i.variants,w)?i.variants[w]:w);
   if(words.some(w=>!light.has(w)||keep.has(w)||Object.hasOwn(i.clarify,w)||Object.hasOwn(i.senseForms,w)))
     core.push(words.join(' '));
 }
 return core.length===1?core[0]:full;
}
function meaningSubject(text,i){
 const frame=i.ambiguity?.framing;
 if(!frame)return;
 const parts=text.split(' ');
 if(parts.length>22)return;
 const markers=new Set(frame.mention.split(' '));
 if(!parts.some(t=>markers.has(t)))return;
 const light=new Set([...markers,...frame.connectors.split(' ')]);
 const core=parts.map((t,j)=>light.has(t)?-1:j).filter(j=>j>=0);
 if(!core.length)return;
 const span=parts.slice(core[0],core.at(-1)+1).join(' ');
 const term=Object.hasOwn(i.senseForms,span)?i.senseForms[span]:span;
 if(Object.hasOwn(i.clarify,term))return term;
 if(term.endsWith('s')&&Object.hasOwn(i.clarify,term.slice(0,-1)))return term.slice(0,-1);
}
function decisionSense(text,i,contrast=false){
 const words=new Set(text.split(' '));
 if(words.size>16||/\d/.test(text))return;
 const cues=i.ambiguity,light=new Set((i.broad+' '+cues.light).split(' '));
 const entries=cues.actions||[],offset=cues.contrasts??entries.length;
 const choicesForMode=contrast?entries.slice(offset):entries.slice(0,offset);
 const filler=contrast?new Set((cues.frame||'').split(' ')):light;
 const specific=[...words].filter(w=>!filler.has(w));
 for(const inflect of [false,true]){
   if(inflect&&words.size>10)break;
   const vocabulary=new Map(),choices=new Set();
   for(const w of words){
     const forms=[w];
     if(inflect&&w.length>=5){
       if(w.endsWith('ies')||w.endsWith('ied'))forms.push(w.slice(0,-3)+'y');
       if(w.endsWith('s'))forms.push(w.slice(0,-1));
       for(const suffix of ['ed','ing'])if(w.endsWith(suffix)){
         const root=w.slice(0,-suffix.length);
         forms.push(root,root+'e');
       }
     }
     for(const form of forms){
       if(!vocabulary.has(form))vocabulary.set(form,[]);
       vocabulary.get(form).push(w);
     }
   }
   const matching=terms=>terms.split(' ').flatMap(k=>vocabulary.get(k)||[]);
   for(const [sense,objects,actions] of choicesForMode){
     const a=matching(objects);
     if(!a.length)continue;
     const b=matching(actions),used=new Set([...a,...b]);
     if(!b.length||used.size<2)continue;
     const allowed=contrast?(cues.qualifiers?.[sense]||'').split(' '):[];
     if(specific.filter(w=>!used.has(w)&&!allowed.includes(w)).length<=(contrast?0:1))choices.add(sense);
   }
   if(choices.size)return choices.size===1?[...choices][0]:undefined;
 }
}
function competingReading(norm,i,fallback){
 const raw=norm.split(' ');
 if(raw.length>18||/\d/.test(norm))return fallback;
 const cues=i.ambiguity,words=new Set(raw);
 const light=new Set((i.broad+' '+cues.light).split(' '));
 const adjust=new Set((cues.adjust||'').split(' '));
 const changing=raw.some(w=>adjust.has(w));
 const core=[...words].filter(w=>!light.has(w)&&!adjust.has(w)&&!(changing&&w==='stop'));
 if(changing&&!core.length)core.push(...i.specific.split(' ').filter(w=>words.has(w)));
 if(core.length===1&&(changing||hit(words,'outcome result outcomes results'))&&
    Object.hasOwn(i.clarify,core[0]))return core[0];
 for(const [k,a,b] of cues.pairs){
   const known=new Set((a+' '+b).split(' '));
   if(hit(words,a)&&hit(words,b)&&[...words].filter(w=>!light.has(w)&&!known.has(w)).length<=1)return k;
 }
 for(const [k,pattern] of cues.phrases){
   const stripped=norm.replace(new RegExp('(?:^| )(?:'+pattern+')(?= |$)','g'),' ');
   if(stripped!==norm&&new Set(stripped.split(' ').filter(w=>w&&!light.has(w))).size<=1)return k;
 }
 if(fallback)return fallback;
 const nouns=new Set(),other=new Set();
 for(const word of raw){
   if(light.has(word))continue;
   let term=Object.hasOwn(i.senseForms,word)?i.senseForms[word]:word;
   if(!Object.hasOwn(i.clarify,term)){
     term=[word.replace(/s$/,''),word.replace(/es$/,'')].find(w=>Object.hasOwn(i.clarify,w))||term;
   }
   if(Object.hasOwn(i.clarify,term))nouns.add(term);
   else other.add(word);
 }
 if(nouns.size===1&&other.size<=1&&!i.broad.split(' ').includes([...nouns][0]))return [...nouns][0];
}
function companion(q,d,stem,vectors){
 const p=d.prior;
 if(!p)return;
 const scores=p.domains.map(()=>0);
 for(const t of new Set(q.split(' ').map(stem))){
   const row=vectors.get(t);
   if(!row)continue;
   for(let i=0;i<row.length;i+=2)scores[row[i]]+=row[i+1];
 }
 const [a,b]=scores.map((_,k)=>k).sort((i,j)=>scores[j]-scores[i]);
 if(scores[a]<9||scores[a]-scores[b]<4)return;
 const domain=p.domains[a];
 const refine=group=>group.find(([pattern])=>new RegExp(pattern).test(q))?.[1];
 if(domain==='architecture'){
   const key=refine(p.charts);
   return d.activitiesIndex.find(r=>r[0]==='activity:'+key);
 }
 const key=refine(p.refine[domain]||[])||domain;
 return d.guides.find(([, ,r])=>r[0]==='guide:'+key)?.[2];
}
function featureMatches(index,terms,posts){
 const features=Object.assign(Object.create(null),index.functionWords,...posts.map(p=>p.features));
 const counts=new Map(),groups=[[],[],[]];
 for(const term of terms)for(const tag of features[term]||[]){
   const key=tag>>2,side=tag&3,[n,x,y]=counts.get(key)||[0,0,0];
   counts.set(key,[n+1,x+(side&1),y+(side>>1)]);
 }
 for(const [j,[n,x,y]] of [...counts].sort((a,b)=>a[0]-b[0])){
   if(n>=2&&x&&y){
     const [row,length]=index.subjects[j];
     groups[j>=index.contrasts?2:j>=index.actions?1:0].push([n+x*.35+2/length,row]);
   }
 }
 return groups.map(group=>group.sort((a,b)=>b[0]-a[0]));
}
// Keep each stem in one role per passage. A topic alone is insufficient.
function workedReadings(rows,query,index,allowed=()=>true){
 const rules=index.worked;
 if(!rules)return rows;
 const asks=field=>new RegExp('(?:^| )('+rules[field]+')(?= |$)').test(query);
 if(!asks('explain')||asks('practice'))return rows;
 const comparison=rules.comparison;
 if(comparison&&allowed(comparison.row)&&rows.slice(0,2).some(r=>r[0]===comparison.essay)){
   const match=pattern=>new RegExp('(?:^| )('+pattern+')(?= |$)').test(query);
   if(comparison.storage?.length&&!match(comparison.exclude)&&comparison.storage.every(match)){
     rows=rows.map(row=>{
       if(row[0]!==comparison.essay||row[7]?.length!==1)return row;
       const [[caption,fragment]]=row[7],[base,heading]=row[2].split('#');
       return [row[0],comparison.storageTitle||caption,base+'#'+fragment,...row.slice(3,7),[[row[1],heading]]];
     });
   }else if(!match(comparison.exclude)&&comparison.requires.every(match)){
     rows=rows.filter(r=>r[2]!==comparison.row[2]);
     const [essay]=rows.splice(rows.findIndex(r=>r[0]===comparison.essay),1);
     rows.unshift(essay,comparison.row);
   }
 }
 return rows.map(row=>{
   if(!['Passage','Activity'].includes(row[3])||!row[2].includes('#')||
      !(row[8]===true||rules.shortcuts.includes(row[0])))return row;
   const item=row.slice();item[2]+='--worked';return item;
 });
}
function neighborChoice(rows,index,state){
 if(!state?.norm||rows.length<3||!['Guide','Passage'].includes(rows[1][3]))return rows;
 const values=rows.slice(0,10).map(row=>state.scores.get(visibleSource(row,index,state.locations))||[0,0]);
 const score=Math.max(...values.map(v=>v[0]));
 const best=values.findIndex(v=>v[0]===score);
 if(best<2||!['Passage','Activity','Essay'].includes(rows[best][3]))return rows;
 if(rows[1][0]==='guide:start'||rows[1][3]===rows[best][3])return rows;
 if(values[best][1]<2||values.filter(v=>v[0]===score).length>1)return rows;
 if(100*(score-values[1][0])**2<81*64*state.norm)return rows;
 return [rows[0],rows[best],...rows.slice(1,best),...rows.slice(best+1)];
}
function profileChoice(scores){
 let top=0,runner=0,best,count;
 for(const [k,[value,n]] of scores){
   if(value>top){runner=top;top=value;best=k;count=n}
   else runner=Math.max(value,runner);
 }
 if(count>=3&&top>=512&&top-runner>=320)return [best,count];
}
function taskChoice(tags,requireAll=false,variants=1){
 const counts=new Map();
 for(const tag of tags){
   const k=Math.floor(tag/3);
   if(!counts.has(k))counts.set(k,[0,0,0]);
   counts.get(k)[tag%3]++;
 }
 const offers=[];
 for(const [k,[subject,decision,context]] of counts){
   const n=subject+decision+context;
   if(requireAll){
     if(subject&&decision&&context&&n>=4)offers.push([n,k,n]);
   }else if(subject&&decision&&n>=3)offers.push([2*n+Number(context>0)+Number(decision>1),k,n]);
 }
 offers.sort((a,b)=>b[0]-a[0]);
 if(!offers.length)return;
 const [score,ordinal,n]=offers[0],k=Math.floor(ordinal/variants);
 if(offers.some(([s,j])=>s===score&&Math.floor(j/variants)!==k))return;
 return [k,n];
}
function supportedChoice(support){
 const scores=[...support].filter(([,v])=>v[1]>=2&&v[2]>=2).sort((a,b)=>b[1][0]-a[1][0]);
 if(!scores.length||scores[0][1][0]<160)return;
 if(scores[1]&&scores[0][1][0]-scores[1][1][0]<50)return;
 return scores[0][0];
}
function visibleSource(row,index,located){
 if(row[3]==='Guide'&&row[2].includes('#reading-')){
   const pos=Number(row[2].split('#reading-')[1]);
   const group=index.guides.findIndex(([,,r])=>r[0]===row[0]);
   return index.members[group][pos-1];
 }
 return located.get(row[2])??index.shortcuts[row[0]]??index.essays[row[0]];
}
function taskSlot(rows,source,n,activity){
 if(rows.slice(0,2).some(r=>r[2]===source[2]))return;
 if(rows.length<2)return rows.length;
 const second=rows[1],fragment=second[2].split('#')[1]||'';
 if(['guide:receiver','guide:effects'].includes(second[0])&&n<6&&source[3]!=='Activity')return 2;
 if(n<4||activity&&n<5||['Activity','Kit'].includes(second[3])||
    fragment.startsWith('reading-')&&n<5||fragment&&fragment===source[2].split('#')[1])return 2;
 return 1;
}

function phraseMatches(content,entries,digits){
 const number=(code,p)=>(digits.indexOf(code[p])*64+digits.indexOf(code[p+1]))*64+digits.indexOf(code[p+2]);
 const scores=new Map();
 for(const [term,code] of entries){
   if(!code)continue;
   const wanted=new Set();
   for(let j=1;j<content.length;j++){
     const a=content[j-1],b=content[j];
     if(a===term&&entries.get(b))wanted.add(2*number(entries.get(b),0));
     if(b===term&&entries.get(a))wanted.add(2*number(entries.get(a),0)+1);
   }
   for(let p=3;wanted.size&&p<code.length;){
     const other=number(code,p),n=digits.indexOf(code[p+3]);p+=4;
     if(wanted.delete(other)){
       for(let i=p;i<p+3*n;i+=3){
         const k=number(code,i),[count,weight]=scores.get(k)||[0,0];
         scores.set(k,[count+1,weight+1+6/(n+2)]);
       }
     }
     p+=3*n;
   }
 }
 return scores;
}
function explicitComparison(q,d){
 const matches=(d.prior.comparisons||[]).filter(rule=>rule.slice(0,-1).every(pattern=>new RegExp('\\b(?:'+pattern+')\\b').test(q)));
 return matches.length&&matches.every(rule=>rule[3]===matches[0][3])?matches[0][3]:undefined;
}

function comparisonReading(rows,d,raw,terms,posts,alphabet,ok){
 const first=rows[0],second=rows.find(r=>r[2]!==first[2]);
 if(!second)return rows;
 const pair=[first,second];
 // A lexical landing and a directory entry can represent the same
 // destination in two independently decoded payloads.
 const offered=row=>pair.some(other=>other[2]===row[2]);
 const essays=pair.filter(r=>r[3]==='Essay');
 const charts=pair.filter(r=>r[3]==='Activity'&&r[2].includes('/architecture/'));
 const summaries=pair.filter(r=>/#parameter-history(?:-reader)?$/.test(r[2]));
 const overview=charts.length||summaries.length||essays.length;
 if(!overview&&pair.some(r=>!['Guide','Passage'].includes(r[3])))return rows;
 const q=key(raw),reading=id=>d.architecture.find(r=>r[2][0]==='architecture:'+id)?.[2];
 if(!overview&&/\b(plot|chart|graph|sliders?|adjust|vary|interactively|filter|toggle|drag|axes|horizontal|vertical|source|sources|data|citation|citations|provenance)\b/.test(q))return rows;
 if(/\b(plot|chart|graph|sliders?|adjust|vary|interactively|filter|toggle|drag|axes|horizontal|vertical)\b/.test(q)){
   const name=d.prior.charts.find(([pattern])=>new RegExp(pattern).test(q))?.[1];
   const control=d.activitiesIndex.find(r=>r[0]==='activity:'+name);
   if(control&&ok(control)&&!offered(control))return [control,essays[0]||summaries[0]||first,...rows];
   if(control)return rows;
 }
 if(/\b(source|sources|data|citation|citations|provenance)\b/.test(q)&&/\b(reuse|cite|trace|origin|timeline|diagram|diagrams)\b/.test(q)){
   const source=reading('reading-and-reusing-the-evidence');
   if(source&&ok(source)&&!offered(source))return [first,source,...rows];
 }
 const matched=explicitComparison(q,d);
 if(matched){
   const passage=reading(matched);
   if(passage&&ok(passage)&&!offered(passage))return [first,passage,...rows];
   return rows;
 }
 if(!overview||!d.modelFamilies?.some(t=>terms.has(t)))return rows;
 if(!essays.length&&!charts.length&&summaries.length<2)return rows;
 if(charts.length===1&&charts[0][2].endsWith('#catalog'))return rows;
 if(charts[0]?.[2].endsWith('#memory')&&summaries[0]?.[2].endsWith('#parameter-history-reader')){
   if(/\bgemmas?\b/.test(q)&&/\b12 bs?\b/.test(q)){
     const example=reading('can-the-same-diagram-use-a-different-cache');
     if(example&&ok(example))return [summaries[0],example,...rows];
   }
   if(['memory','cach','byte','byt','gib','mib','size','pric','cost'].some(w=>terms.has(w)))return rows;
 }
 const labels=raw.toLowerCase().match(/[a-z]+\d+(?:\.\d+)?[a-z]*|\d+(?:\.\d+)?[a-z]*/g)||[];
 const mixed=labels.filter(w=>/[a-z]/.test(w));
 const numbers=new Set(labels.filter(w=>!/[a-z]/.test(w)));
 const scores=new Map();
 for(const w of new Set([...terms].filter(w=>!/^\d/.test(w)||numbers.has(w)).concat(mixed))){
   const field=posts.find(p=>p.comparison&&Object.hasOwn(p.comparison,w))?.comparison;
   if(!field)continue;
   const code=field[w];
   for(let pos=0;pos<code.length;pos+=2){
     const j=alphabet.indexOf(code[pos]),[total,n]=scores.get(j)||[0,0];
     scores.set(j,[total+alphabet.indexOf(code[pos+1]),n+1]);
   }
 }
 if(!scores.size)return rows;
 const [j,[total,n]]=[...scores].sort((a,b)=>b[1][0]-a[1][0]||b[1][1]-a[1][1]||a[0]-b[0])[0];
 if(j>=d.architecture.length||n<4||total<(mixed.length?60:100))return rows;
 const passage=d.architecture[j][2];
 if(!ok(passage)||offered(passage))return rows;
 if(essays.length)return [essays[0],passage,...rows];
 pair[charts.length&&charts[0]!==first?0:1]=passage;
 return pair.concat(rows);
}
async function rank(q,d,get,ok,lead,raw=q,relatedOnly=false,basis=null,neighbors=null){
 const cap=relatedOnly?8:12;
 if(!d.subjects)return lead;
 function stem(w){
   if(w.length<=4||w.endsWith('ss'))return w;
   if(/(ies|ied)$/.test(w))return w.slice(0,-3)+'y';
   return w.replace(/s+$/,'').replace(/(?:ing|ed|s|e)$/,'');
 }
 const words=q.split(' '),terms=new Set(words.map(stem));
 function cues(group){
   const scores=[];
   for(let [a,b,row] of d[group]||[]){
     a=a.split(' ').filter(Boolean);b=b.split(' ').filter(Boolean);
     const x=a.filter(w=>terms.has(w)),y=b.filter(w=>terms.has(w));
     const n=new Set([...x,...y]).size;
     if(!ok(row)||!x.length)continue;
     scores.push([n+x.length*.35+2/(a.length+b.length),row]);
   }
   return scores.sort((a,b)=>b[0]-a[0]);
 }
 const guides=cues('guides'),essay=cues('architecture');
 const model=/\b(qwen|gemma|deepseek|ouro|huginn|mamba|rwkv|mla|deltanet)\b/.test(q);
 const compare=/\b(layer|layers|parameter|parameters|attention|gemma|qwen|deepseek|mamba|expert|experts|moe|loop|depth|width|ouro|huginn|embedding)\b/.test(q);
 const useEssay=essay.length&&(model||lead[0]?.[0]==='parameter-history');
 const content=words.filter(w=>(w.length>2||/^\d{2}$/.test(w))&&!d.stop.includes(w)).map(stem);
 const selected=[...new Set(content)].slice(0,cap);
 const extra=[...new Set(words.filter(w=>(w.length===2||/^\d+$/.test(w))&&!d.stop.includes(w)&&!d.shortStop.includes(w)&&!selected.includes(w)))];
 const termsToRead=selected.concat(extra.slice(0,Math.min(2,cap-selected.length)));
 const forms=neighbors&&new Set(raw.normalize('NFKC').toLowerCase().match(/[a-z0-9]{2,}/g)||[]);
 if(neighbors)Object.assign(neighbors,{norm:0,scores:new Map(),locations:new Map()});
 const specific=new Map(),readings=new Map(),registry=new Map(),tags=[],relations=[],exercises=[],profiles=new Map(),support=new Map();
 const posts=await Promise.all(termsToRead.map(t=>get('terms/'+bucket(t,d.termBuckets)+'.json')));
 const alphabet='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_';
 const scores=new Map(),sections=new Map(),blocks=new Map(),local=new Map();
 posts.forEach(({entries,sections:source,blocks:parts,specific:field},j)=>{
   const t=termsToRead[j];
   const records=posts[j].registry;
   const codes=records&&Object.hasOwn(records,t)?records[t]:'';
   for(let i=0;i<codes.length;i+=3){
     const c=alphabet.indexOf(codes[i+2]);
     const k=alphabet.indexOf(codes[i])*128+alphabet.indexOf(codes[i+1])*2+(c>>5);
     const [s,n]=registry.get(k)||[0,0];
     registry.set(k,[s+c%32,n+1]);
   }
   const extra=posts[j].readings;
   const packed=extra&&Object.hasOwn(extra,t)?extra[t]:'';
   for(let i=0;i<packed.length;i+=3){
     const c=alphabet.indexOf(packed[i+2]);
     const k=alphabet.indexOf(packed[i])*128+alphabet.indexOf(packed[i+1])*2+(c>>5);
     const [s,n,named]=readings.get(k)||[0,0,0];
     readings.set(k,[s+c%16+(c&16?6:0),n+1,named+(c&16?1:0)]);
   }
   const votes=posts[j].support,weights=new Map();
   if(j<selected.length&&votes&&Object.hasOwn(votes,t)){
     const v=votes[t];
     for(let i=0;i<v.length;i+=2){
       const k=v[i],[score,n,hits]=support.get(k)||[0,0,0];
       weights.set(k,v[i+1]);
       support.set(k,[score+10+v[i+1],n+1,hits]);
     }
   }
   const keyed=Object.hasOwn(field,t)?field[t]:'';
   for(let pos=0;pos<keyed.length;pos+=3){
     const c=alphabet.indexOf(keyed[pos+2]);
     const k=alphabet.indexOf(keyed[pos])*128+alphabet.indexOf(keyed[pos+1])*2+(c>>5);
     const [value,count]=specific.get(k)||[0,0];
     specific.set(k,[value+c%32,count+1]);
     if(j<selected.length){
       const [total,n,hits]=support.get(k)||[0,0,0];
       support.set(k,[total+2*(c%32)+10*Number(weights.has(k)),n,hits+1]);
     }
   }
   if(j>=selected.length)return;
   if(neighbors&&posts[j].neighbors){
     for(const [word,vector] of Object.entries(posts[j].neighbors)){
       if(!forms.has(word)||stem(word)!==t)continue;
       neighbors.norm+=vector[0]**2;
       for(let n=1;n<vector.length;n+=2){
         const k=vector[n],[sum,count]=neighbors.scores.get(k)||[0,0];
         neighbors.scores.set(k,[sum+vector[n+1],count+1]);
       }
     }
   }
   const profile=posts[j].profiles;
   if(profile&&Object.hasOwn(profile,t)){
     const vector=profile[t];
     for(let i=0;i<vector.length;i+=2){
       const k=vector[i],[score,n]=profiles.get(k)||[0,0];
       profiles.set(k,[score+vector[i+1],n+1]);
     }
   }
   const roles=posts[j].tasks;
   if(roles&&Object.hasOwn(roles,t))tags.push(...roles[t]);
   const exercise=posts[j].exercises;
   if(exercise&&Object.hasOwn(exercise,t))exercises.push(...exercise[t]);
   const related=posts[j].relations;
   if(related&&Object.hasOwn(related,t))relations.push(...related[t]);
   const code=Object.hasOwn(entries,t)?entries[t]:'';
   const original=Object.hasOwn(source,t)?source[t]:'';
   const passage=Object.hasOwn(parts,t)?parts[t]:'';
   for(let i=0;i<passage.length;i+=4){
     const c=alphabet.indexOf(passage[i+2]);
     const k=alphabet.indexOf(passage[i])*128+alphabet.indexOf(passage[i+1])*2+(c>>5);
     const block=k*64+alphabet.indexOf(passage[i+3]);
     const [value,count]=blocks.get(block)||[0,0];
     blocks.set(block,[value+c%32,count+1]);
     if(count)local.set(k,Math.max(local.get(k)||0,(value+c%32)*(count+1)**.15));
   }
   for(let pos=0;pos<original.length;pos+=3){
     const c=alphabet.indexOf(original[pos+2]);
     const k=alphabet.indexOf(original[pos])*128+alphabet.indexOf(original[pos+1])*2+(c>>5);
     const [value,count]=sections.get(k)||[0,0];
     sections.set(k,[value+c%32,count+1]);
   }
   for(let pos=0;pos<code.length;pos+=3){
     const c=alphabet.indexOf(code[pos+2]);
     const k=alphabet.indexOf(code[pos])*128+alphabet.indexOf(code[pos+1])*2+(c>>5);
     const [s,n]=scores.get(k)||[0,0];
     scores.set(k,[s+c%32,n+1]);
   }
 });
 const matched=new Map([...scores].filter(([,v])=>v[0]>=14).map(([k,[s,n]])=>[k,s*n**.65]));
 const ranked=new Map([...matched].map(([k,s])=>[k,s/25]));
 const [subjects,actions,alternatives]=featureMatches(d,terms,posts.slice(0,selected.length));
 for(const [score,k] of subjects){
   const boosted=score+Math.min((matched.get(k)||0)/55,3);
   ranked.set(k,Math.max(ranked.get(k)||0,boosted));
 }
 const neighbours=new Map(selected.map((t,j)=>[t,Object.hasOwn(posts[j].pairs,t)?posts[j].pairs[t]:'']));
 const prox=phraseMatches(content,neighbours,alphabet);
 for(const [k,[hits,w]] of prox)ranked.set(k,(ranked.get(k)||0)+w*.8*hits);
 const tasks=new Map(actions.map(([s,k])=>[k,s+Math.min((matched.get(k)||0)/60,2)]));
 if(/\b(zip|download|downloadable|archive|script|syntax|checksum|hash|files?|offline|executable|bundle|utility|kit|unpack|contents|install)\b/.test(q)){
   const skip=new Set(['py','zip','experiments','experiment','products','evidenc','registry','lab']);
   for(const [k,description] of d.files){
     const tokens=description.split(' ').filter(t=>!skip.has(t));
     const overlap=tokens.filter(t=>terms.has(t));
     if(overlap.length>1||overlap.some(x=>x.length>5))tasks.set(k,2+overlap.length+overlap.length/(tokens.length+1));
   }
 }
 const best=[...tasks].sort((a,b)=>b[1]-a[1])[0];
 if(best)ranked.set(best[0],Math.max(ranked.get(best[0])||0,best[1]+1));
 const top=[...ranked].sort((a,b)=>b[1]-a[1]||a[0]-b[0]).slice(0,4);
 const passageIds=new Map(),located=neighbors?.locations||new Map();
 async function landing(k){
   const packet=await get('landing/'+(k%d.landingBuckets).toString(16).padStart(2,'0')+'.json');
   const slot=Math.floor(k/d.landingBuckets),row=packet.rows[slot];
   if(basis&&packet.basis)basis.set(row[0],packet.basis[slot]);
   located.set(row[2],k);
   return row;
 }
 if(relatedOnly){
   const exercise=taskChoice(exercises,true,8);
   if(exercise){
     const row=await landing(exercise[0]);
     return ok(row)?[row]:[];
   }
   if(relatedOnly==='exercise')return [];
   // Require several strong matches together in each related passage.
   const eligible=[...specific.keys()].filter(k=>specific.get(k)[1]>=4&&specific.get(k)[0]>=32);
   eligible.sort((a,b)=>specific.get(b)[0]-specific.get(a)[0]||(ranked.get(b)||0)-(ranked.get(a)||0)||a-b);
   return (await Promise.all(eligible.slice(0,2).map(landing))).filter(ok);
 }
 const candidates=(await Promise.all(top.map(async([k,s])=>{
   const row=await landing(k);
   passageIds.set(row[2],k);
   return [s,row];
 }))).filter(x=>ok(x[1]));
 if(useEssay){
   const contextual=/\b(rolling|sliding|window|latent|mla|grouped|head|heads|ring|slot|cyclic|token|tokens|cache|lookup|formula)\b/.test(q);
   candidates.push([essay[0][0]+(model?3.4:compare&&!contextual?1.8:0),essay[0][1]]);
 }
 candidates.sort((a,b)=>b[0]-a[0]);
 if(useEssay&&/\b(table|slider|plot|chart|graph|catalog|timeline|mib|gib|fit|rank|ranking|comparison|compare|side by side|swap)\b/.test(q)){
   const chart=candidates.find(([,r])=>r[3]==='Activity'&&r[2].includes('/architecture/'));
   if(chart)candidates.unshift([6,chart[1]]);
 }
 const guide=guides.filter(x=>x[0]>=2.35).slice(0,2).map(x=>x[1]),hits=candidates.map(x=>x[1]);
 const preferred=lead.filter((r,i)=>i===0&&(!['Reader','Chapter'].includes(r[3])||['unit-01','open-research-agenda-and-bibliography-plan'].includes(r[0])));
 if(model&&preferred.length&&preferred[0][0]!=='parameter-history')preferred.pop();
 if(preferred.length&&candidates[1]?.[0]>=4.2&&!['editor-test','parameter-history','notice-skill','notice-budget','last-shift-kit','withdrawal-drill','five-paths'].includes(preferred[0][0]))preferred.pop();
 if(preferred.length&&hits[0]?.[2]===preferred[0][2])hits.shift();
 const vectors=new Map(Object.entries(d.prior.common));
 selected.forEach((t,j)=>{
   const table=posts[j].topics;
   if(Object.hasOwn(table,t))vectors.set(t,table[t]);
 });
 const context=companion(q,d,stem,vectors);
 async function choose(){
   if(prox.size){
     const weight=([k,[hits,w]])=>w*hits+ranked.get(k);
     const [k,[hitsInText]]=[...prox].sort((a,b)=>weight(b)-weight(a))[0];
     if(hitsInText>=2){
       const row=await landing(k);
       if(ok(row))return hitsInText>=3?[row,...hits,...preferred,...guide,...lead]:[...preferred,row,...hits,...guide,...lead];
     }
   }
   if(best&&(!preferred.length||!candidates.length||best[1]+1>=candidates[0][0])){
     const k=best[0],action=await landing(k);
     if(ok(action))return [...preferred,action,...hits,...guide,...lead];
   }
   const slot=preferred.length?0:1;
   if(context&&ok(context)&&(!candidates[slot]||candidates[slot][0]<3||context[3]==='Activity')){
     if(hits.length&&(['Activity','Study'].includes(hits[0][3])||hits[0][0].endsWith('#withdrawal-drill')))
       return [...preferred,hits[0],context,...hits.slice(1),...guide,...lead];
     return [...(preferred.length?preferred:hits.slice(0,1)),context,...hits,...guide,...lead];
   }
   if(guide.length&&guides[0][0]>(candidates[0]?.[0]||0)+1.5)
     return [...preferred,guide[0],...hits,...guide.slice(1),...lead];
   if(hits.length>=2&&candidates[1][0]>=2.3)
     return [...preferred,...hits.slice(0,2),...guide.slice(0,1),...hits.slice(2),...lead,...guide.slice(1)];
   return [...preferred,...hits.slice(0,1),...guide.slice(0,1),...hits.slice(1),...lead,...guide.slice(1)];
 }
 // Keep the strongest section match independent of editorial topic boosts.
 async function original(rows){
   if(!rows.length||!sections.size)return rows;
   const relevance=([k,[s,n]])=>s*n**.15;
   const [top,[total,n]]=[...sections].sort((a,b)=>relevance(b)-relevance(a)||a[0]-b[0])[0];
   if(n<3||total<26)return rows;
   const second=rows.find(r=>r[2]!==rows[0][2]);
   const pair=second?[rows[0],second]:[rows[0]];
   if(pair.some(r=>['Kit','Activity','Essay'].includes(r[3])||r[0]==='parameter-history'))return rows;
   if(d.guides.some(([,,g],j)=>pair.includes(g)&&d.members[j].includes(top)))return rows;
   const source=await landing(top);
   if(!ok(source)||pair.some(r=>r[2]===source[2]))return rows;
   if(rows[0][3]!=='Passage'||preferred.some(r=>r[2]===rows[0][2])){
     if(n<4||total<33)return rows;
     return [rows[0],source,...rows];
   }
   const first=passageIds.get(rows[0][2]);
   const i=d.guides.findIndex(([,,g])=>pair.includes(g));
   if(i<0)return [source,...rows];
   const members=d.members[i];
   if(members.includes(first)&&ranked.get(first)>=Math.max(...members.map(k=>ranked.get(k)||0)))
     return [rows[0],source,...rows];
   return [source,d.guides[i][2],...rows];
 }
 function related(rows){
   if(!sections.size||!rows.length)return rows;
   const other=rows.find(r=>r[2]!==rows[0][2]);
   if(!other||[rows[0],other].some(r=>['Guide','Activity','Kit','Essay'].includes(r[3])||r[0]==='parameter-history'))return rows;
   if(/\b(zip|kit|script|archive|file|lab|download|click|slider|exercise|open|browser|chart|button)\b/.test(q))return rows;
   const weight=k=>sections.get(k)[0]*sections.get(k)[1]**.15;
   const order=[...sections.keys()].sort((a,b)=>weight(b)-weight(a)||a-b).slice(0,24);
   const [total,n]=sections.get(order[0]);
   if(n<3||total<22||order.slice(0,2).includes(passageIds.get(other[2])))return rows;
   const evidence=new Map(order.map((k,j)=>[k,weight(k)/weight(order[0])/(1+.13*j)]));
   const signals=new Map(guides.map(([s,r])=>[r[0],Math.min(5,s)]));
   const first=passageIds.get(rows[0][2]);
   let best=3,choice;
   d.guides.forEach(([,,g],i)=>{
     if(!ok(g))return;
     const members=d.members[i];
     if(!members.some(k=>evidence.has(k)&&k!==first))return;
     const support=members.filter(k=>evidence.has(k)).map(k=>evidence.get(k)).sort((a,b)=>b-a);
     const strength=support.slice(0,4).reduce((s,v,j)=>s+v*(4-j),0)+.65*(signals.get(g[0])||0);
     if(strength>best){choice=g;best=strength}
   });
   return choice?[rows[0],choice,...rows.slice(1)]:rows;
 }
 async function nearby(rows){
   if(!local.size||!sections.size||rows.length<2||preferred.length||model)return rows;
   if(/\b(zip|kit|script|archive|file|lab|download|click|slider|exercise|open|browser|chart|button|practice|interactive|command|calculator|tool|drill|bundle)\b/.test(q))return rows;
   const second=rows.find(r=>r[2]!==rows[0][2]);
   if(!second||[rows[0],second].some(r=>!['Passage','Guide'].includes(r[3])))return rows;
   const strength=([k,[value,count]])=>value*count**.15+(local.get(k)||0);
   const [top,[,n]]=[...sections].sort((a,b)=>strength(b)-strength(a)||a[0]-b[0])[0];
   if((local.get(top)||0)<28||n<3)return rows;
   const source=await landing(top);
   if(!ok(source)||[rows[0],second].some(r=>r[2]===source[2]))return rows;
   const guide=[rows[0],second].find(r=>r[3]==='Guide');
   return [guide||rows[0],source,...rows];
 }
 // Same integer feature order as source_edits in the downloadable client.
 // At most one new landing is loaded. Keep the remainder of the ranking.
 async function balance(rows){
   const second=rows.find(r=>r[2]!==rows[0][2]);
   if(!second)return rows;
   const pair=[rows[0],second],policy=d.selection;
   const leader=pair.map(r=>located.get(r[2])??d.shortcuts[r[0]]);
   const guide=d.guides.findIndex(([,,g])=>pair.some(r=>r[0]===g[0]));
   const counts=new Map();
   for(const group of d.members)for(const k of group)counts.set(k,(counts.get(k)||0)+1);
   const strength=k=>sections.get(k)[0]*sections.get(k)[1]**.15;
   const top=[...sections.keys()].sort((a,b)=>strength(b)-strength(a)||a-b).slice(0,3);
   const subjectScores=new Map(subjects.map(([s,k])=>[k,s]));
   function facts(k){
     if(!sections.has(k))return Array(8).fill(0);
     return [strength(k),sections.get(k)[1],+(k===top[0]),prox.get(k)?.[0]||0,
             ranked.get(k)||0,subjectScores.get(k)||0,
             +(guide>=0&&d.members[guide].includes(k)),counts.get(k)||0];
   }
   const activity=policy.activity.split(' ').some(w=>words.includes(w));
   const pref=preferred.length?(d.shortcuts[preferred[0][0]]??-1):null;
   const context=[selected.length,words.length,+activity,+(pref!==null),+pair.some(r=>r[0]==='parameter-history')];
   let limit=policy.margin,choice;
   for(const k of top){
     if(leader.includes(k))continue;
     const next=facts(k);
     for(const slot of [0,1]){
       if(!['Guide','Passage'].includes(pair[slot][3]))continue;
       const old=leader[slot],current=facts(old);
       const kinds=[slot,1-slot].flatMap(j=>['Guide','Passage','Activity'].map(kind=>+(pair[j][3]===kind)));
       const delta=[0,1,3,4,5,6,7].map(j=>next[j]-current[j]);
       const features=[...context,...next,...current.slice(0,6),+(old===pref&&sections.has(old)),
                       ...current.slice(6),slot,...kinds,...delta].map(x=>Math.floor(x+.5));
       let score=policy.bias;
       for(let tree of policy.trees){
         while(Array.isArray(tree))tree=features[tree[0]]<=tree[1]?tree[2]:tree[3];
         score+=tree;
       }
       if(score>limit){
         limit=score;
         const protect=slot===0||features[13]>features[5];
         choice=protect&&score<=policy.protect?undefined:[k,slot];
       }
     }
   }
   if(!choice)return rows;
   const [k,slot]=choice,source=await landing(k);
   if(!ok(source))return rows;
   pair[slot]=source;
   return [...pair,...rows];
 }
 // Same source choice and guide focus as match_sources in the file client.
 async function matchSources(rows){
   if(!specific.size)return rows;
   const pair=rows.slice(0,1),second=rows.find(r=>r[2]!==rows[0][2]);
   if(second)pair.push(second);
   const weights=new Map([...specific].map(([k,[v,n]])=>[k,Math.round(v*n**.15)]));
   const weight=k=>weights.get(k)||0;
   const stronger=(a,b)=>weight(a)>weight(b)||weight(a)===weight(b)&&a<b?a:b;
   const top=[...weights.keys()].reduce(stronger);
   const ids=pair.map(r=>located.get(r[2])??d.shortcuts[r[0]]??d.essays[r[0]]);
   const opened=new Set();
   for(const [j,row] of pair.entries()){
     if(row[3]!=='Guide'||['guide:receiver','guide:effects'].includes(row[0]))continue;
     const i=d.guides.findIndex(([,,g])=>g[0]===row[0]),members=d.members[i];
     const [root,fragment]=row[2].split('#reading-');
     const old=fragment?members[Number(fragment)-1]:undefined;
     const eligible=members.filter(k=>!ids.includes(k)&&specific.get(k)?.[1]>=2);
     const pick=eligible.length?eligible.reduce(stronger):undefined;
     const threshold=Math.max(16,weight(old)+18,ids.includes(top)?1.6*weight(old):0);
     if(pick!==undefined&&weight(pick)>=threshold){
       const pos=members.indexOf(pick)+1,r=row.slice();
       r[2]=root+'#reading-'+pos;
       r[4]='Start with passage '+pos+'. '+d.guides[i][2][4];
       pair[j]=r;
       opened.add(pick);
     }else if(old!==undefined)opened.add(old);
   }
   const rest=rows.filter(row=>pair.every(r=>row[0]!==r[0]));
   const gain=weight(top);
   if(gain<20)return [...pair,...rest];
   const candidates=[...weights.keys()].filter(k=>weight(k)>=20&&specific.get(k)[1]>=2)
     .sort((a,b)=>weight(b)-weight(a)||a-b).slice(0,3).filter(k=>!opened.has(k)&&!ids.includes(k));
   const sources=(await Promise.all(candidates.map(landing))).filter(ok);
   if(candidates[0]!==top||gain<24||!sources.length||located.get(sources[0][2])!==top)
     return [...pair,...sources,...rest];
   const activity=d.selection.activity.split(' ').some(w=>words.includes(w));
   let slot,limit=14;
   for(const [j,row] of pair.entries()){
     if(!['Passage','Essay'].includes(row[3])||ids[j]===undefined)continue;
     if(preferred.length&&(!j||row[0]===preferred[0][0]||specific.get(top)[1]<4))continue;
     if(!j&&(activity||gain<36||specific.get(top)[1]<3))continue;
     const current=weight(ids[j]);
     if(current<26&&gain-current>=limit){slot=j;limit=gain-current}
   }
   if(slot===undefined)return [...pair,...sources,...rest];
   const previous=pair[slot];
   pair[slot]=sources.shift();
   return [...pair,previous,...sources,...rest];
 }
 // Decode the same pre-order trees as passage_scores in the file client.
 function passageScorer(){
   const {nodes,offset}=d.passageRank;
   let at=0;
   function decode(){
     const field=alphabet.indexOf(nodes[at++]);
     const cut=64*alphabet.indexOf(nodes[at++])+alphabet.indexOf(nodes[at++]);
     return field===63?cut-2048:[field,cut,decode(),decode()];
   }
   const trees=[];
   while(at<nodes.length)trees.push(decode());
   return x=>{
     let value=offset;
     for(let tree of trees){
       while(Array.isArray(tree))tree=x[tree[0]]<=tree[1]?tree[2]:tree[3];
       value+=tree;
     }
     return 1/(1+Math.exp(-value/512));
   };
 }
 async function comparePassages(rows){
   if(!rows.length||!d.passageRank)return rows;
   const pair=[rows[0],rows.find(r=>r[2]!==rows[0][2])];
   if(!pair[1])return rows;
   const front=new Map();
   for(const [slot,r] of pair.entries()){
     if(!['Guide','Passage'].includes(r[3])||r[2].endsWith('/'))continue;
     const k=visibleSource(r,d,located);
     if(k===undefined||k>=d.passageCount||front.has(k))return rows;
     front.set(k,[slot,Number(r[3]==='Guide'),Number(preferred[0]?.[2]===r[2])]);
   }
   if(!front.size)return rows;
   const editorial=Object.values(d.shortcuts).some(k=>front.has(k));
   const roots=new Map(guides.map(([s,r])=>[r[0],s])),groups=new Map();
   d.guides.forEach(([,,r],j)=>{
     const strength=Math.round(10*(roots.get(r[0])||0));
     for(const k of d.members[j]){
       const [count,prior,weight]=groups.get(k)||[0,0,0];
       groups.set(k,[count+1,Number(prior||r===context),Math.max(strength,weight)]);
     }
   });
   const counts=new Map();
   for(const tag of tags){
     const k=Math.floor(tag/3);
     if(!counts.has(k))counts.set(k,[0,0,0]);
     counts.get(k)[tag%3]++;
   }
   const normalized=table=>new Map([...table].map(([k,[s,n]])=>[k,s*n**.15]));
   const fields=[ranked,normalized(sections),normalized(specific),local,
      new Map([...prox].map(([k,[h,w]])=>[k,h*w])),tasks,new Map(subjects.map(([s,k])=>[k,s])),
      new Map([...counts].filter(([,c])=>c[0]&&c[1]).map(([k,[a,b,c]])=>[k,a+b+c]))];
   const sources=new Set(front.keys());
   const orders=fields.map(field=>{
     const best=[...field].sort((a,b)=>b[1]-a[1]||a[0]-b[0]).slice(0,10);
     for(const [k]of best)sources.add(k);
     return [new Map(best.map(([k],i)=>[k,i+1])),best[0]?.[1]||0];
   });
   const action=Number(d.selection.activity.split(' ').some(w=>words.includes(w)));
   const score=passageScorer(),prob=new Map(),support=new Map();
   let rival;
   for(const k of [...sources].sort((a,b)=>a-b)){
     if(k>=d.passageCount)continue;
     const [pos,guide,lead]=front.get(k)||[-1,0,0];
     const x=[Number(pos===0),Number(pos===1),guide,lead,selected.length,action,...(groups.get(k)||[0,0,0]),
        ...(scores.get(k)||[0,0]),sections.get(k)?.[1]||0,specific.get(k)?.[1]||0,
        prox.get(k)?.[0]||0,...(counts.get(k)||[0,0,0])];
     fields.forEach((field,j)=>{
       const [order,top]=orders[j],value=field.get(k)||0;
       x.push(Math.round(value*10),order.get(k)||11,top?Math.round(100*value/top):0);
     });
     support.set(k,x);
     prob.set(k,score(x));
     if(!front.has(k)&&(rival===undefined||prob.get(k)>prob.get(rival)))rival=k;
   }
   const [a,b]=front.keys(),old=b===undefined||prob.get(a)<prob.get(b)?a:b;
   if(rival===undefined)return rows;
   const advantage=prob.get(rival)-prob.get(old),current=support.get(old),other=support.get(rival);
   if(advantage<=.10)return rows;
   const corroborated=!current[2]&&other[11]>=Math.max(3,current[11]+2)&&other[12]>=Math.max(5,current[12]+2)
     &&(!current[5]||other[15])&&(current[14]<2||other[14])&&(!current[7]||other[7]);
   if(front.size===1&&!corroborated)return rows;
   if(editorial&&!corroborated&&advantage<=.60&&(advantage<=.30||current[5]||current[11]>=2||other[11]<2))return rows;
   if(current[2]&&current[14]>=2&&!other[14])return rows;
   if((current[7]||current[8]&&current[15])&&!(other[7]||other[8]||other[15]))return rows;
   const row=await landing(rival);
   if(!ok(row))return rows;
   pair[front.get(old)[0]]=row;
   return [...pair,...rows];
 }
 function focusGuides(rows){
   if(!rows.length)return rows;
   const pair=[rows[0],rows.find(r=>r[2]!==rows[0][2])].filter(Boolean);
   if(!pair.some(r=>r[3]==='Guide'))return rows;
   const decisions=new Set(tags.filter(k=>k%3===1).map(k=>Math.floor(k/3)));
   const score=k=>{
     const [value,count]=specific.get(k)||[0,0];
     return Math.round(value*count**.15);
   };
   for(const [slot,row] of pair.entries()){
     if(row[3]!=='Guide')continue;
     const receiver=['guide:receiver','guide:effects'].includes(row[0]);
     if(receiver&&/\b(compare|comparison|both|extra|second|simulation|experiment|projections?|matched|equal|rate|counts?|closures?|\d+)\b/.test(q))continue;
     const i=d.guides.findIndex(([,,g])=>g[0]===row[0]),members=d.members[i];
     const old=visibleSource(row,d,located);
     const exclude=pair.length===2?visibleSource(pair[1-slot],d,located):undefined;
     if(old!==undefined&&old===exclude)pair[slot]=d.guides[i][2];
     const choices=members.filter(k=>k!==exclude).sort((a,b)=>score(b)-score(a)||a-b);
     const [best,runner]=choices;
     if(best===undefined||best===old||(specific.get(best)?.[1]||0)<2)continue;
     if(score(best)<Math.max(14,score(runner)+3))continue;
     if(old!==undefined&&old!==exclude){
       if(score(best)<score(old)+3||decisions.has(old)&&!decisions.has(best))continue;
       if(!(decisions.has(best)&&!decisions.has(old)||prox.has(best)&&!prox.has(old)||
           !specific.has(old)&&sections.get(best)?.[1]>=3))continue;
     }
     const pos=members.indexOf(best)+1,selected=row.slice();
     selected[2]=row[2].split('#')[0]+'#reading-'+pos;
     selected[4]='Start with passage '+pos+'. '+d.guides[i][2][4];
     pair[slot]=selected;
   }
   return [...pair,...rows.filter(r=>pair.every(item=>item[0]!==r[0]))];
 }
 async function focus(rows){
   const result=await focusBook(rows);
   if(registry.size){
     const strength=([,[s,n]])=>s*s*n;
     const best=[...registry].sort((a,b)=>strength(b)-strength(a)||a[0]-b[0])[0];
     const [k,[score,n]]=best;
     const second=result[1];
     const protectedResult=second&&(['Activity','Kit'].includes(second[3])||
        (second[2].startsWith('/products/evidence-registry/')&&second[2].includes('#'))||
        second[8]===true||(result[0][8]===true&&second[3]==='Guide'));
     const empirical=!/\b(?:would|if|should|must|suppose)\b/.test(q)&&new RegExp('(?:^| )('+d.intents.roles.studyQuery+')(?= |$)').test(q);
     if(n>=3&&score>=33&&strength(best)>=(empirical?3300:8100)){
       const row=await landing(k);
       const direct=empirical&&((score>=45&&row[2].includes('#run-'))||row[2].includes('#review-'));
       if(ok(row)&&(!protectedResult||direct)&&!result.slice(0,2).some(r=>r[2]===row[2]))result.splice(1,0,row);
     }
   }
   const choice=taskChoice(exercises,true,8);
   const instructions=/\b(jq|cli|shell|terminal|command)\b/.test(q);
   if(choice&&(!result.slice(0,2).some(r=>['Study','Evidence passage'].includes(r[3]))||
               (instructions&&result[1]?.[3]==='Guide'))){
     const [k]=choice;
     if((!result[1]||(['Guide','Passage','Activity'].includes(result[1][3])&&!result[1][2].startsWith('/architecture/')))&&
         result.slice(0,2).every(r=>visibleSource(r,d,located)!==k)){
       const row=await landing(k);
       if(ok(row)&&result.slice(0,2).every(r=>r[2]!==row[2]))result.splice(1,0,row);
     }
   }
   const winner=supportedChoice(support);
   if(winner!==undefined){
     const slots=[];
     for(let j=0;j<result.length&&slots.length<4;j++){
       if(slots.every(n=>result[n][2]!==result[j][2]))slots.push(j);
     }
     const position=slots.map(j=>visibleSource(result[j],d,located)).indexOf(winner);
     if(position>=2){
       const second=result[slots[1]],j=slots[position];
       if(['Passage','Guide'].includes(second[3])&&second[8]!==true&&
          (second[3]!=='Guide'||second[2].includes('#reading-'))&&['Passage','Guide'].includes(result[j][3]))
         result.splice(slots[1],0,result.splice(j,1)[0]);
     }
   }
   return result;
 }
 async function focusBook(rows){
   const chosen=await comparePassages(comparisonReading(await resolveSources(rows),d,raw,terms,posts,alphabet,ok));
   const result=focusGuides(chosen);
   const order=[...readings].sort((a,b)=>b[1][0]-a[1][0]);
   if(order.length){
     const [k,[score,n,named]]=order[0];
     const margin=score-(order[1]?.[1][0]||0);
     if(n>=3&&named>=2&&score>=35&&margin>=8){
       const slot=result[1]&&!['Guide','Passage'].includes(result[1][3])?2:1;
       const reading=await landing(k);
       if(ok(reading))result.splice(slot,0,reading);
     }
   }
   const specificEssay=result[1]?.[3]==='Essay'&&result[1][0]==='architecture:'+explicitComparison(key(raw||q),d);
   const related=taskChoice(relations,true)||
     (result[1]&&result[1][0]!=='parameter-history'&&!specificEssay&&profileChoice(profiles));
   if(related){
     const [k]=related;
     const source=row=>visibleSource(row,d,located);
     if(result.slice(0,2).every(row=>source(row)!==k)){
       if(!result[1]||['Guide','Passage','Essay'].includes(result[1][3])){
         const reading=await landing(k);
         if(ok(reading))result.splice(1,0,reading);
       }else if(result[2]&&['Kit','Activity'].includes(result[1][3])&&
                result[0][3]==='Passage'&&result[2][3]==='Passage'&&source(result[2])===k){
         [result[0],result[2]]=[result[2],result[0]];
       }
     }
   }
   return result;
 }
 async function resolveSources(rows){
   if(alternatives.length&&rows.length){
     const [value,route]=alternatives[0];
     const alternative=d.activitiesIndex.concat([...d.architecture,...d.guides].map(r=>r[2])).find(r=>r[0]===route);
     const rival=rows.find(r=>r[2]!==rows[0][2]);
     const sameChapter=rival&&rows[0][3]==='Passage'&&rival[3]==='Passage'&&
         rows[0][2].split('#')[0]===rival[2].split('#')[0];
     const guarded=rival&&(sameChapter||rival[3]==='Kit'||rival[0]==='parameter-history'&&(model||compare&&value<4)||
         rival[3]==='Activity'&&alternative[3]==='Guide');
     if(value>=3&&!guarded&&rows[0][3]!=='Kit'&&ok(alternative)&&alternative[2]!==rows[0][2])
       rows=[rows[0],alternative,...rows.slice(1)];
   }
   const selected=await nearby(related(await original(rows)));
   const companionIds=new Set(selected.slice(0,2).filter(r=>r[3]==='Passage').map(r=>passageIds.get(r[2])));
   const result=await matchSources(await balance(selected.map(r=>{
     if(r[3]!=='Guide'||['guide:effects','guide:receiver'].includes(r[0]))return r;
     const i=d.guides.findIndex(([,,v])=>v[0]===r[0]);
     const scores=d.members[i].map(k=>ranked.get(k)||0),best=Math.max(...scores);
     let n=best>=3&&scores.indexOf(best)===scores.lastIndexOf(best)?1+scores.indexOf(best):0;
     const text=d.members[i].map(k=>sections.get(k)?.[0]||0);
     const [first,second]=[...text,0].sort((a,b)=>b-a);
     if(first>=14&&first-second>=(n?5:1))n=1+text.indexOf(first);
     const members=d.members[i];
     if(n&&companionIds.has(members[n-1])){
       let score=0;
       members.forEach((k,j)=>{
         if(companionIds.has(k)||text[j]<14||sections.get(k)[1]<2)return;
         const strength=text[j]+(local.get(k)||0);
         if(strength>score){score=strength;n=j+1}
       });
     }
     if(!n)return r;
     const next=r.slice();
     next[2]+='#reading-'+n;
     next[4]='Start with passage '+n+'. '+next[4];
     return next;
   })));
   const choice=taskChoice(tags);
   if(choice){
     const [k,n]=choice;
     const visible=result.slice(0,2).map(r=>visibleSource(r,d,located));
     if(visible.includes(k)&&(visible[0]===k||n<5||result[1][3]!=='Guide'))return result;
     const source=await landing(k);
     const activity=d.selection.activity.split(' ').some(w=>words.includes(w));
     let slot=taskSlot(result,source,n,activity);
     if(slot===1&&visible.length>1&&n<6&&!(source[3]==='Activity'&&result[1][3]==='Guide'&&n>=5)){
       const incumbent=specific.get(visible[1])?.[0]||0;
       if(incumbent>=28&&incumbent>(specific.get(k)?.[0]||0))slot=2;
     }
     if(slot!==undefined&&ok(source))result.splice(slot,0,source);
   }
   return result;
 }
 const rows=await choose(),first=rows[0],second=rows.find(r=>r[2]!==first?.[2]);
 const direct=candidates[0]?.[1];
 const conflict=preferred.length&&direct?.[3]==='Passage'&&direct[2]!==first?.[2]&&candidates[0][0]>=4;
 if(conflict&&preferred[0][0]==='parameter-history')
   return focus([direct,...preferred,...rows]);
 if(!first||['parameter-history','five-paths'].includes(first[0])||
    ['Kit','Activity','Essay'].includes(second?.[3])||[...prox.values()].some(v=>v[0]>=3))return focus(rows);
 const lexical=new Map(guides.map(([s,r])=>[r[0],s]));
 let weight=3.5,choice;
 d.guides.forEach(([,,row],i)=>{
   if(!ok(row))return;
   const relevance=d.members[i].map(k=>Math.min(6,ranked.get(k)||0)).sort((a,b)=>b-a);
   const value=(lexical.get(row[0])||0)+(context?.[0]===row[0]?1.5:0)+
       [.45,.3,.2].reduce((s,x,j)=>s+x*(relevance[j]||0),0);
   if(value>weight){choice=row;weight=value}
 });
 if(choice&&conflict&&candidates[0][0]>weight)return focus([direct,first,choice,...rows]);
 return focus(choice?[first,choice,...rows]:rows);
}
async function lexical(query,get,ok){
 const terms=new Set(simple(query).split(' ').filter(x=>x.length>3&&!/^(that|this|what|when|where|which|from|have|does|with|would|about|should|could|there|then|will|their|into|show|need|they|than|your|some|more|make|were|book)$/.test(x)));
 if(!terms.size)return [];
 const hits=(await get('topics.json')).rows.filter(ok).map(row=>[row,[...new Set(row[6].split(' '))].filter(t=>terms.has(t)).length]);
 return hits.filter(x=>x[1]>=Math.min(2,terms.size)).sort((a,b)=>b[1]-a[1]).slice(0,5).map(x=>x[0].slice(0,6));
}
// Keep the requested outcome distinct from the participants of a worked example.
function evidenceRequest(query,intent,full){
 const parts=query.split(/(?<=[.!?])\s+/);
 if(parts.length!==2||parts[0].endsWith('?'))return full;
 const [intro,request]=parts.map(key);
 if(!new RegExp('(?:^| )('+intent.roles.assertion+')(?= |$)').test(intro))return full;
 if(/^(if|when|given|assume|suppose|unless|under|in this|for this|without) /.test(intro))return full;
 if(!/^(?:who|what|which|when|where|can|could|would|will|should|did|does|do|how|have|has|are|is|was|were|show|give|find) /.test(request))return full;
 if(request.split(' ').length<7)return full;
 const tail=request.replace(/^(?:is|are|was|were) there /,'');
 if(/\b(?:it|its|they|them|that|those|this|these|there|same|such|instead|above|former|latter)\b/.test(tail))return full;
 return request.split(' ').map(w=>Object.hasOwn(intent.variants,w)?intent.variants[w]:w).join(' ');
}
function fieldRequest(text){
 return /\b(how many|how often|how long|what (?:fraction|share|percentage|proportion|was)|did|were|could the)\b/.test(text)
   && /\b(?:before|after|without|with|when|once|within|excluding|by|among|still|on their own|than|spent|per|hours|including|while|actually|instead|stopped|prior to|minutes|turn(?:ed)? off)\b/.test(text);
}
function fieldNotice(text,rules,existing){
 const hit=(p,s=text)=>new RegExp('(?:^| )('+p+')(?= |$)').exec(s);
 if(hit(rules.reject))return;
 const main=text.split(/ excluding | except for | not counting /)[0];
 const machine=hit(rules.machine,main),person=hit(rules.human,main);
 if(machine&&(!person||machine.index<person.index)){
   if((main!==text||hit('no [a-z]+ was assigned|with no [a-z]+ assigned'))&&hit('drop|dropped|failed|lost|disconnect[a-z]*|cancel[a-z]*',main))
     return 'No runtime failure count is established here. Trace each eligible operation to its termination event. Separate system failures from user cancellations and unresolved cases before counting losses.';
   return;
 }
 if(!person&&!hit('staff hours|labor|labour'))return;
 if(hit('rerout[a-z]*|redirect[a-z]*|reassign[a-z]*')&&hit('sooner|faster|earlier|saved'))
   return 'No field result establishes either the rate of changed assignments or their time benefit. Log eligible decisions and actual changes by the responsible operators. Compare arrival times with a matched unchanged route under the same conditions. An earlier arrival alone cannot establish the effect of reassignment.';
 if(existing)return;
 const options=rules.observations.filter(([,patterns])=>patterns.every(p=>hit(p)));
 if(options.length===2&&options[0][0]==='duration'&&options[1][0]==='completion')options.pop();
 if(options.length!==1)return;
 const [kind,,notice]=options[0];
 const extra=rules.situations.find(([k,p])=>k===kind&&hit(p))?.[2];
 const controls=rules.controls.filter(([p])=>hit(p)).map(([,s])=>s);
 if(kind==='duration')controls.push(...rules.duration.filter(([p])=>hit(p)).map(([,s])=>s));
 return [notice,extra,...controls].filter(Boolean).join(' ');
}
function cohortNotice(text,policy){
 if(!policy)return;
 const hit=p=>new RegExp('(?:^| )('+p+')(?= |$)').test(text);
 if(!hit(policy.ask)||!hit(policy.people)||hit(policy.exclude))return;
 const events=policy.events.filter(([,p])=>hit(p));
 if(!events.length||events.slice(1).some(([k])=>k!=='performance'))return;
 const [event,,notice]=events[0];
 const conditions=new Map(policy.conditions.filter(([,p])=>hit(p)).map(([k,,s])=>[k,s]));
 if(event==='retention'&&!hit('skills?|knowledge|ability|abilities|proficiency|competence|memory|training'))return;
 if(event==='reversal'&&!hit('changed? (?:their )?minds?|after|following|once|upon'))return;
 if(event==='effort'&&hit('saves?|saved|faster|slower|waiting|reduced?|extra|savings'))return;
 if(['performance','detection'].includes(event)&&!conditions.size)return;
 if(event==='performance'&&hit('how long|how much|time to|faster|slower|first (?:try|attempt)|working alone'))return;
 if(event==='effort')conditions.delete('before');
 if(conditions.has('delay')||event==='retention'){
   const intervals=[...text.matchAll(new RegExp('(?:^| )('+policy.interval+')(?= |$)','g'))];
   if(event==='retention')conditions.delete('delay');
   if(intervals.length===1)conditions.set('delay','Use a follow-up interval of '+intervals[0][1]+'. Immediate scores cannot establish delayed performance.');
 }
 return [notice,...conditions.values()].join(' ');
}
function observationRecord(text,rules){
 const hit=p=>new RegExp('(?:^| )('+p+')(?= |$)').test(text);
 if(hit(rules.exclude)||!hit(rules.ask))return;
 const contexts=new Set(Object.keys(rules.contexts).filter(k=>rules.contexts[k].every(hit)));
 const found=rules.records.filter(([kind,tests])=>contexts.has(kind)&&tests.every(hit));
 if(found.length===1)return found[0][2];
}
function operatingNotice(text,design){
 const policy=design?.operating;
 if(!policy)return;
 const matches=p=>new RegExp('(?:^| )('+p+')(?= |$)').test(text);
 if(!matches(policy.ask)||!matches(policy.observed)||matches(policy.exclude))return;
 const choices=policy.measures.filter(([tests])=>tests.every(matches));
 if(choices.length===1)return choices[0][1];
}

function designNotice(text,design,reason,direct){
 if(!design)return reason;
 const fits=tests=>tests.every(t=>new RegExp('(?:^| )('+t+')(?= |$)').test(text));
 const match=slot=>design[slot]?.find(([tests])=>fits(tests))?.[1];
 const paired=match('paired');
 if(paired)return design.intro+' '+paired;
 const measure=match('measures');
 const qualifier=measure&&match('qualifiers');
 if(qualifier)return [design.intro,measure,qualifier].join(' ');
 const contrast=match('contrasts');
 if(reason&&!(direct&&contrast))return reason;
 const outcome=contrast||match('outcomes');
 if(!outcome)return reason;
 const condition=match('conditions');
 return [design.intro,outcome,condition].filter(Boolean).join(' ');
}
function measurementPlan(query,policy){
 if(!policy||Array.from(query).length>360)return;
 const raw=query.normalize('NFKC').toLowerCase().trim().replace(/\s+/g,' ').replaceAll('×','x').replaceAll('’',"'");
 if(new RegExp(policy.unsafe).test(raw))return;
 const parts=raw.split(/[.!?] +/);
 if(parts.length>2||raw.includes('? '))return;
 const clean=s=>(s.match(/[a-z]+(?:'s)?|[0-9]+(?:[.][0-9]+)?[%x]?/g)||[]).join(' ');
 const match=(pattern,s)=>new RegExp('(?:^| )('+pattern+')(?= |$)').exec(s);
 const ask=clean(parts.at(-1));
 if(!new RegExp(policy.ask).test(ask)||!match(policy.outside,ask)||match(policy.newSubject,ask))return;
 const before=parts.length===2?clean(parts[0]):'';
 const lead=before.replace(new RegExp(policy.attribution),'');
 const embedded=new RegExp('\\b(?:'+policy.embed+')').exec(ask);
 const reference=match(policy.refer,ask);
 let outcome,bounds='';
 if(lead&&reference&&match(policy.amount,lead)){
   const rest=ask.slice(reference.index+reference[0].length).trim();
   const split=match(policy.qualify,rest);
   if(!split)return;
   bounds=rest.slice(split.index).trim();
   outcome=lead;
 }else if(embedded)outcome=ask.slice(embedded.index+embedded[0].length);
 else return;
 const n=outcome.split(' ').length,m=bounds.split(' ').length;
 if(n<4||n>24||m>20||(bounds&&m<3)||match(policy.personal,outcome+' '+bounds))return;
 const select=(rules,text)=>rules.find(([terms])=>terms.every(p=>match(p,text)))?.[1];
 const context=before&&!bounds&&match(policy.context,outcome)?before:'';
 let action=select(policy.rules,outcome);
 if(context&&(!action||/^(?:they|it|that|this|these|those) /.test(outcome)))action=select(policy.rules,context+' '+outcome);
 if(!action)return;
 const control=select(policy.control,bounds||outcome);
 const result=[policy.prefix+' (“'+outcome+'”).',action];
 if(bounds)result.push('Apply the stated condition (“'+bounds+'”) to the comparison.');
 if(control)result.push(control);
 return result.join(' ');
}

function subjectBoundary(text,last,roles){
 if(!roles?.studySubjects)return null;
 const find=(pattern,s)=>new RegExp('(?:^| )('+pattern+')(?= |$)').exec(s);
 if(!find(roles.externalCheck,last)||/^(?:how (?:should|can|would|could|do) (?:i|we)|design|plan|suppose|what if) /.test(last))return null;
 const hits=roles.studySubjects.filter(r=>find(r.subject,text)&&find(r.outcome,text)&&find(r.question,last)&&!find(r.exclude,text));
 if(hits.length!==1)return null;
 const parts=[hits[0].reason];
 for(const [pattern,advice] of hits[0].conditions){
   const match=find(pattern,last);
   if(match)parts.push(advice.replace('{}',match[1]));
 }
 return parts.join(' ');
}

function studyFrame(query,frame){
 if(!frame)return;
 const raw=query.normalize('NFKC').toLowerCase().trim().replace(/\s+/g,' ').replaceAll('×','x').replaceAll('’',"'");
 const test=(name,text)=>new RegExp(frame[name]).test(text);
 if(test('unsafe',raw)||test('reject',raw))return;
 const parts=raw.split(/[.!?] +/);
 if(parts.length>2)return;
 const allowed=new Set(frame.vocabulary.split(' '));
 const match=(kind,text)=>new RegExp('(?:^| )('+frame[kind]+')(?= |$)').test(text);
 const clean=t=>(t.match(new RegExp(frame.token,'g'))||[]).join(' ');
 const number=new RegExp('^(?:'+frame.number+')$');
 const safe=s=>s.split(' ').every(w=>allowed.has(w)||w.endsWith("'s")&&allowed.has(w.slice(0,-2))||
   w.endsWith('s')&&allowed.has(w.slice(0,-1))||number.test(w));
 const lead=clean(parts[0]),request=clean(parts.at(-1));
 const linked=parts.length===2&&!raw.includes('? ')&&match('pointer',request)&&!test('newTopic',request);
 const focus=(linked||parts.length===2&&test('locate',request))&&match('signal',lead)?lead:request;
 let effect;
 if(focus===lead&&linked&&!test('attribution',lead)){
   effect=focus.replace(new RegExp(frame.prefix),'');
 }else{
   const m=focus.match(new RegExp(frame.claim));
   if(m)effect=m[1];
   else if(test('opening',focus))effect=focus.split(' ').slice(2).join(' ');
   else return;
 }
 let clause=focus!==request&&linked&&!test('short',request)?request:effect;
 const divider=effect.match(new RegExp(frame.interruption));
 if(divider){
   clause=effect.slice(divider.index+divider[0].length);
   effect=effect.slice(0,divider.index);
 }
 let bounds;
 for(const m of clause.matchAll(new RegExp('\\b(?:'+frame.condition+') ','g'))){
   const tail=clause.slice(m.index),n=tail.split(' ').length;
   if(n>=3&&n<=24&&safe(tail)&&(clause!==effect||match('signal',effect.slice(0,m.index).trim()))){
     bounds=tail;
     if(clause===effect)effect=effect.slice(0,m.index).trim();
     break;
   }
 }
 const tokens=effect.split(' ');
 if(!bounds||!match('signal',effect)||!safe(effect)||!test('amount',effect)||
   tokens.length<2||tokens.length>15||['a','the','of','at','or','on','with','by','to','per'].includes(tokens.at(-1)))return;
 const action=frame.actions.find(([p])=>new RegExp('(?:^| )('+p+')(?= |$)').test(effect))?.[1]||frame.default;
 return frame.template.replace('{effect}',effect).replace('{bounds}',bounds).replace('{action}',action);
}
function repeatMeasurements(text,policy){
 const hits=p=>new RegExp('(?:^| )('+p+')(?= |$)').test(text);
 const select=rows=>rows.filter(([tests])=>tests.every(hits)).map(([,action])=>action);
 const outcomes=select(policy.observables);
 if(!outcomes.length)return;
 const conditions=select(policy.conditions);
 for(const [p,requirement] of policy.facets)if(hits(p))conditions.push('Document '+requirement+'.');
 const contrast=hits(policy.contrast);
 if(!conditions.length&&!contrast)return;
 const parts=[policy.boundary,...outcomes.slice(0,2)];
 if(contrast)parts.push(select(policy.comparisons)[0]||policy.difference);
 return [...parts,...conditions.slice(0,2)].join(' ');
}
function jointEvidence(scope,last,policy){
 const reference=policy?.observables&&/\b(?:that|this|those|these|same) (?:result|finding|claim|effect|advantage|bound|outcome|difference)\b/.test(last);
 if(!reference&&last!==scope&&/^(?:how|what|which|did|was|were|where|has|have) /.test(last))scope=last;
 if(policy?.observables){
   scope=scope.replace(/\b(?:rather than|instead of) .*?(?=\b(?:on|using|at|under|with|when|for) |$)/g,'').trim();
   scope=scope.replace(/\bonly (?=[0-9]|one |two |three |four |five |six |seven |eight |nine |ten )/g,'');
   scope=scope.replace(/\bexcluding (?=(?:[a-z]+ ){0,2}(?:overlap|duplicates|contaminat|leakage))/g,'filtering ');
 }
 if(!policy||/\b(?:not|rather than|except|excluding|instead of|only|without (?:a |an )?(?:new|fresh|separate|different|changing))\b/.test(scope))return;
 if(/\b(?:who|that) (?:had |already )?(?:completed|finished)\b/.test(scope))return;
 scope=scope.replace(/\bto (?:finish|complete)\b/g,'');
 if(policy.observables){
   const result=repeatMeasurements(scope,policy);
   if(result)return result;
 }
 const items=policy.facets.filter(([pattern])=>new RegExp('(?:^| )('+pattern+')(?= |$)').test(scope)).map(([,text])=>text);
 if(items.length<2)return;
 const joint=items.slice(0,-1).join(', ')+(items.length>2?', and ':' and ')+items.at(-1);
 return policy.intro+' '+joint+'. '+policy.end;
}
function evidencePrediction(query,model){
 if(!model)return;
 const scores=model.bias.slice(),words=new Set(query.toLowerCase().match(/[a-z]{2,}/g)||[]);
 const alphabet='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_';
 for(const entry of model.terms.split(' ')){
   const [word,vector]=entry.split(':');
   if(!words.has(word))continue;
   for(let j=0;j<vector.length;j+=2){
     const code=64*alphabet.indexOf(vector[j])+alphabet.indexOf(vector[j+1]);
     scores[code>>9]+=code%512-256;
   }
 }
 const [a,b]=scores.map((_,k)=>k).sort((x,y)=>scores[y]-scores[x]);
 if(scores[a]>=0&&scores[a]-scores[b]>=12)return model.labels[a];
}
function measurementRequest(text,last,roles){
 if(last.startsWith('please '))last=text;
 const has=(role,s=text)=>new RegExp('(?:^| )('+roles[role]+')(?= |$)').test(s);
 if(!has('requestOutside')&&!has('invariant')&&!has('deliveryRate')){
   if(has('lessonObject')&&has('lessonAction'))return 'method';
   if(has('scopeWording')&&has('claimObject'))return 'method';
   if(has('operationalChoice')&&has('resourceGrant'))return 'method';
 }
 if(!has('procedure',last)&&!has('designRequirement',last)){
   const asked=key=>has(key,last);
   if(asked('originQuestion')&&asked('externalEvaluator')&&has('observedContrast')&&
      !asked('designOnly')&&!asked('methodFrame'))return 'externalStudy';
   if(asked('reportedStudy')&&!asked('methodFrame')&&
      asked('elsewhere')&&asked('researchers')&&asked('repeatStudy'))return 'externalStudy';
   if(asked('sweeping')&&asked('inference')&&!asked('localCondition'))return 'generalClaim';
   if(asked('observedQuestion')&&!asked('methodFrame')){
     if(asked('respondents')&&(asked('testimony')||asked('respondentAction')))return 'participantStudy';
     if(asked('fieldObservation')&&asked('fieldEvent'))return 'runtimeTrace';
   }
   if(has('finiteSet')&&has('localAnalysis')&&!has('field')&&!has('invariant')&&!has('sweeping')&&!has('retrieve'))return 'method';
   if(has('peopleStudy')&&has('peopleResult')&&has('humanAction'))return 'participantStudy';
   if(has('fieldMetric')&&has('liveDevice')&&has('observation'))return 'runtimeTrace';
   if(has('generalLaw')&&has('proveLaw')&&!has('localCondition'))return 'extrapolation';
   if(has('reviewQueue')&&has('reviewDelay')&&has('past'))return 'participant';
   if(has('pairedAssessment')&&has('assessedSkill'))return 'participant';
   if(has('respondentRating')&&has('ratingSubject'))return 'participant';
   if(has('measuredClock')&&has('clockDevice'))return 'runtime';
   if(has('magnitude')&&has('observedSetting')&&has('errorRate')&&has('observedChange'))return 'runtime';
   if(has('magnitude')&&has('effectSize')&&has('attribution')&&!has('restricted'))return 'runtime';
   if(has('fault')&&has('diagnosis')&&!has('counterfactual'))return 'runtime';
   if(has('morality')&&has('proofClaim'))return 'extrapolation';
   if(has('observedShare')&&has('latentOutcome')&&has('detection'))return 'runtime';
   if(has('economicOutcome')&&has('fieldOrganization')&&has('past'))return 'runtime';
   if(has('absoluteOutcome')&&has('extrapolate')&&has('systemProperty')&&
      !has('explanation')&&!has('localCondition'))return 'extrapolation';
   if(has('past')&&has('billingPeriod')&&has('serviceCharge'))return 'runtime';
   if(has('past')&&has('beneficiary')&&has('settled'))return 'participant';
   if(has('unbounded')&&has('dependable')&&!has('restricted'))return 'dominance';
   if(has('generalErasure')&&has('erasureAction')&&has('certainty'))return 'dominance';
   if(has('operationalTime')&&has('fieldIncident')&&has('fieldIntervention')&&has('deliveryRate'))return 'runtime';
 }
 if(has('localInquiry')&&!has('invariant')&&!has('retrieve')&&!/\b(?:actual|live|real|measured|participants?|deployed|replication|production)\b/.test(text))return 'method';
 if(has('dominance')&&!has('restricted')&&!has('explanation')&&!has('procedure',last))return 'dominance';
 if(has('humanWork')&&has('timeRecord')&&!has('procedure',last))return 'participant';
 if(!has('procedure',last)&&!has('designRequirement',last)){
   if(has('capacityRule')&&has('capacityUse')&&!has('explanation'))return 'dominance';
   if(!has('invariant')){
     if(has('deliveryRate')){
      if(has('unassisted')&&has('learnerAction'))return 'participant';
      if(has('externalUpdate')&&has('updateResult'))return 'runtime';
      if(has('actual')&&has('workBoundary'))return 'runtime';
     }
     if(has('actual')&&has('rosterCost')&&has('laborDelta'))return 'runtime';
     if(has('memoryGauge')&&has('memoryScreen')&&has('meter'))return 'runtime';
     if(has('actual')&&has('visibility')&&has('persistentWrite')&&has('deliveryRate'))return 'runtime';
     if(has('elapsedWork')&&has('computeStep')&&has('runScope')&&has('claim'))return 'runtime';
     if(has('deliveryRate')&&has('fieldPopulation')&&has('fieldOutcome'))return 'runtime';
     if(has('recommendation')&&has('practiceAction')&&!has('claim'))return 'method';
   }
 }
 if(!has('procedure',last)&&!has('invariant')&&!has('designRequirement',last)&&!has('investigator')&&has('claim')){
   if(has('staffDuration')&&has('workChange'))return has('operationalTime')?'runtime':'participant';
   if(has('actual')&&has('physicalService')&&has('liveDuration'))return 'runtime';
   if(has('deliveryPopulation')&&has('deliveryRate')&&has('delivered'))return 'runtime';
 }
 if(has('actual')&&!has('procedure',last)&&!has('designRequirement',last)){
   if(has('humanTime')&&has('humanWork')&&!has('operationalTime')&&(has('claim')||has('retrieve')||has('past')||text.split(' ').includes('paid')))return 'participant';
   if(has('quantile')||has('fieldBill'))return 'runtime';
 }
 if(!has('procedure',last)&&!has('designRequirement',last)){
   if(has('invariant')&&has('exposure'))return 'dominance';
   if(has('claim')&&has('humanWork')&&has('followThrough')&&!has('invariant'))return 'participant';
   if(has('quantile')&&has('customerLoad')&&!has('invariant'))return has('experiment')&&!has('outside')?'method':'runtime';
 }
 if(has('rateObservation')&&!has('procedure',last)&&!has('invariant'))return 'runtime';
 if(has('contractPremise')&&!has('absoluteClaim')&&!has('retrieve')&&!has('field')&&!has('meter'))return 'method';
 if(has('meter')&&has('physicalQuantity')&&!has('procedure',last))return 'runtime';
 if(!has('invariant')&&!has('retrieve')&&!has('field')&&(has('designRequirement',last)||has('mechanical')))return 'method';
 if(has('field')&&has('latencyMetric')&&has('claim')&&has('service'))return 'runtime';
 if(has('localCondition')&&!has('broadClaim')&&!has('field')&&!has('retrieve'))return 'method';
 if(has('interpret',last)&&!has('invariant',last)&&!has('retrieve')&&!has('claim',last))return 'method';
 if(!has('field')&&!has('invariant')&&!has('retrieve')&&(has('boundedOutcome')||has('possibility')))return 'method';
 if(has('localStudy')&&has('localAction')&&!has('field')&&!has('invariant')&&!has('retrieve'))return 'method';
 if(has('procedure',last)&&!has('invariant',last)&&!has('retrieve',last))return 'method';
 if(has('invariant')&&!has('explanation')){
   if(has('claim')&&!has('invariant',last)&&/^(did|has|have|was|were) /.test(last))return;
   return 'general';
 }
 if(!has('invariant')&&!has('retrieve')&&!has('population')){
   if(!has('outside')){
     if(has('design')&&has('requirement')&&!has('claim'))return 'condition';
     if(has('counterfactual')&&!has('claim'))return 'example';
     if(has('learner')&&has('mechanism')&&!has('claim'))return 'example';
   }
   if(has('partial')&&!has('service'))return 'example';
 }
 if(has('actor')&&has('past')&&!has('scenario')&&(has('experienceMetric')||has('activeTime')))return 'participant';
 if(has('scenario')&&has('decision')&&!has('outside')&&!has('past'))return 'example';
 if(has('conditional')&&has('scenario')&&!has('outside'))return 'condition';
 if((has('scenario')||has('experiment'))&&!has('outside'))return 'example';
 if(has('claim')){
   if(has('service')&&has('energyUnit'))return 'runtime';
   if(has('experience')&&has('experienceMetric'))return 'participant';
   if(has('service')&&has('operation')&&!has('behavior'))return 'runtime';
   if(has('population')&&has('behavior'))return 'participant';
 }
 if(has('concept')&&!has('claim')&&!has('device'))return 'concept';
}
// These flags belong to the two displayed passages, never to the query alone.
async function passageLimit(text,rows,basis,asks,load){
 let mask=0;
 for(const row of rows.slice(0,2))if(row[3]==='Passage')mask|=basis.get(row[0])||0;
 if(!mask||/\b(?:how (?:do|would|can|should|could) (?:i|we|you) (?!prove|know|conclude)|where (?:is|do|can)|design a|plan a|how to|how should|what would|what if|suppose|practice exercise|exercise file|worksheet|download|find the|show me the)\b/.test(text))return;
 const hit=p=>new RegExp('(?:^| )('+p+')').test(text);
 for(const [n,ask] of asks.entries()){
   if(!hit(ask))continue;
   for(const [flag,terms,notice] of await load(n))if((mask&flag)&&terms.every(hit))return notice;
 }
}
async function resolveQuery(query,d,get,collection=''){
 const i=d.intents,norm=key(query).split(' ').map(w=>i?.variants&&Object.hasOwn(i.variants,w)?i.variants[w]:w).join(' ');
 const explicit=/^[^\s]+(?:#|:|\/)[^\s]*$/u.test(query);
 async function sense(word){
   const group=i.clarify[word];
   const [gap,choices]=(await get('senses/'+group+'.json')).entries[word];
   return {gap,rows:choices.filter(ok),why:'Clarify'};
 }
 const ok=r=>!collection||r[3]===collection||collection==='Passage'&&r[3]==='Evidence passage';
 const [work,version]=reference(query);
 if(query.length>2&&['""','“”'].includes(query[0]+query.at(-1))){
   const literal=foldId(query.slice(1,-1));
   if(literal.endsWith('?')&&literal.split(' ').length>=5){
     const table=(await get('addresses/'+bucket(literal,2048)+'.json')).questions;
     const quoted=table?.[literal];
     if(quoted?.length){
       const rows=quoted.filter(ok);
       return {rows,change:!rows.length,why:'Question in the text. This locates the wording. Check the passage for evidence.',
               gap:rows.length?'':'This passage is outside the selected collection.'};
     }
   }
 }
 let all=await addresses(work,get);
 const phrase=simple(query);
 if(!all.length&&!explicit&&phrase.split(' ').length<=5&&foldId(query)!==phrase)all=await addresses(phrase,get);
 if(!all.length&&!explicit&&phrase.includes(' ')&&phrase.split(' ').length<=5){
   const word=phrase.split(' ').find(x=>x.length>3);
   if(word)all=(await addresses('~'+word,get)).filter(r=>(' '+simple(r[1])+' ').includes(' '+phrase+' '));
 }
 if(all.length){
   const rows=all.filter(ok);
   if(version&&rows.length&&!rows.every(r=>r[4].split(/[, ]/).includes(version)))return {rows,gap:'Edition mismatch. '+version+' is not documented as reviewed. Related work only.',why:'Work match only'};
   return {rows,change:!rows.length,why:rows.length>1?'Several records share this address':'Exact record',
     gap:rows.length?(!explicit&&i?.clarify&&Object.hasOwn(i.clarify,norm)?(await sense(norm)).gap:''):'This record is outside the selected collection.'};
 }
 if(explicit)return {rows:[],gap:'No such identifier in this edition. Check the ID or reopen the original edition.'};

 const request=readingRequest(query,i?.referral);
 if(request!==query)return resolveQuery(request,d,get,collection);
 const matches=(a,b)=>[a,b].every(source=>new RegExp('(?:^| )('+source+')').test(norm));
 const question=norm.replace(/^(tell me about|what about|explain|help with|show me|how about|what is|which|i need help with) (the )?/,'');
 if(i&&Object.hasOwn(i.clarify,question))return sense(question);
 const namedTerm=i&&meaningSubject(norm,i);
 if(namedTerm)return sense(namedTerm);
 const subject=i&&questionSubject(query,i,norm);
 const contrast=i&&decisionSense(subject,i,true);
 if(contrast)return sense(contrast);
 const decision=i&&decisionSense(subject,i);
 const topic=i&&subject===norm&&clarify(norm,i);
 const clarifyText=i&&(namedSense(norm,i)||(topic&&(decision||topic)));
 if(clarifyText)return sense(clarifyText);
 const scope=i?.roles?evidenceRequest(query,i,norm):norm;
 const evidenceMatch=(a,b)=>[a,b].every(source=>new RegExp('(?:^| )('+source+')').test(scope));
 const observed=Object.entries(i?.observations||{}).find(([,pattern])=>
   evidenceMatch(pattern,'how (many|much|long|often)|observed|measured|did |what (fraction|share|percentage|rate|was|were)|show me|give (the|me)|pull (the|up)|provide'))?.[0];
 const last=key(query.split(/[.?!]\s+/).at(-1));
 const except=(label,a,b)=>{
   const pattern=i?.exceptions?.[label];
   if(!pattern||label===observed)return false;
   const independent=label==='replication'&&/^(did|has|have|was|were) /.test(last)&&
     [a,b].every(s=>new RegExp('(?:^| )('+s+')').test(last));
   return new RegExp('(?:^| )(?:'+pattern+')').test(independent?last:(label==='model'||label==='model-name'?norm:scope));
 };
 const priority=label=>label===observed?-1:label==='replication'||evidenceMatch(i.prefer[label],'.')?i.ordering.indexOf(label):10;
 let candidates=i?.limits.filter(([label,a,b])=>evidenceMatch(a,b)&&!except(label,a,b))||[];
 const repeated=()=>candidates.some(r=>r[0]==='replication');
 const m=i?.measurement;
 const requested=m&&evidenceMatch(m.ask,'.')&&!evidenceMatch(m.design,'.')&&m.fields.find(([,subject,metric])=>evidenceMatch(subject,metric))?.[0];
 if(requested&&!repeated())candidates=[[requested,null,null,i.scope[requested]]];
 else if(!requested&&!observed&&i?.bounded&&evidenceMatch(i.bounded,'.'))candidates=candidates.filter(r=>r[0]==='replication');
 let methods=[];
 if((candidates.length||m&&evidenceMatch(m.design,m.protocol))&&!requested&&!observed&&m?.study.some(([a,b])=>evidenceMatch(a,b))){
   const study=await get('senses/evidence-methods.json');
   methods=study.related.filter(([a,b,row])=>evidenceMatch(a,b)&&ok(row)).map(r=>r[2]);
   candidates=[];
 }
 let purpose;
 if(i?.roles){
   purpose=measurementRequest(scope,last,i.roles);
   if(purpose==='extrapolation')purpose=candidates.some(r=>r[0]==='universal')?'general':'dominance';
   if(purpose==='externalStudy'){
     candidates=[['replication',null,null,'No independent replication of the requested result is established here.']];
   }else if(purpose==='generalClaim'){
     candidates=[['universal',null,null,i.scope.universal]];
   }else if(['participantStudy','runtimeTrace'].includes(purpose)&&!evidenceMatch(i.roles.investigator,'.')){
     const label=purpose==='participantStudy'?'participant':'runtime';
     candidates=[[label,null,null,i.scope[label]]];
   }else if(purpose==='method')candidates=[];
   else if(purpose==='dominance'&&!repeated())candidates=[['universal',null,null,i.scope.universal]];
   else if(purpose==='general'&&candidates.some(r=>r[0]==='universal')){
     candidates=candidates.filter(r=>r[0]==='universal');
   }else if((purpose==='participant'||purpose==='runtime')&&!repeated()){
     candidates=[[purpose,null,null,i.scope[purpose]]];
   }else if((purpose==='example'||purpose==='concept'||purpose==='condition')&&!observed){
     candidates=candidates.filter(([k])=>k==='replication'||(k==='universal'&&purpose!=='condition')||
        (k==='participant'&&purpose==='concept')||(k==='runtime'&&purpose!=='concept'));
   }
 }
 let record;
 if(i?.recordTrigger&&!methods.length&&!candidates.some(([k])=>k==='replication'||k==='universal')&&
    new RegExp('(?:^| )('+i.recordTrigger+')(?= |$)').test(key(query))){
   record=observationRecord(key(query),await get('senses/evidence-records.json'));
   if(record&&!candidates.length)return {gap:record,rows:[],why:'observation'};
 }
 if(!methods.length&&!repeated()&&!/^(?:where|design|plan|how (?:can|should|do|could|would) (?:i|we|you)|help me) /.test(last)){
   const studies=(i?.studyBounds||[]).flatMap((conditions,j)=>
     conditions.every(p=>new RegExp('(?:^| )('+p+')').test(norm))?[j]:[]);
   if(studies.length===1){
     const [row,reason]=(await get('senses/studies.json')).entries[studies[0]];
     if(ok(row))return {rows:[row],gap:reason+' See the linked passage for the scope of the evidence.',why:'study'};
   }
 }
 if(!methods.length&&!candidates.some(([k])=>['replication','universal'].includes(k))&&fieldRequest(norm)
    &&i.fieldActors&&new RegExp('\\b(?:'+i.fieldActors+'|labor|labour|excluding|except for|not counting)\\b').test(norm)){
   const gap=fieldNotice(norm,{...await get('senses/evidence-observation.json'),human:i.fieldActors},!!candidates.length);
   if(gap)return {rows:[],gap,why:'observation'};
 }
 const operational=i?.roles&&evidenceMatch(i.roles.operatorIndependence,'.')&&!evidenceMatch(i.roles.investigator,'.');
 if(operational&&repeated()){
   candidates=candidates.filter(([k])=>k!=='replication');
   if(!candidates.length&&evidenceMatch(i.roles.operation,i.roles.claim))candidates=[['runtime',null,null,i.scope.runtime]];
 }
 let suggestion=i?.roles&&evidenceMatch(i.roles.priorQuestion,'.')?null:evidencePrediction(scope,i?.boundary);
 if(operational&&suggestion==='replication')suggestion=null;
 if(!candidates.length&&!methods.length&&suggestion&&suggestion!=='reading'&&purpose!=='method'){
   candidates=[[suggestion,null,null,i.scope[suggestion]||'No independent replication is established by this search.']];
 }
 let limits=candidates.sort(([a],[b])=>priority(a)-priority(b))[0];
 const choices=[...(i?.families||[]),...(i?.topics||[]).map(([a,b,k,why])=>['topic',a,b,k,why])].filter(([label,a,b])=>matches(a,b)&&(!['architecture','model reference'].includes(label)||!except('model')||except('model-name')))||[];
 const lead=(target)=>d.quick.find(r=>r[0]===target&&ok(r));
 if(limits){
   if(['participant','runtime','replication'].includes(limits[0])){
     const gap=subjectBoundary(norm,last,i.roles);
     if(gap)return {gap,rows:[],why:'replication'};
   }
   if(['participant','runtime'].includes(limits[0])&&i?.roles&&/\b(?:whether|that|how often|how long)\b/.test(last)&&
      new RegExp('\\b(?:'+i.roles.externalCheck+')\\b').test(last)){
     const repeat=await get('senses/evidence-replication.json');
     if(measurementPlan(query,repeat.joint?.plan))limits=['replication',null,null,null];
   }
   const reasons=await get('senses/evidence-'+limits[0]+'.json');
   const outcome=clause=>reasons.outcomes.find(([pattern])=>
     [pattern].flat().every(p=>new RegExp('(?:^| )('+p+')').test(clause)))?.[1];
   const followup=last!==scope&&/^(how|what|which|did|was|were|where|has|have) /.test(last);
   const joint=studyFrame(query,reasons.joint?.frame)||measurementPlan(query,reasons.joint?.plan)||jointEvidence(scope,last,reasons.joint);
   const specific=(followup&&outcome(last))||outcome(scope);
   const direct=['participantStudy','runtimeTrace','generalClaim'].includes(purpose)&&limits[0]!=='replication';
   const units=operatingNotice(scope,reasons.design);
   const reason=units||joint||record||cohortNotice(last,reasons.design?.cohort)||designNotice(direct||followup?last:scope,reasons.design,specific,direct);
   const details=reasons.details.filter(([pattern])=>evidenceMatch(pattern,'.')).slice(0,2).map(r=>r[1]);
   let rows=reasons.related.filter(([a,b,row])=>evidenceMatch(a,b)&&ok(row)).map(r=>r[2]);
   if(/where do i try|can i practice|can i try/.test(norm)&&lead('notice-budget'))rows.unshift(lead('notice-budget'));
   const intro=typeof limits[3]==='number'?reasons.reasons[limits[3]]:limits[3];
   if(!rows.length&&(suggestion==='reading'||['participant','runtime','universal'].includes(limits[0]))){
     const mode=suggestion==='reading'?'reading':'exercise';
     rows=workedReadings(await rank(scope,d,get,ok,[],scope,mode),scope,d,ok);
   }
   if(!rows.length&&i?.roles&&!requested&&!observed&&
       evidenceMatch(i.roles.exampleContext,i.roles.exampleQuestion)&&!evidenceMatch(i.roles.requestOutside,'.')){
     const passages=new Map();
     for(const row of await rank(norm,d,get,ok,[],query)){
       if(['Passage','Guide'].includes(row[3])&&ok(row))passages.set(row[2],row);
     }
     rows=workedReadings([...passages.values()].slice(0,2),norm,d,ok);
   }
   const gap=(reason||[intro,...details].join(' '))+(rows.length?' Related reading only.':'');
   return {gap,rows,why:limits[0]};
 }
 const quotation=foldId(query.replace(/^[“”"]+|[“”"]+$/gu,''));
 if(quotation.endsWith('?')&&quotation.split(' ').length>=5){
   const table=(await get('addresses/'+bucket(quotation,2048)+'.json')).questions;
   const rows=table?.[quotation]?.filter(ok);
   if(rows?.length)return {rows,why:'Question in the text. Read the surrounding passage.'};
 }
 // Match the complete name only after checking the evidence boundary.
 if(!methods.length&&d.namedReading){
   const mention=foldId(query).replace(/[?!]+$/,'').trim().match(new RegExp(d.namedReading));
   const name=mention?.[1].replace(/^[ “"”]+|[ “"”]+$/gu,'');
   if(name?.includes(' ')&&!/[?#:]/.test(name)){
     const items=await addresses(name,get);
     const extra=(await get('addresses/'+bucket(name,2048)+'.json')).readings;
     const more=extra&&Object.hasOwn(extra,name)?extra[name]:[];
     if(items.length&&(more.length||items.every(r=>['Passage','Evidence passage','Source','Essay','Guide','Paper'].includes(r[3])))){
       const selected=items.concat(more.filter(r=>!items.some(v=>v[2]===r[2]))).filter(ok);
       return {rows:selected,change:!selected.length,why:'Named reading. Check the passage and its stated limits.',
               gap:selected.length?'':'This reading is outside the selected collection.'};
     }
   }
 }
 const v=key(query),compact=v.replaceAll(' ','');
 const models=d.quick.filter(r=>r[3]==='Model'&&ok(r)&&(['gemma','qwen','deepseek','huginn','ouro'].includes(compact)&&key(r[1]).startsWith(compact)||[r[1],r[0],r[1].replace(/-(pt|it|instruct|base)$/i,'')].some(t=>key(t).replaceAll(' ','')===compact)||
  /^(qwen|gemma|deepseekv)\d+(\.\d+)?$/.test(compact)&&key(r[1]).startsWith(v+' ')));
 if(models.length)return {rows:models,why:'Checkpoint family'};
 const {targets=[]}=investigate(norm,d);
 const ids=choices.length?choices.map(r=>r[3]):targets;
 const leads=ids.filter(k=>k!=='parameter-history'||!except('model')||except('model-name')).map(lead).filter(Boolean);
 const basis=new Map(),neighbors={};
 const rows=(await rank(norm,d,get,ok,leads,query,false,basis,neighbors)).filter((r,j,a)=>a.findIndex(t=>t[2]===r[2])===j);
 if(/\b(loop|loops|repeated|recurrence|recurrent|shared|tied)\b/.test(norm)&&
    /\b(copies|stored|storage|weights|parameters)\b/.test(norm)&&
    rows.length>2&&rows.slice(0,2).every(r=>r[3]==='Passage')){
   const chart=rows.findIndex(r=>r[0]==='parameter-history');
   if(chart>1)rows.splice(1,0,rows.splice(chart,1)[0]);
 }
 if(methods.length){
   const combined=[...methods,...rows];
   return {rows:combined.filter((r,j)=>combined.findIndex(t=>t[2]===r[2])===j),
           why:'Inspect the method and its limits. A procedure alone supplies no independent outcome.'};
 }
 const offer=decision||(i&&competingReading(subject,i,clarify(subject,i,true)));
 if(offer){
   const suggestion=await sense(offer);
   return {...suggestion,rows:[...rows,...suggestion.rows.filter(r=>!rows.some(t=>t[2]===r[2]))]};
 }
 if(rows.length){
   let selected=workedReadings(rows,norm,d,ok);
   const gap=await passageLimit(last,selected,basis,i?.passageAsks||[],
                               async n=>(await get('senses/evidence-passages-'+n+'.json')).rules);
   if(gap)return {rows:selected,gap,why:'Evidence scope'};
   const reranked=neighborChoice(selected,d,neighbors);
   if(reranked!==selected&&!await passageLimit(last,reranked,basis,i?.passageAsks||[],
         async n=>(await get('senses/evidence-passages-'+n+'.json')).rules))selected=reranked;
   return {rows:selected,why:choices.length&&lead(choices[0][3])?.[2]===rows[0][2]?choices[0][4]:'Related passage · topic or text match'};
 }
 const fallback=await lexical(query,get,ok);
 // Keep exact results and quoted or structured requests outside spelling help.
 if(!fallback.length&&i&&question!==norm&&/^[a-z]{4,24}$/.test(question)&&/^[a-zA-Z ]+[?]?$/.test(query)){
   const possible=new Set();
   for(let j=0;j<question.length-1;j++){
     const candidate=question.slice(0,j)+question[j+1]+question[j]+question.slice(j+2);
     if(candidate!==question&&Object.hasOwn(i.clarify,candidate))possible.add(candidate);
   }
   if(possible.size===1){
     const [word]=possible,suggestion=await sense(word);
     if(suggestion.rows.length)return {...suggestion,gap:'Did you mean “'+word+'”? '+suggestion.gap};
   }
 }
 return {rows:fallback,why:'Shared terms in the chapter question or title'};
}
// Pinned search entries carry the complete SHA-256 in standard Base64.
// Some offline readers provide Web Crypto without a browser's btoa.
function digestBase64(bytes){
 if(bytes.toBase64)return bytes.toBase64();
 if(typeof btoa==='function')return btoa(String.fromCharCode(...bytes));
 const abc='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
 let text='';
 for(let i=0;i<bytes.length;i+=3){
   const n=(bytes[i]<<16)|(bytes[i+1]<<8)|bytes[i+2];
   text+=abc[n>>18]+abc[(n>>12)&63]+(i+1<bytes.length?abc[(n>>6)&63]:'=')+(i+2<bytes.length?abc[n&63]:'=');
 }
 return text;
}
function decodeRules(source){
  const alphabet='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_';
  let decoded='';
  for(const token of source.match(/[^@]+|@@|@.{4}|@/g)){
    if(token==='@@')decoded+='@';
    else if(token.startsWith('@')){
      const digits=Array.from(token.slice(1),c=>alphabet.indexOf(c));
      const [a,b,c,n]=digits,start=a*4096+b*64+c;
      if(digits.length!==4||digits.includes(-1)||start+n+6>decoded.length)throw Error('Invalid search reference');
      decoded+=decoded.slice(start,start+n+6);
    }else decoded+=token;
  }
  return JSON.parse(decoded);
}

function unpackSearch(index){
 if(!Object.hasOwn(index,'vocabulary'))return;
 if(Object.hasOwn(index,'postings80')){
   const [groups,keys,names]=index.postings80,alphabet='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_!#$%&()*+,./:;=?';
   const digit=c=>{
     const v=alphabet.indexOf(c);
     if(v<0)throw Error('Invalid section digit');
     return v;
   };
   const number=(s,i)=>80*digit(s[i])+digit(s[i+1]);
   if(keys.length%3||groups.some(g=>g.length%2))throw Error('Truncated section index');
   index.members=groups.map(g=>Array.from({length:g.length/2},(_,i)=>number(g,i*2)));
   index.subjects=[];
   let used=0;
   for(let i=0;i<keys.length;i+=3){
     const key=keys.startsWith('~~',i)?names[used++]:number(keys,i);
     index.subjects.push([key,digit(keys[i+2])]);
   }
   if(used!==names.length)throw Error('Subject name count mismatch');
   delete index.postings80;
 }
 if(Object.hasOwn(index,'routesWire')){
   Object.assign(index,decodeRules(index.routesWire));
   delete index.routesWire;
 }
 if(Object.hasOwn(index,'wire')){
   index.intents={...index.intents,...decodeRules(index.wire)};
   delete index.wire;
 }
 const words=index.vocabulary.split(' ');
 delete index.vocabulary;
 function expand(value){
   if(typeof value==='string'){
     return value.replace(/~(~|[a-z0-9]{2})/g,(_,code)=>{
       if(code==='~')return '~';
       const word=words[parseInt(code,36)];
       if(!word)throw Error('Invalid search vocabulary');
       return word;
     });
   }
   if(value && typeof value==='object')for(const k of Object.keys(value))value[k]=expand(value[k]);
   return value;
 }
 expand(index.intents);
 if(index.selection)expand(index.selection);
 for(const row of index.activitiesIndex||[])row[4]=expand(row[4]);
 for(const row of index.guides.concat(index.architecture||[])){
   row[0]=expand(row[0]);row[1]=expand(row[1]);row[2][4]=expand(row[2][4]);
 }
}
async function verifiedRead(path,revision,read) {
 // A coherent set of files from another rollout can share this book SHA.
 // Check the page as well as the pinned data, including on older open pages.
 if(typeof document!=='undefined'&&trustedEdition.frontend&&
    document.querySelector('meta[name="atlas-build"]')?.content!==trustedEdition.frontend)
   throw Error('Page version changed. Reload before continuing.');
 if(revision!==trustedEdition.book)throw Error('Revision mismatch');
 async function checked(file,digest,compact=false){
   if(!digest)throw Error('Changed input');
   let bytes;
   try{bytes=await read(file)}catch{throw Error('Transport failure')}
   const hash=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
   const observed=compact?digestBase64(hash):Array.from(hash,x=>x.toString(16).padStart(2,'0')).join('');
   if(observed!==digest)throw Error('Changed input');
   const obj=JSON.parse(new TextDecoder().decode(bytes));
   if((obj.source_commit||obj.book)!==revision)throw Error('Revision mismatch');
   if(file==='explore/seek.json')unpackSearch(obj);
   if(file.startsWith('explore/senses/evidence-')&&Object.hasOwn(obj,'evidenceWire')){
     Object.assign(obj,decodeRules(obj.evidenceWire));
     delete obj.evidenceWire;
   }
   return obj;
 }
 const k=path.startsWith('agent/sections/')?'s'+bucket(path,trustedEdition.sectionBuckets)
                                          :bucket(path,trustedEdition.buckets);
 const d=await checked('explore/integrity/'+k+'.json',trustedEdition.pins[k]);
 let name=path;
 if(trustedEdition.folders&&!path.startsWith('agent/sections/')){
   const split=path.lastIndexOf('/'),folder=trustedEdition.folders.indexOf(path.slice(0,split));
   if(folder<0||!path.endsWith('.json'))throw Error('Resource outside edition');
   name=folder+'/'+path.slice(split+1,-5);
 }
 return checked(path,Object.hasOwn(d.entries,name)?d.entries[name]:undefined,
                trustedEdition.searchDigest==='base64'&&!path.startsWith('agent/sections/'));
}
