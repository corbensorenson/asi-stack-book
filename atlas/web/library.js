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
 function filter(){
   const f=Object.fromEntries(new FormData(form));
   const terms=f.words.trim().toLowerCase().split(/\s+/);
   const hits=rows.filter(([title,path,kind,credit,year,status,chapters,keys,hosted])=>
       (!f.chapter||chapters.includes(f.chapter))&&(!f.status||status===f.status)&&(!f.year||year===f.year)&&
       (!f.kind||kind===f.kind)&&(!f.hosted||hosted)&&credit.toLowerCase().includes(f.credit.trim().toLowerCase())&&
       terms.every(t=>(keys+' '+credit+' '+chapters.join(' ')).toLowerCase().includes(t)));
   list.replaceChildren();
   state.textContent=hits.length+' sources'+(hits.length>12?' · first 12 shown. Refine the filters to narrow the list.':'');
   for(const [title,url,kind,credit,year]of hits.slice(0,12)){
     const li=document.createElement('li'),a=document.createElement('a');a.textContent=title;a.href=url;
     li.append(a,' · '+[credit,year].filter(Boolean).join(' · '));list.append(li);
   }
 }
 form.oninput=filter;form.onreset=()=>setTimeout(filter,0);form.onsubmit=e=>{e.preventDefault();filter();list.querySelector('a')?.focus()};
 filter();
})();
