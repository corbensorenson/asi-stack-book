// Archive addresses are derived exclusively from the verified release directory.
const citations=(()=>{
 const rev=document.querySelector('[name=book-revision]').content;
 let index;
 async function history(){
   if(!index)index=fetch('/explore/history.json').then(r=>r.json()).then(data=>{
     if(data.book!==rev)throw Error('Wrong history');return data;
   }).catch(e=>{index=null;throw e});
   return index;
 }
 function link(p,href,label){
   const a=document.createElement('a');a.href=href;a.textContent=label;p.append(' ',a);return a;
 }
 async function show(p,r){
   const h=await history();
   const page=h.pages[r.page],entry=page?.entries[r.heading];
   if(!entry||r.edition!==h.previous){
     p.append(' Archive unavailable. '+(r.excerpt||'No saved excerpt.'));
     return;
   }
   const a=link(p,'/explore/archive/'+h.previous+'/'+r.page+'#'+encodeURIComponent(r.heading),'Open archived passage');
   a.dataset.archive=h.previous;
   p.append(' '+entry.state+'. '+[
     ['chapter source',page.old.source!==page.current?.source],['passage data',entry.dataChanged],
     ['support',page.old.support!==page.current?.support],['presentation',h.presentationChanged],
     ['calculator code',h.calculatorChanged],['model inputs',h.profilesChanged]
   ].map(([name,changed])=>name+' '+(changed===undefined?'unknown':changed?'changed':'unchanged')).join(' · ')+'.');
   for(const s of entry.successors)link(p,'/'+s,'Read successor');
   for(const s of page.added)link(p,'/'+s,'Added · '+s.split('#')[1]);
 }
 return {history,show,link};
})();
