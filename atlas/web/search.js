(() => {
 const form=document.getElementById('ask'),q=form.elements.question,kind=form.elements.collection,
 results=document.getElementById('hits'),state=document.getElementById('search-status'),
 rev=document.querySelector('[name=book-revision]').content,resources=new Map();
 async function get(file){
   if(!resources.has(file))resources.set(file,verifiedRead('explore/'+file,rev,async path=>{
     const r=await fetch('/'+path);if(!r.ok)throw Error();return r.arrayBuffer();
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
 let run=0;
 async function search(){
   const seq=++run,query=q.value.trim(),v=key(query),lower=query.toLowerCase();
   results.replaceChildren();state.textContent='';
   if(!v||query.length>320){state.textContent='Enter a question or identifier up to 320 characters.';return}
   state.textContent='Looking in this edition…';
   try{
     const d=await get('seek.json');if(seq!==run)return;
     const {gap,rows:selected,why,change}=await resolveQuery(query,d,get,kind.value);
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
   if(q.value)search();else{++run;results.replaceChildren();state.textContent=''}
 }
 form.onsubmit=e=>{
   e.preventDefault();
   history.pushState({atlasSearch:{text:q.value,collection:kind.value}},'',location.pathname);
   search();
 };
 addEventListener('popstate',restore);
 if(typeof resolveQuery==='function'){
   q.disabled=false;
   form.querySelector('button').disabled=false;
   restore();
 }else state.textContent='Search unavailable. Use the chapter directory below.';
})();
