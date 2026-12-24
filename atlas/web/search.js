(() => {
 const form=document.getElementById('ask'),q=form.elements.question,kind=form.elements.collection,
 results=document.getElementById('hits'),state=document.getElementById('search-status'),
 rev=document.querySelector('[name=book-revision]').content,resources=new Map();
 async function get(file){
   if(!resources.has(file))resources.set(file,verifiedRead('explore/'+file,rev,async path=>{
     const r=await fetch(asiMount+'/'+path);if(!r.ok)throw Error();return r.arrayBuffer();
   }).catch(e=>{resources.delete(file);throw e}));
   return resources.get(file);
 }
 const link=(label,url)=>{const a=document.createElement('a');a.textContent=label;a.href=url;return a};
 function show(row,why,lesson){
   const [id,title,url,type,hint]=row,li=document.createElement('li'),h=document.createElement('h2'),meta=document.createElement('small'),info=document.createElement('p');
   meta.textContent=type+' · '+why+' · '+rev.slice(0,9);
   const worked=['Passage','Activity'].includes(type)&&url.endsWith('--worked');
   h.append(link(worked?title+' · Worked explanation':title,url));li.append(meta,h);
   if(worked)li.append(link('Try it first',url.slice(0,-8)));
   info.textContent=lesson?lesson[1]+'. Compare with '+lesson[2]+'. '+lesson[3]+' '+lesson[4]+'.':hint;
   li.append(info);
   if((type==='Passage'||type==='Essay')&&row[7]){
     const notes=document.createElement('div');
     for(const [label,key] of row[7]){
       const item=document.createElement('p');
       item.append(link('Open · '+label,url.split('#')[0]+'#'+key));notes.append(item);
     }
     li.append(notes);
   }
   if(id==='parameter-history')li.append(link('Test two 48-layer Gemma 12B stacks','/explore/gemma/'));
   if(type==='Model'||type==='Proof'||type==='Case')li.append(document.createTextNode(' '+id));
   results.append(li);
 }
 const mode=form.elements.mode,volume=form.elements.volume;
 const pins=JSON.parse(document.getElementById('text-pins').textContent);
 function controls(){
   document.getElementById('within-label').hidden=mode.value!=='text'||volume.value!=='all';
   kind.hidden=mode.value!=='leads';volume.hidden=mode.value!=='text';
   document.getElementById('lead-limit').hidden=mode.value!=='leads';
 }
 for(const r of mode)r.onchange=controls;
 volume.onchange=controls;
 const within=form.elements.within;
 within.onchange=()=>{
   if(q.value.trim()&&mode.value==='text'&&volume.value==='all')form.requestSubmit();
 };
 async function catalogue(text,type){
   const data=await get('collections.json');
   const phrase=text.toLowerCase().replace(/\s+/g,' ');
   const groups=[[],[],[],[]],seen=new Set();
   for(const row of data.rows){
     const [id,title,url,group,note]=row;
     if(type&&group!==type)continue;
     const heading=title.toLowerCase(),identity=id.toLowerCase();
     const tier=heading===phrase||identity===phrase?0:heading.startsWith(phrase)?1:
       heading.includes(phrase)||identity.includes(phrase)?2:note.toLowerCase().includes(phrase)?3:-1;
     if(tier>=0)groups[tier].push(row);
   }
   const rows=groups.flat().filter(row=>{
     if(seen.has(row[2]))return false;
     seen.add(row[2]);return true;
   });
   return {rows,why:'Literal match',gap:!rows.length&&type?'No matching '+type.toLowerCase()+' records. Try every type or choose a volume for full text.':''};
 }
 // Filter the selected Quarto volume in its existing document order.
 async function literal(text,prefix){
   if(!Object.hasOwn(pins,prefix))throw Error('Unknown volume');
   const path='/'+prefix+'search.json';
   if(!resources.has(path))resources.set(path,(async()=>{
     const response=await fetch(asiMount+path);if(!response.ok)throw Error('No index');
     const bytes=await response.arrayBuffer();
     const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('');
     if(hash!==pins[prefix])throw Error('Wrong edition');
     return JSON.parse(new TextDecoder().decode(bytes));
   })().catch(err=>{resources.delete(path);throw err}));
   const docs=await resources.get(path),found=[],phrase=text.toLowerCase();
   for(const item of docs){
     const pos=(item.text||'').toLowerCase().indexOf(phrase);
     if(pos===-1&&!(item.title||'').toLowerCase().includes(phrase))continue;
     // Quarto indexes also contain shared product records and links into
     // sibling volumes. A volume filter must apply to the destination.
     const url=new URL(item.href,location.origin+'/'+prefix);
     if(url.origin!==location.origin||!url.pathname.startsWith('/'+prefix))continue;
     if(!prefix&&/^\/(?:products|reader|papers)\//.test(url.pathname))continue;
     const start=Math.max(0,pos-64);
     found.push([item.objectID,item.section||item.title,url.pathname+url.hash,'Text',(item.text||'').slice(start,start+250)]);
   }
   return {rows:found,why:'Literal match'};
 }
 let run=0;
 async function search(){
   const seq=++run,query=q.value.trim(),v=key(query),lower=query.toLowerCase();
   results.replaceChildren();state.textContent='';
   if(!v||query.length>320){state.textContent='Enter a question or identifier up to 320 characters.';return}
   state.textContent='Looking in this edition…';
   try{
     let d={lessons:{}},reply;
     if(!trustedEdition.reading&&mode.value==='leads'){
       d=await get('seek.json');
       reply=await resolveQuery(query,d,get,kind.value);
     }else{
       const exact=mode.value==='exact'||!trustedEdition.reading&&(/^(?:[a-z][a-z_-]*:|[a-z0-9_-]+[#.])|^ext_/i.test(query));
       if(exact){
         const rows=await addresses(query,get);
         reply={rows,why:'Exact address',gap:!rows.length?'Unknown identifier in this edition. Check spelling or browse the source and study indexes.':rows.length>1?'Ambiguous address. Check the identity before citing.':''};
       }else if(volume.value==='all')reply=await catalogue(query,within.value);
       else reply=await literal(query,volume.value);
     }
     const {gap,rows:selected,why,change}=reply;
     if(seq!==run)return;
     const notice=gap||(selected.length?why.replace(/\.$/,'')+'. Check the evidence label before citing.':'No matching record in this edition. Try a title or explicit ID.');
     state.textContent=notice;
     if(change){
       const b=document.createElement('button');b.textContent='Search all collections';
       b.onclick=()=>{kind.value='';form.requestSubmit()};state.append(' ',b);
     }
     if(selected.length){
       const pageSize=20;
       let start=0;
       function display(){
         results.replaceChildren();
         const end=Math.min(start+pageSize,selected.length);
         state.textContent=notice+' · '+(start+1)+'–'+end+' of '+selected.length;
         for(const r of selected.slice(start,end))show(r,why,d.lessons[r[0]]);
         for(const [label,delta] of [['Previous matches',-pageSize],['Next matches',pageSize]]){
           if(start+delta<0||start+delta>=selected.length)continue;
           const btn=document.createElement('button');btn.textContent=label;btn.type='button';
           btn.onclick=()=>{start+=delta;display();results.querySelector('a')?.focus()};state.append(' ',btn);
         }
         if(selected.some(r=>r[3]==='Source'))state.append(' ',link('Filter by author, chapter or year','/explore/library/'));
       }
       display();
     }
     state.tabIndex=-1;
     if(document.activeElement===q||form.contains(document.activeElement))state.focus({preventScroll:true});
   }catch{state.textContent='Search data unavailable or out of date. Retry or use the book directory below.'}
 }
 // Keep new questions out of copied addresses. Existing public heading links
 // and old bookmarks still use #q=. Back and Forward restore the tab's state.
 function restore(){
   const preset=location.hash.startsWith('#q=')?location.hash.slice(1):location.search;
   const p=new URLSearchParams(preset);
   const saved=!preset&&history.state?.atlasSearch;
   q.value=saved?.text||p.get('q')||'';
   kind.value=saved?.collection||p.get('kind')||'';
   const requested=saved?.mode||(preset?'leads':'text');
   mode.value=trustedEdition.reading&&requested==='leads'
     ? (/^(?:[a-z][a-z_-]*:|[a-z0-9_-]+#|ext_)/i.test(q.value)?'exact':'text') : requested;
   volume.value=saved?.volume??(preset?'':'all');
   within.value=saved?.within||'';controls();
   if(q.value)search();else{++run;results.replaceChildren();state.textContent=''}
 }
 form.onsubmit=e=>{
   e.preventDefault();
   history.pushState({atlasSearch:{text:q.value,collection:kind.value,mode:mode.value,volume:volume.value,within:within.value}},'',location.pathname);
   search();
 };
 form.onreset=()=>{
   ++run;results.replaceChildren();state.textContent='';
   history.replaceState(null,'',location.pathname);setTimeout(()=>{controls();q.focus()},0);
 };
 addEventListener('popstate',restore);
 if(typeof resolveQuery==='function'){
   q.disabled=false;
   form.querySelector('button').disabled=false;
   restore();
 }else state.textContent='Search unavailable. Use the chapter directory below.';
})();
