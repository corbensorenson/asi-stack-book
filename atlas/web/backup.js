(async()=>{
  'use strict';
  const $=id=>document.getElementById(id),store=researchStore(),schema='asi-backup/1';
  const edition=document.querySelector('[name=book-revision]').content;
  const encode=JSON.stringify,key=r=>r.edition+'/'+r.page+'#'+r.heading;
  const check=(ok,reason)=>{if(!ok)throw Error(reason)};
  const message=text=>$('pending-summary').textContent=text;
  const line=(parent,text)=>{
    const p=document.createElement('p');p.textContent=text;parent.append(p);return p;
  };
  const download=(name,data)=>{
    const a=document.createElement('a');a.download=name;
    a.href=URL.createObjectURL(new Blob([typeof data==='string'?data:encode(data)]));
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500);
  };
  const counts=({marks,notes,preferences})=>({marks:marks.length,notes:notes.length,
    comparisons:notes.filter(r=>r?.data?.scenario).length,preferences:Object.keys(preferences).length});
  const describe=c=>Object.entries(c).map(([k,v])=>v+' '+k).join(' · ');
  const empty=()=>({notes:[],reading:{marks:[],preferences:{}}});
  let db=empty(),local=[],prefs={},rejected=[],pending,undo,temporary=false,busy=false;
  const run=fn=>async e=>{
    e.preventDefault();
    if(busy)return;
    busy=true;
    try{await fn(e)}catch(err){message(err.message+' Keep the original file.')}finally{busy=false}
  };
  function personal(){
    const {marks,preferences}=db.reading;
    return {marks:[...marks,...local],notes:db.notes,preferences:{...preferences,...prefs}};
  }
  async function draw(){
    const data=personal(),p=$('saved-all');
    $('backup-summary').textContent=(temporary?'Temporary copy only. Download before leaving. ':'')+describe(counts(data));
    p.replaceChildren();
    if(data.preferences.last)citations.link(p,data.preferences.last,'Resume last reading');
    if(!data.marks.length)line(p,'Save a passage under a heading in the book to see it here.');
    for(const m of data.marks){
      const row=line(p,m.title+' · '+m.edition+' ');
      try{
        await citations.validate(m);
        if(m.edition===edition){
          row.append(m.excerpt||'');citations.link(row,'/'+m.page+'#'+encodeURIComponent(m.heading),'Current passage');
        }else await citations.show(row,m);
      }catch{row.append(' Archive unavailable or unverified. Keep the original. ',m.excerpt||'')}
    }
  }
  const accept=async data=>{
    const known=new Map(personal().marks.map(x=>[key(x),x]));
    const seen=new Map(db.notes.map(x=>[x.data.uid,x.checksum]));
    const next=structuredClone(db),added={marks:[],notes:[],preferences:{}};
    let same=0,positions=0;
    const checkItem=async(kind,x,fn)=>{
      try{await fn()}catch(e){rejected.push({kind,reason:e.message,original:x})}
    };
    for(const input of data.marks)await checkItem('mark',input,async()=>{
      const m=typeof input==='string'?await citations.numeric(input):input;
      await citations.validate(m);
      const prior=known.get(key(m));
      if(prior){
        // A new frontend may preserve the same passage. Verify both and
        // leave the first saved copy intact, including its original release.
        if(encode(prior)!==encode(m)){
          await citations.validate(prior);
          // The same heading can sit at a different pixel offset on each screen.
          const fields=({release,position,...record})=>record;
          check(m.schema==='passage/1'&&encode(fields(prior))===encode(fields(m)),
            'Conflicting saved record');
          if(prior.position!==m.position)positions++;
        }
        same++;return;
      }
      known.set(key(m),m);added.marks.push(m);next.reading.marks.push(m);
    });
    for(const note of data.notes)await checkItem('note',note,async()=>{
      const {valid}=await store.decode(encode({schema:data.noteSchema||'atlas-notes/2',notes:[note]}));
      check(valid.length===1,'Bad note identity or checksum');
      const row=valid[0],d=row.data;
      if(d.citation){
        await citations.validate(d.citation);
        check(d.citation.edition===d.revision&&(!d.citation.schema||d.citation.id===d.original.id),'Citation mismatch');
      }
      if(d.scenario)calculator(await citations.load('calculator')).verify(d.scenario);
      if(seen.has(d.uid)){
        check(seen.get(d.uid)===row.checksum,'A different version of this note is saved');same++;return;
      }
      seen.set(d.uid,row.checksum);added.notes.push(row);next.notes.push(row);
    });
    const current=personal().preferences;
    for(const [name,value] of Object.entries(data.preferences))await checkItem('preference',{name,value},async()=>{
      let v=value;
      if(name==='last'){
        if(typeof value==='string'&&/^\d+\/\d+$/.test(value)){
          const m=await citations.numeric(value);v='/'+m.page+'#'+m.heading;
        }
        check(typeof v==='string'&&v.startsWith('/')&&v.split('#').length===2,'Invalid reading location');
        const [path,id]=v.slice(1).split('#');
        await citations.read(path,id);
      }else if(name==='size')check(Number.isInteger(v)&&v>=90&&v<=180,'Invalid type size');
      else if(name==='theme')check(['dark','light'].includes(v),'Unknown theme');
      else if(name==='sans')check(typeof v==='boolean','Unknown font');
      else throw Error('Unsupported setting');
      if(Object.hasOwn(current,name)){check(current[name]===v,'Kept the device setting');same++;return}
      next.reading.preferences[name]=v;added.preferences[name]=v;
    });
    const c=counts(added);
    message('Preview · '+describe(c)+' · '+same+' duplicates · '+rejected.length+' rejected. Nothing changed.');
    const preview=$('preview-all');
    if(positions)line(preview,'Matching passages with different scroll positions keep the first saved position.');
    for(const r of added.marks)line(preview,r.title+' · '+r.edition.slice(0,9));
    for(const r of added.notes)line(preview,r.data.fields[0].slice(0,120)||'Untitled note');
    for(const r of rejected.slice(0,12))line(preview,r.kind+' · '+r.reason);
    pending={before:db,next};
    $('confirm-all').hidden=!(c.marks+c.notes+c.preferences);
  };
  $('restore-all').onchange=run(async e=>{
    const file=e.target.files[0];e.target.value='';
    pending=null;rejected=[];$('preview-all').replaceChildren();
    $('confirm-all').hidden=$('rejected-all').hidden=true;
    if(!file)return;
    check(file.size<=10000000,'File too large. Split backups over 10 MB.');
    const raw=await file.text();
    try{
      const input=JSON.parse(raw);
      let data={marks:[],notes:[],preferences:{}};
      if(Array.isArray(input))data.marks=input;
      else if(['passages/2','passages/3'].includes(input?.schema))data.marks=input.marks;
      else if(['atlas-notes/1','atlas-notes/2'].includes(input?.schema)){
        data.notes=input.notes;data.noteSchema=input.schema;
      }else if(input?.data?.schema===schema){
        check((await store.seal(input.data)).checksum===input.checksum,'Backup checksum mismatch');
        data=input.data;
        check(encode(counts(data))===encode(data.counts),'Section counts changed');
        if(data.edition!==edition)await citations.archive(data.edition);
      }else if(input?.bookmarks&&Array.isArray(input.bookmarks)){
        data.marks=input.bookmarks;
        const {last,size,mode,sans}=input;
        data.preferences=Object.fromEntries(Object.entries({last,size:size===undefined?undefined:Math.round(100*size/19),theme:mode,sans}).filter(([,v])=>v!==undefined));
      }else throw Error('Unrecognized file');
      check(Array.isArray(data.marks)&&Array.isArray(data.notes)&&data.marks.length<=5000&&data.notes.length<=300,'Invalid or oversized sections');
      await accept(data);
    }catch(err){rejected=[{reason:err.message,original:raw}];message(err.message+'. No changes.')}
    $('rejected-all').hidden=!rejected.length;
  });
  $('rejected-all').onclick=()=>download('recovery.json',rejected);
  $('confirm-all').onclick=run(async()=>{
    check(pending,'Select the file again.');
    const {before,next}=pending;
    if(!temporary){
      try{await store.shelf(before,next)}
      catch(err){
        if(!['QuotaExceededError','SecurityError','AbortError'].includes(err.name))throw err;
        temporary=true;
      }
    }
    undo=before;db=next;pending=null;
    $('confirm-all').hidden=true;$('undo-all').hidden=false;
    message(temporary?'Temporary merge. Download before leaving.':'Merged on this device.');
    await draw();
  });
  $('undo-all').onclick=run(async()=>{
    if(!temporary)await store.shelf(db,undo);
    db=undo;pending=undo=null;$('undo-all').hidden=$('confirm-all').hidden=true;
    message('Merge undone.');await draw();
  });
  $('download-all').onclick=run(async()=>{
    const data=personal(),packet=await store.seal({schema,edition,...data,counts:counts(data)});
    check(new Blob([encode(packet)]).size<=10000000,'Over 10 MB. Back up notes and bookmarks separately.');
    download('asi-private.json',packet);
  });
  $('download-text').onclick=()=>{
    const {marks,notes,preferences}=personal();
    download('asi-reading.txt',['The ASI Stack · private reading copy',edition,encode(preferences),
      ...marks.map(m=>[m.title,m.page+'#'+m.heading,m.edition,m.excerpt||'No excerpt saved'].join('\n')),
      ...notes.map(r=>[r.data.original.source,r.data.revision,...r.data.fields,encode(r.data.scenario)].join('\n'))].join('\n\n'));
  };
  $('old-route').onsubmit=run(async()=>{
    const p=$('resolved');p.replaceChildren();
    try{
      const u=new URL($('old-url').value,location.origin);
      check(['http:','https:'].includes(u.protocol),'Unsupported link');
      const map=(await citations.load('bookmark-map')).legacy;
      let dest;
      if(u.hash==='#compare'&&u.search){
        const q=u.searchParams;
        check(['1','2'].includes(q.get('v'))&&
          (q.get('v')==='2'||!(q.has('passes4')||q.has('passes48')))&&[...q].every(([k])=>['v','a','b','tokens','retention','passes48','passes4'].includes(k)&&q.getAll(k).length===1),'Unknown parameters');
        const pair=[q.get('a'),q.get('b')],overrides={};
        for(const k of ['passes4','passes48'])if(q.has(k)){
          const id=pair.find(id=>'passes'+map.loops[id]?.[0]===k);
          check(id,'Unknown loop');overrides[id]=Number(q.get(k));
        }
        calculator(await citations.load('calculator')).comparison(pair,Number(q.get('tokens')),q.get('retention'),overrides);
        dest='/architecture/?'+q+'#compare';
      }else dest=resolveLegacy(u.hash,map);
      citations.link(p,dest,'Open '+dest);
    }catch{p.textContent='Unrecognized link. Check the unit, model identifiers and settings.'}
  });
  try{db=await store.shelf()}catch{temporary=true}
  try{
    local=JSON.parse(localStorage.getItem('atlas.reading.v2')||'[]');
    for(const [k,v] of [['size','atlas.size'],['theme','atlas.theme'],['last','atlas.last']]){
      const value=localStorage.getItem(v);if(value)prefs[k]=k==='size'?Number(value):value;
    }
  }catch{temporary=true}
  await draw();
})();
