(() => {
 for(const b of document.querySelectorAll('[data-copy]'))b.onclick=async()=>{
   try{await navigator.clipboard.writeText(b.previousElementSibling.textContent);b.nextElementSibling.textContent='Copied'}
   catch{b.nextElementSibling.textContent='Select and copy the entry above.'}
 };
 const form=document.getElementById('sources');
 if(!form)return;
 const rows=JSON.parse(document.getElementById('register').textContent);
 const list=document.getElementById('matches'),state=document.getElementById('found');
 form.hidden=false;
 const params=new URLSearchParams(location.search);
 for(const el of form.elements){
   if(!el.name||!params.has(el.name))continue;
   const value=params.get(el.name);
   if(el.type==='checkbox')el.checked=value==='on';
   else if(el.tagName!=='SELECT'||Array.from(el.options).some(o=>o.value===value))el.value=value;
 }
 const fold=s=>s.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
 let visible=Math.min(rows.length,Math.max(12,Number(params.get('show'))||12));
 if(history.state?.library){
   for(const [name,v] of Object.entries(history.state.library)){
     const el=form.elements.namedItem(name);
     if(el&&el.type!=='checkbox')el.value=v;
     if(el?.type==='checkbox')el.checked=!!v;
   }
   visible=history.state.visible;
 }
 function filter(){
   const f=Object.fromEntries(new FormData(form));
   const share=new URL(location.pathname,location.origin);
   for(const [k,v] of Object.entries(f))if(v)share.searchParams.set(k,v);
   if(visible>12)share.searchParams.set('show',visible);
   document.querySelector('#share-filters').href=share.href;
   history.replaceState({...history.state,library:{hosted:'',...f},visible},'');
   const terms=fold(f.words.replace(/^(?:https?:\/\/(?:www\.)?arxiv.org\/(?:abs|pdf)\/|arxiv:\s*)/i,'').replace(/\.pdf$/i,'')).split(/\s+/);
   const hits=rows.filter(([title,path,kind,credit,year,status,chapters,keys,hosted,families,states,tasks])=>
       (!f.family||families.includes(f.family))&&(!f.support||states.includes(f.support))&&(!f.task||tasks.includes(f.task))&&
       (!f.chapter||chapters.includes(f.chapter))&&(!f.status||status===f.status)&&(!f.year||year===f.year)&&
       (!f.kind||kind===f.kind)&&(!f.hosted||hosted)&&fold(credit).includes(fold(f.credit))&&
       terms.every(t=>fold(keys+' '+credit+' '+chapters.join(' ')).includes(t)));
   list.replaceChildren();more.hidden=hits.length<=visible;
   state.textContent=hits.length?hits.length+' sources':'No sources match. Remove a filter or reset to browse titles.';
   for(const [title,url,kind,credit,year]of hits.slice(0,visible)){
     const li=document.createElement('li'),a=document.createElement('a');a.textContent=title;a.href=url;
     li.append(a,' · '+[credit,year].filter(Boolean).join(' · '));list.append(li);
   }
 }
 const more=document.createElement('button');more.textContent='Show more sources';list.after(more);
 more.onclick=()=>{visible+=24;filter()};
 form.oninput=()=>{visible=12;filter()};form.onreset=()=>{visible=12;setTimeout(filter,0)};form.onsubmit=e=>{e.preventDefault();filter();list.querySelector('a')?.focus()};
 filter();
})();
