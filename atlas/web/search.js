(() => {
 const form=document.getElementById('ask'),q=form.elements.question,kind=form.elements.collection,
 results=document.getElementById('hits'),state=document.getElementById('search-status'),
 rev=document.querySelector('[name=book-revision]').content,resources=new Map();
 async function get(file){
   if(!resources.has(file))resources.set(file,fetch('/explore/'+file).then(async r=>{
     if(!r.ok)throw Error();const d=await r.json();if(d.book!==rev)throw Error();return d;
   }).catch(e=>{resources.delete(file);throw e}));
   return resources.get(file);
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
     const {gap,rows:selected,why,change}=await resolveQuery(query,d,get,kind.value);
     if(seq!==run)return;
     state.textContent=gap||(selected.length?why+'. Check the evidence label before citing.':'No matching record in this edition. Try a title or explicit ID.');
     if(change){
       const b=document.createElement('button');b.textContent='Search all collections';
       b.onclick=()=>{kind.value='';form.requestSubmit()};state.append(' ',b);
     }
     for(const r of selected.slice(0,20))show(r,why,d.lessons[r[0]]);
   }catch{state.textContent='Search data unavailable or out of date. Retry or use the book directory below.'}
 }
 function restore(){
   const p=new URLSearchParams(location.hash.startsWith('#q=')?location.hash.slice(1):location.search);
   q.value=p.get('q')||'';kind.value=p.get('kind')||'';
   if(q.value)search();else{results.replaceChildren();state.textContent=''}
 }
 form.onsubmit=e=>{e.preventDefault();history.pushState(null,'','#'+new URLSearchParams({q:q.value,kind:kind.value}));search()};
 addEventListener('popstate',restore);restore();
})();
