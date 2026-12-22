// Archive addresses are derived exclusively from the verified release directory.
const citations=(()=>{
 const rev=document.querySelector('[name=book-revision]').content;
 let index;
 async function history(){
   if(!index)index=load('history').then(data=>{
     if(data.book!==rev)throw Error('Wrong history');return data;
   }).catch(e=>{index=null;throw e});
   return index;
 }
 function link(p,href,label){
   const a=document.createElement('a');a.href=href;a.textContent=label;p.append(' ',a);return a;
 }
 async function show(p,r){
   const h=r.edition===rev&&!r.schema?await load('history-v6'):await history();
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
 const cache=new Map();
 function load(name){
   if(!cache.has(name))cache.set(name,verifiedRead('explore/'+name+'.json',rev,async path=>{
     const response=await fetch('/'+path);if(!response.ok)throw Error('Missing citation');
     return response.arrayBuffer();
   }).catch(e=>{cache.delete(name);throw e}));
   return cache.get(name);
 }
 async function read(page,anchor){
   const index=await load('citation-index'),volume=index.paths[page];
   if(typeof volume!=='string')throw Error('Unknown volume');
   const r=(await load('citations/'+volume)).records[anchor];
   if(!r||r.page!==page||r.heading!==anchor||r.release!==index.release)throw Error('Missing passage');
   return r;
 }
 async function resolve(hash){
   const [edition,release,id]=JSON.parse(decodeURIComponent(hash.slice(1)));
   const [volume,anchor]=id.split('#');
   const index=await load('citation-index');
   if(edition!==rev||release!==index.release)throw Error('Changed edition');
   const r=await read(Object.keys(index.paths).find(k=>index.paths[k]===volume),anchor);
   if(r.id!==id)throw Error('Changed heading');
   return r;
 }
 async function validate(c){
   if(c.edition!==rev){
     const h=await history(),p=h.pages[c.page];
     if(c.edition!==h.previous||!Object.hasOwn(p?.entries||{},c.heading)||p.old.unit!==c.unit||
        ![p.old.source,p.old.bookmarkSource].filter(Boolean).includes(c.source)&&!(c.source==='v1'&&!c.schema))throw Error('Unverified archive');
     const entry=p.entries[c.heading];
     return {schema:'archived/1',id:entry.id,edition:h.previous,release:h.release,title:entry.title,heading:c.heading,page:c.page,
       source:p.old.source,unit:p.old.unit,section:entry.section,excerpt:'Archived text · open the preserved edition.',evidence:'Archived text only.',uses:[]};
   }
   const r=await read(c.page,c.heading);
   if(!c.schema&&c.source==='v1'&&c.unit===r.unit)return null;
   if(c.unit!==r.unit||c.source!==r.source||!c.schema&&c.canonical&&c.canonical!==r.canonical&&decodeURI(c.canonical)!==decodeURI(r.canonical)||c.schema&&Object.keys(r).some(k=>JSON.stringify(r[k])!==JSON.stringify(c[k])))
     throw Error('Conflicting passage');
   return r;
 }
 return {history,show,link,read,resolve,validate,load};
})();
