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
   if(r.source==='v1'){
     await validate(r);
     p.append(' Numeric bookmark. No original excerpt was recorded.');
     link(p,'/'+r.page+'#'+encodeURIComponent(r.heading),'Current heading');
     return;
   }
   if(asiMount){
     await validate(r);
     p.append(' Saved in '+r.edition.slice(0,9)+'. '+(r.excerpt||''));
     try{
       const now=await read(r.page,r.heading);
       link(p,'/'+r.page+'#'+encodeURIComponent(r.heading),
         now.section===r.section?'Read matching section':'Compare changed section');
     }catch{p.append(' No current heading verified.')}
     return;
   }
   const h=await archive(r.edition);
   const page=h.pages[r.page],entry=page?.entries[r.heading];
   if(!entry||r.edition!==h.previous){
     p.append(' Archive unavailable. '+(r.excerpt||'No saved excerpt.'));
     return;
   }
   if(r.excerpt)p.append(' Original excerpt · '+r.excerpt);
   const a=link(p,'/explore/archive/'+h.previous+'/'+r.page+'#'+encodeURIComponent(r.heading),'Open archived passage');
   a.dataset.archive=h.previous;
   p.append(' '+entry.state+'. '+[
     ['chapter source',page.old.source!==page.current?.source],['passage data',entry.dataChanged],
     ['support',page.old.support!==page.current?.support],['presentation',h.presentationChanged],
     ['calculator code',h.calculatorChanged],['model inputs',h.profilesChanged]
   ].map(([name,changed])=>name+' '+(changed===undefined?'unknown':changed?'changed':'unchanged')).join(' · ')+'.');
   for(const s of entry.successors)link(p,'/'+s,entry.successors.length===1?'Read successor':'Possible successor · '+s.split('#')[1]);
   if(!entry.successors.length)p.append(' No verified current target.');
   if(page.old.support!==page.current?.support)link(p,'/explore/decisions/','Review current support');
   for(const s of page.added)link(p,'/'+s,'Added · '+s.split('#')[1]);
 }
 const cache=new Map();
 function load(name){
   if(!cache.has(name))cache.set(name,verifiedRead('explore/'+name+'.json',rev,async path=>{
     const response=await fetch(asiMount+'/'+path);if(!response.ok)throw Error('Missing citation');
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
   if(edition!==rev||(release!==index.release&&!index.compatible?.includes(release)))throw Error('Changed edition');
   const r=await read(Object.keys(index.paths).find(k=>index.paths[k]===volume),anchor);
   if(r.id!==id)throw Error('Changed heading');
   return r;
 }
 async function archive(edition){
   if(asiMount){
     const index=await load('citation-index');
     const suffix=index.transfer===edition?'':index.transfers?.includes(edition)?'-'+edition:null;
     if(suffix===null)throw Error('Unknown edition. Keep the original backup.');
     const {previous}=await load('citations/transfer'+suffix);
     if(previous.book!==edition)throw Error('Transfer edition mismatch');
     return previous;
   }
   const h=await history();
   if(h.previous===edition)return h;
   const other=await load('history-v6');
   if(other.previous===edition)return other;
   const preview=await load('history-preview');
   if(preview.previous===edition)return preview;
   const prior=await load('history-v9');
   if(prior.previous===edition)return prior;
   if(!(await load('citation-index')).compatible){
     const last=await load('history-v11');
     if(last.previous===edition)return last;
   }
   const recent=await load('history-v29');
   if(recent.previous===edition)return recent;
   const previous=await load('history-v31');
   if(previous.previous===edition)return previous;
   throw Error('Unknown archive edition');
 }
 async function numeric(position){
   const old=(await load('bookmark-map')).legacy;
   if(typeof position!=='string'||!/^\d+\/\d+$/.test(position))throw Error('Unknown numeric bookmark');
   const [u,n]=position.split('/'), a=old.units[u], heading=a?.anchors[n];
   if(typeof heading!=='string')throw Error('Missing numeric bookmark');
   return {page:a.path,unit:a.id,heading,title:heading,edition:old.source_commit,source:'v1'};
 }
 async function digest(text){
   if(typeof text!=='string')throw Error('Missing excerpt');
   const bytes=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text));
   return Array.from(new Uint8Array(bytes),x=>x.toString(16).padStart(2,'0')).join('');
 }
 async function validate(c){
   if(!c||typeof c.title!=='string'||typeof c.page!=='string'||typeof c.heading!=='string'||
      (c.position!==undefined&&!Number.isSafeInteger(c.position)))throw Error('Malformed bookmark');
   if(c.source==='v1'&&!c.schema){
     const old=(await load('bookmark-map')).legacy;
     if(c.edition!==old.source_commit||!Object.values(old.units).some(x=>
        x.path===c.page&&x.id===c.unit&&x.anchors.includes(c.heading))||c.excerpt||c.section)
       throw Error('Unrecognized v1 bookmark');
     const now=await read(c.page,c.heading);
     if(now.unit!==c.unit)throw Error('Moved unit');
     return null;
   }
   if(asiMount&&(c.edition!==rev||c.release!==(await load('citation-index')).release)){
     const previous=await archive(c.edition);
     if(previous.format){
       let key;
       if(previous.format==='passage'){
         if(c.schema!=='passage/1'||!previous.releases.includes(c.release))throw Error('Unverified release');
         const {position,...record}=c;
         // Compatible frontends differ only in this one field.
         record.release=previous.releases[0];
         key=record;
       }else{
         if(c.schema!==undefined||c.release!==undefined)throw Error('Unexpected historical format');
         key=[c.page,c.heading,c.unit,c.source,c.title];
         if(previous.format==='display'){
           const url='https://corbensorenson.github.io/asi-stack-book/'+c.page+'#'+encodeURIComponent(c.heading);
           if(c.canonical!==url)throw Error('Changed passage address');
           key.push(c.section,await digest(c.excerpt));
         }else if(c.excerpt!==undefined||c.section!==undefined)throw Error('Unexpected historical quote');
       }
       if(!previous.hashes.includes(await digest(JSON.stringify(key))))throw Error('Changed historical passage');
       return c;
     }
     if(c.release===previous.release){
       const {position,...record}=c;
       if(c.schema!=='passage/1'||!Object.hasOwn(previous.rows,c.id)||
          previous.rows[c.id]!==await digest(JSON.stringify(record)))throw Error('Changed saved passage');
       return record;
     }
     throw Error('Unverified release');
   }
   if(c.edition!==rev){
     const h=await archive(c.edition),p=h.pages[c.page];
     if(c.schema==='passage/1'){
       const entry=p?.entries?.[c.heading];
       if(!entry||entry.id!==c.id||entry.section!==c.section||entry.packet!==c.packet_sha256)
         throw Error('Unverified historical passage');
       const volume=entry.id.split('#')[0];
       const preview=h.previous===(await load('history-preview')).previous;
       const prefix=preview?'preview-':h.previous===(await load('history-v9')).previous? 'v9-':
          h.previous===(await load('history-v29')).previous?'v29-':
          h.previous===(await load('history-v31')).previous?'v31-':'v11-';
       const r=(await load('citations/'+prefix+volume)).records[c.heading];
       // The integrated and final preview used byte-identical citation fields
       // except for their frontend IDs. Never accept an arbitrary release.
       const lastPreview='ecf5e9f10637f06053c76100dc9c092426676c4e1437b0c0c2c1112997cbb0b1';
       if(!r||r.edition!==h.previous||r.release!==h.release||
          !(c.release===r.release||h.compatible?.includes(c.release)||(preview&&c.release===lastPreview))||
          Object.keys(r).some(k=>k!=='release'&&JSON.stringify(r[k])!==JSON.stringify(c[k])))
         throw Error('Conflicting historical passage');
       return {...r,release:c.release};
     }
     if(!Object.hasOwn(p?.entries||{},c.heading)||p.old.unit!==c.unit||
        ![p.old.source,p.old.bookmarkSource].filter(Boolean).includes(c.source))throw Error('Unverified archive');
     const entry=p.entries[c.heading];
     if(c.schema==='archived/1'){
       if(c.id!==entry.id||c.section!==entry.section||c.release!==h.release||c.title!==entry.title||
          c.excerpt!=='Archived text · open the preserved edition.')throw Error('Changed archive');
     }else if(c.schema)throw Error('Unknown historical format');
     else if(h.previous===(await history()).previous){
       if(c.section!==undefined||c.excerpt!==undefined)throw Error('Unexpected legacy quote');
     }else{
       const canonical='https://corbensorenson.github.io/asi-stack-book/'+c.page+'#'+encodeURIComponent(c.heading);
       if(!entry.display||entry.display[0]!==c.section||entry.display[1]!==await digest(c.excerpt)||c.canonical!==canonical)
         throw Error('Unverified display or excerpt. Preserve this copy for manual recovery.');
     }
     return {schema:'archived/1',id:entry.id,edition:h.previous,release:h.release,title:entry.title,heading:c.heading,page:c.page,
       source:p.old.source,unit:p.old.unit,section:entry.section,excerpt:'Archived text · open the preserved edition.',evidence:'Archived text only.',uses:[]};
   }
   const r=await read(c.page,c.heading);
   // The builder verifies every field before admitting an earlier frontend.
   const predecessor=(await load('citation-index')).compatible?.includes(c.release);
   if(Object.keys(r).some(k=>!(k==='release'&&predecessor)&&JSON.stringify(r[k])!==JSON.stringify(c[k])))
     throw Error('Conflicting passage');
   return r;
 }
 return {history,archive,show,link,read,resolve,validate,load,numeric};
})();
