(async()=>{
 const $=id=>document.getElementById(id),store=researchStore(),note=$('note');
 const revision=document.querySelector('[name=book-revision]').content;
 const status=text=>$('notes-status').textContent=text;
 const msg=(parent,tag,text)=>{const e=document.createElement(tag);e.textContent=text;parent.append(e);return e};
 const names=['Question','Prediction','Passage or citation','Result','Competing explanation','Next observation','Uncertainty','Revised interpretation'];
 const fields=names.map(n=>{const input=msg(msg($('fields'),'label',n),'textarea','');input.maxLength=5000;input.rows=2;return input});
 let rows=[],active=null,selected=null,pending=null,validator,dirty=false,busy=false,channel;
 const checked=new Set(),uid=()=>crypto.randomUUID();
 const download=(name,data)=>{
   const a=document.createElement('a');a.download=name+'.json';
   a.href=URL.createObjectURL(new Blob([typeof data==='string'?data:JSON.stringify(data)],{type:'application/json'}));
   a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500);
 };
 const run=fn=>async e=>{
   e?.preventDefault();
   if(busy){status('Finishing previous action. Retry when ready.');return}
   busy=true;
   try{await fn(e)}catch(error){
     status('Rejected. '+error.message+' Saved records were not replaced. '+(dirty?'Unsaved draft. Export it before leaving.':''));
   }finally{busy=false}
 };
 const get=async k=>{const r=await fetch('/explore/'+k+'.json');if(!r.ok)throw Error('Missing '+k);return r.json()};
 try{
   const front=await citations.load('frontier'),edition=await citations.load('citation-index');
   if(front.book!==revision)throw Error('Wrong edition');
   const records=new Map(front.records.map(r=>[r.id,r]));
   const reviews=await citations.load('reviews');
   for(const r of reviews.records.filter(r=>r.finding))records.set(r.id,{...r,claim:r.decision+' · '+r.id});
   const sources=await citations.load('sources');
   for(const r of sources.records)records.set('source:'+r.id,{id:'source:'+r.id,claim:r.title,source:r.path,finding:r.credit,limit:r.status});
   const validate=async obj=>{validator??=calculator(await citations.load('calculator')).verify;return validator(obj)};
   for(const [id,r] of records)msg($('subject'),'option',r.claim).value=id;
   const subject=()=>passage?{id:passage.id,claim:passage.title,source:'/'+passage.page+'#'+passage.heading,
     finding:passage.excerpt,limit:passage.evidence}:active?.data.original||records.get($('subject').value);
   let verified=false,passage=null;
   function summary(){
     const r=subject(),current=records.get(front.changes.find(x=>x.previous===r.id)?.current||r.id);
     $('original').textContent='Original · '+r.finding+' ';
     const oldRevision=active?.data.revision||revision;
     if(passage?.edition===revision||oldRevision===revision&&records.get(r.id)?.source===r.source)msg($('original'),'a','Open citation').href=r.source;
     else msg($('original'),'span','Saved excerpt · '+oldRevision.slice(0,9)+' · '+r.source);
     const pageLink=r.id==='page:'+r.source&&/^\/(?!\/)[a-zA-Z0-9_./#-]+$/.test(r.source)&&!r.source.includes('..');
     if(pageLink&&oldRevision===revision)citations.link($('original'),r.source,'Return to page');
     const changes=current?[r.source!==current.source&&'source',r.state!==current.state&&'support or decision',r.finding!==current.finding&&'data or interpretation'].filter(Boolean):[];
     $('now').textContent=passage?.schema==='passage/1'?'Passage context only. Inspect the source and its limitations before drawing a conclusion.':!current?'Historical subject unavailable in this edition.':changes.length?'Changed '+changes.join(', ')+' · '+current.finding:'No recorded change in source, support or result. ';
     if(pageLink)$('now').textContent='Location only. Check the linked edition before citing.';
     if(current){
       if(current.decision)msg($('now'),'strong',' '+current.decision+' · '+current.limit+' ');
       msg($('now'),'a',' Current reading').href=current.source;
     }
     if(oldRevision!==revision&&!passage)$('now').prepend('Imported historical record. Read the current source separately. ');
     $('selected').textContent=selected?(verified?[...selected.pair,selected.tokens+' tokens',selected.retention].join(' · '):'Historical comparison retained. Cannot verify with this calculator.'):'No comparison attached.';
     $('include').disabled=!verified;
     const entry=oldRevision===revision?records.get(r.id):null;
     const packet=passage?.schema==='archived/1'?null:passage?{schema:'investigation/1',revision:passage.edition,release:passage.release,id:passage.id,
       source:r.source,scope:passage.evidence,passage,follow:passage.follow}:entry?{
       schema:'investigation/1',revision,release:edition.release,id:entry.id,source:entry.source,scope:entry.limit,
       follow:{name:entry.id.startsWith('source:')?'passage':'inspect_claim',arguments:{id:entry.id,revision}}}:null;
     $('packet').disabled=$('markdown').disabled=!packet;
     $('md-view').textContent='';
     if(!packet){$('preview').textContent='Unavailable. Keep the private backup.';return}
     if(passage)$('now').textContent=passage.uses.map(u=>u.limit).join(' ')||passage.evidence;
     if(verified&&selected&&$('include').checked)packet.scenario=selected;
     $('preview').textContent=JSON.stringify(packet,null,2);
     $('md-view').textContent=['# The ASI Stack','',packet.id,'',packet.source,'','Book '+packet.revision,'Release '+packet.release,'',packet.scope,packet.scenario?'\n`'+JSON.stringify(packet.scenario)+'`':''].join('\n');
     $('apply').hidden=true;pending=null;
   }
   async function open(row,origin){
     const source=origin||row?.data.citation;
     const checkedSource=source?await citations.validate(source):null;
     active=row||null;
     passage=null;
     if(source){
       passage=checkedSource;
       if(!passage)throw Error('Archived citation. Preserve the backup.');
     }
     const place=$('citation');place.replaceChildren();
     if(passage){
       msg(place,'p',passage.title+' · '+passage.edition.slice(0,9));
       if(passage.edition!==revision)citations.show(place,passage).catch(()=>place.append(passage.excerpt));
       else {if(!source.schema)await citations.show(place,source);citations.link(place,'/'+passage.page+'#'+encodeURIComponent(passage.heading),'Return to passage')}
     }
     const d=active?.data;
     $('subject').disabled=!!d||!!passage;$('subject').value=passage?'':d?.original.id||'atlas-corrected-decision';
     $('subject').parentElement.hidden=!!passage;
     fields.forEach((el,n)=>{el.value=d?.fields[n]||''});
     selected=d?.scenario||null;verified=false;dirty=false;
     $('include').checked=false;$('changes').textContent='';$('remove').disabled=!d;
     if(selected)try{selected=await validate(selected);verified=true}catch{}
     summary();
   }
   let bookmarks=[],removed;
   function render(){
     const match=title=>title.toLowerCase().includes($('filter-saved').value.toLowerCase());
     const sort=(items,title)=>$('order-saved').selectedIndex?[...items].sort((a,b)=>title(a).localeCompare(title(b))):items;
     const list=$('bookmarks');list.replaceChildren();
     for(const mark of sort(bookmarks,m=>m.title)){
       if(!match(mark.title))continue;
       const a=msg(list,'p',mark.edition.slice(0,9)+' · ');
       if(mark.edition===revision)citations.link(a,'/'+mark.page+'#'+encodeURIComponent(mark.heading),mark.title);
       else citations.link(a,'/explore/backup/',mark.title+' · View history');
     }
     const shelf=$('shelf');shelf.replaceChildren();
     msg(shelf,'p',rows.length+' investigations · '+rows.filter(x=>x.data.fields[7]).length+' revisited');
     const next=new Set(rows.map(x=>x.data.uid));
     for(const k of checked)if(!next.has(k))checked.delete(k);
     const name=r=>r.data.fields[0]||r.data.original.claim||'Untitled';
     for(const row of sort(rows,name)){
       const title=name(row);
       if(!match(title))continue;
       const line=msg(shelf,'div',''),box=msg(line,'input','');
       box.type='checkbox';box.checked=checked.has(row.data.uid);box.setAttribute('aria-label','Back up '+title);
       box.onchange=()=>box.checked?checked.add(row.data.uid):checked.delete(row.data.uid);
       const b=msg(line,'button',title);b.className='btn';
       b.onclick=run(async()=>{if(!dirty||confirm('Discard the unsaved draft?')){await open(row);fields[0].focus()}});
     }
   }
   function commit(next){
     rows=next;render();channel?.postMessage('changed');
     status('Saved on this device. '+rows.length+' investigations.');
   }
   const draft=async copy=>{
     const prior=active?.data;
     return store.seal({uid:copy||!prior?uid():prior.uid,version:copy||!prior?1:prior.version+1,
       fields:fields.map(f=>f.value),revision:prior?.revision||revision,original:subject(),scenario:selected,
       citation:passage});
   };
   async function save(copy,scenario){
     dirty=true;
     const row=await draft(copy);
     if(scenario){row.data.scenario=scenario;row.checksum=(await store.seal(row.data)).checksum}
     commit(await store.mutate(copy?null:active,row));
     if(fields.every((f,i)=>f.value===row.data.fields[i]))await open(row);
     else{active=row;dirty=true;status('Earlier draft saved. Newer changes still unsaved.')}
   }
   note.oninput=()=>{dirty=true;status('Unsaved changes.')};
   note.onsubmit=run(()=>save(false));
   $('fresh').onclick=run(async()=>{if(!dirty||confirm('Discard the unsaved draft?')){await open();fields[0].focus()}});
   $('remove').onclick=run(async()=>{if(active){
       commit(await store.mutate(active,null));removed=active;$('undo-note').hidden=false;await open()
     }});
   $('undo-note').onclick=run(async()=>{
     if(!removed)return;
     commit(await store.merge([removed]));removed=null;$('undo-note').hidden=true;
   });
   $('filter-saved').oninput=render;$('order-saved').onchange=render;
   $('markdown').onclick=()=>{
     const a=document.createElement('a');a.download='asi-public-context.md';
     a.href=URL.createObjectURL(new Blob([$('md-view').textContent],{type:'text/markdown'}));
     a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500);
   };
   $('fork').onclick=run(()=>save(true));
   $('subject').onchange=summary;$('include').onchange=summary;
   $('backup').onclick=run(async()=>{
     const live=await store.load()||[];
     const chosen=live.filter(r=>!checked.size||checked.has(r.data.uid));
     if(!chosen.length||checked.size&&chosen.length!==checked.size)throw Error('Selection unavailable. Check recovery or export your draft.');
     download('private-asi-notes',store.backup(chosen));
   });
   $('draft').onclick=run(async()=>download('private-draft',store.backup([await draft(true)])));
   $('packet').onclick=()=>download('asi-public-context',JSON.parse($('preview').textContent));
   async function recover(raw,manual){
     const list=$('salvage');list.replaceChildren();$('recovery').hidden=false;
     $('counts').textContent='Unrecognized data. Preserve the original.';
     $('raw').onclick=()=>download('unchanged-private-notes',raw);
     for(const k of ['repair','copies','subset'])$(k).disabled=true;
     const {valid,invalid,count}=await store.decode(raw);
     if(valid.some(r=>r.data.citation)){
       const routes=await get('routes'),archive=await citations.history();
       if(routes.source_commit!==revision)throw Error('Refresh this edition before importing.');
       for(let i=valid.length-1;i>=0;i--){
         const c=valid[i].data.citation;
         if(!c)continue;
         try{
           await citations.validate(c);
           if(c.edition===valid[i].data.revision&&(!c.schema||valid[i].data.original.id===c.id))continue;
         }catch{}
         invalid.push(valid[i].position||i+1);valid.splice(i,1);
       }
     }
     $('counts').textContent=count+' original · '+valid.length+' validated · '+invalid.length+' quarantined'+(invalid.length?' at rows '+invalid.join(', '):'')+'. Original retained.';
     const select=valid.map((row,i)=>{
       const label=msg(list,'label',(i+1)+' · '+row.data.fields[0].slice(0,80));
       const check=msg(label,'input','');check.type='checkbox';check.checked=i<300;return check;
     });
     const subset=()=>{const s=valid.filter((_,i)=>select[i].checked);if(!s.length)throw Error('Select rows first.');return store.backup(s).notes};
     $('subset').onclick=run(()=>download('private-selection',store.backup(subset())));
     async function merge(chosen){
       const next=await store.merge(chosen);
       commit(next);if(!dirty)await open(rows.at(-1));
     }
     $('repair').onclick=run(()=>merge(subset()));
     $('copies').onclick=run(async()=>merge(await Promise.all(subset().map(x=>store.seal({...x.data,uid:uid(),version:1})))));
     for(const k of ['repair','copies','subset'])$(k).disabled=!valid.length;
     if(!manual)return;
     if(invalid.length||count>300||new Blob([raw]).size>store.bytes)throw Error('Use recovery for this backup.');
     await merge(valid);$('recovery').hidden=true;
   }
   for(const id of ['restore','scenario','reply'])$(id).onchange=run(async e=>{
     $('apply').hidden=true;pending=null;
     const file=e.target.files[0];e.target.value='';
     if(!file)return;
     if(id==='restore')return recover(await file.text(),true);
     if(file.size>store.bytes)throw Error('Comparison exceeds 5 MB.');
     const value=JSON.parse(await file.text());
     if(id==='reply'&&value.schema==='study-reply/1'){
       const packet=JSON.parse($('preview').textContent);
       if(passage||value.id!==packet.id||value.source!==packet.source||value.release!==packet.release||
         value.revision!==packet.revision||value.scope!==packet.scope)throw Error('Wrong study.');
       $('changes').textContent='Matched original study · '+packet.id;return;
     }
     if(id==='reply'&&value.schema==='passage-reply/1'){
       const packet=JSON.parse($('preview').textContent);
       if(!passage||value.id!==packet.id||value.release!==packet.release||value.section!==passage.section||
          value.revision!==packet.revision||value.source!==packet.source)throw Error('Wrong returned passage.');
       $('changes').textContent='Matched original passage · '+passage.title;return;
     }
     const c=await validate(value);
     if(id==='scenario'){selected=c;verified=true;dirty=true;summary();status('Verified. Save to attach.');return}
     if(!verified||!selected||String(c.pair)!==String(selected.pair))throw Error('Different pair or unsupported calculator.');
     const inputs=x=>({tokens:x.tokens,retention:x.retention,...x.overrides});
     const a=inputs(selected),b=inputs(c),keys=[...new Set([...Object.keys(a),...Object.keys(b)])].filter(k=>a[k]!==b[k]);
     if(keys.length!==1)throw Error('Change exactly one assumption.');
     const k=keys[0];pending=c;$('changes').textContent=k+' changed from '+(a[k]??'reference')+' to '+(b[k]??'reference')+'. The original stays saved.';
     $('apply').hidden=false;status('Verified one assumption change.');
   });
   $('apply').onclick=run(()=>pending&&save(true,pending));
   // Keep fields unavailable while an asynchronous restore can still write to them.
   note.hidden=true;
   let ready=true;
   try{
     rows=await store.load()||[];
     status('Local only.');
     const raw=store.legacy();
     if(raw){await recover(raw,false);status('Review the preserved version 4 collection before importing.')}
   }catch{status('Storage or original data unavailable. Use recovery or export your draft before leaving.')}
   try{
     const all=[...(await store.shelf()).reading.marks,...JSON.parse(localStorage.getItem('atlas.reading.v2')||'[]')];
     const known=new Set();
     for(const m of all){
       const key=m.edition+m.page+'#'+m.heading;
       if(known.has(key))continue;
       known.add(key);
       if(/^(?:[a-zA-Z0-9_-]+\/)+[a-zA-Z0-9_-]+\.html$/.test(m.page)&&typeof m.title==='string'&&typeof m.edition==='string')bookmarks.push(m);
     }
   }catch{status('Bookmarks unavailable. Keep the backup and check recovery.')}
   render();
   const from=new URLSearchParams(location.search).get('from')==='passage';
   const id=new URLSearchParams(location.search).get('id');
   if(!from&&!id)await open(rows.at(-1));
   if(!from&&id&&records.has(id)){await open();$('subject').value=id;fields[0].value=records.get(id).claim;summary()}
   else if(id){ready=false;status('Unknown record. Return to the research frontier and choose a source.')}
   if(from){
     try{
       const c=await citations.resolve(location.hash);
       const saved=rows.findLast(row=>row.data.citation?.id===c.id&&row.data.citation.release===c.release);
       await open(saved,c);
       if(!saved){
         fields[0].value=c.title.replace(/^([0-9.]+ )/,'').endsWith('?')?c.title.replace(/^([0-9.]+ )/,''):'What would change the conclusion in “'+c.title+'”?';
         fields[2].value=c.canonical;
         status('New passage draft. Save to keep your answer on this device.');
       }
     }catch{
       ready=false;$('packet').disabled=true;$('preview').textContent='';
       status('Passage unavailable. Return to the original edition. Existing notes retained.');
     }
   }
   note.hidden=!ready;
   const sync=async()=>{
     try{
       const next=await store.load()||[];
       if(next.length===rows.length&&next.every((x,i)=>x.checksum===rows[i].checksum))return;
       rows=next;render();
       if(active&&!rows.some(r=>r.checksum===active.checksum))status('Edited elsewhere. Your draft stays here. Reopen or save a copy.');
     }catch{status('Cannot refresh saved notes. Your draft is still here.')}
   };
   if(typeof BroadcastChannel!=='undefined'){channel=new BroadcastChannel('asi-investigations');channel.onmessage=sync}
   addEventListener('focus',sync);
   addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=true}});
 }catch{status('Notebook data unavailable. Reload to retry. Saved notes have not been changed.')}
})();
