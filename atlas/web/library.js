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
 const chapter=new URLSearchParams(location.search).get('chapter');
 if(chapter)form.elements.chapter.value=chapter;
 const fold=s=>s.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
 let visible=12;
 function filter(){
   const f=Object.fromEntries(new FormData(form));
   const terms=fold(f.words.replace(/^(?:https?:\/\/(?:www\.)?arxiv.org\/(?:abs|pdf)\/|arxiv:\s*)/i,'').replace(/\.pdf$/i,'')).split(/\s+/);
   const hits=rows.filter(([title,path,kind,credit,year,status,chapters,keys,hosted])=>
       (!f.chapter||chapters.includes(f.chapter))&&(!f.status||status===f.status)&&(!f.year||year===f.year)&&
       (!f.kind||kind===f.kind)&&(!f.hosted||hosted)&&fold(credit).includes(fold(f.credit))&&
       terms.every(t=>fold(keys+' '+credit+' '+chapters.join(' ')).includes(t)));
   list.replaceChildren();more.hidden=hits.length<=visible;
   state.textContent=hits.length+' sources';
   for(const [title,url,kind,credit,year]of hits.slice(0,visible)){
     const li=document.createElement('li'),a=document.createElement('a');a.textContent=title;a.href=url;
     li.append(a,' · '+[credit,year].filter(Boolean).join(' · '));list.append(li);
   }
 }
 const more=document.createElement('button');more.textContent='Show more sources';list.after(more);
 more.onclick=()=>{visible+=24;filter()};
 form.oninput=()=>{visible=12;filter()};form.onreset=()=>setTimeout(filter,0);form.onsubmit=e=>{e.preventDefault();filter();list.querySelector('a')?.focus()};
 filter();
})();
