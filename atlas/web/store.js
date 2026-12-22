// Each read/compare/write takes place in a single serializable transaction.
// Keep the v1 value untouched. Never initialize a new store over a bad legacy value.
function researchStore() {
  const limit=300, bytes=5000000, table='research', schema='atlas-notes/2';
  const encode=JSON.stringify;
  const hash=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',
    new TextEncoder().encode(encode(data)))),x=>x.toString(16).padStart(2,'0')).join('');
  const check=(ok,why)=>{if(!ok)throw Error(why)};
  const filename='atlas.notebook.v1';
  const open=()=>new Promise((resolve,reject)=>{
    const request=indexedDB.open('asi-investigations',1);
    request.onupgradeneeded=()=>request.result.createObjectStore(table);
    request.onblocked=()=>reject(Error('Close older notebook tabs and retry.'));
    request.onsuccess=()=>resolve(request.result);
    request.onerror=()=>reject(request.error);
  });
  let db;
  const state=async change=>{
    db??=await open();
    return new Promise((resolve,reject)=>{
      const tx=db.transaction(table,change?'readwrite':'readonly');
      const store=tx.objectStore(table),req=store.get('active');
      let result;
      tx.oncomplete=()=>resolve(result);
      tx.onabort=()=>reject(tx.error||Error('Write interrupted.'));
      req.onsuccess=()=>{
        try{
          result=req.result;
          if(!change)return;
          const next=change(result||[]);
          const payload=backup(next);
          store.put(next,'active');
          const verify=store.get('active');
          verify.onsuccess=()=>{
            if(encode(verify.result)!==encode(payload.notes))tx.abort();
            else result=verify.result;
          };
        }catch(e){try{tx.abort()}catch{/* already aborted */}reject(e)}
      };
    });
  };
  function backup(notes){
    check(notes.length<=limit,'300-note limit. Back up a selection before removing anything.');
    check(new Set(notes.map(row=>row.data.uid)).size===notes.length,'Duplicate note identity.');
    const data={schema,notes};
    check(new Blob([encode(data)]).size<=bytes,'5 MB limit. Export smaller selections.');
    return data;
  }
  async function seal(data){return {data,checksum:await hash(data)}}
  async function decode(raw){
    const obj=JSON.parse(raw),valid=[],invalid=[];
    check([schema,'atlas-notes/1'].includes(obj?.schema)&&Array.isArray(obj.notes),'Unknown backup format.');
    for(const [i,row]of obj.notes.entries()){
      try{
        const d=row.data;
        check((await hash(d))===row.checksum&&d.fields.length===8&&d.fields.every(x=>typeof x==='string'&&x.length<=5000)&&
          /^[a-f0-9]{40}$/.test(d.revision)&&typeof d.original.id==='string'&&typeof d.original.finding==='string'&&
          /^\/(?!\/)[a-zA-Z0-9_./#-]+$/.test(d.original.source)&&!d.original.source.includes('..'),'Invalid note');
        if(d.citation){
          const c=d.citation;
          check(/^(reader\/)?chapters\/[a-zA-Z0-9_-]+\.html$/.test(c.page)&&typeof c.heading==='string'&&typeof c.title==='string'&&/^[a-f0-9]{40}$/.test(c.edition),'Invalid citation');
        }
        if(obj.schema==='atlas-notes/1'){
          d.uid='legacy-'+row.checksum+'-'+i;d.version=1;
        }
        check(/^[a-z0-9-]{15,96}$/.test(d.uid)&&Number.isSafeInteger(d.version)&&d.version>=1,'Invalid note identity');
        const stored=await seal(d);Object.defineProperty(stored,'position',{value:i+1});valid.push(stored);
      }catch{invalid.push(i+1)}
    }
    return {valid,invalid,count:obj.notes.length};
  }
  function merge(rows){
    return state(current=>{
      const seen=new Map(current.map(x=>[x.data.uid,x.checksum]));
      for(const row of rows){
        const old=seen.get(row.data.uid);
        check(!old||old===row.checksum,'Different revisions of one note. Keep both backups and import as copies.');
        if(!old){seen.set(row.data.uid,row.checksum);current.push(row)}
      }
      return current;
    });
  }
  function mutate(original,row){
    return state(current=>{
      if(!original)return [...current,row];
      const i=current.findIndex(x=>x.data.uid===original.data.uid);
      check(i!==-1&&current[i].checksum===original.checksum,'Conflict. Another tab changed or deleted this note. Save a copy or reopen the stored version.');
      current.splice(i,1,...(row?[row]:[]));return current;
    });
  }
  // Restore notes and the reading shelf as a single IndexedDB transaction.
  // Existing local preferences and marks remain on their own keys. No import
  // can erase them. Recheck the snapshot after preview and again before undo.
  async function shelf(expected,next) {
    db??=await open();
    return new Promise((resolve,reject)=>{
      const tx=db.transaction(table,expected?'readwrite':'readonly'),bucket=tx.objectStore(table);
      const n=bucket.get('active'),s=bucket.get('shelf');
      let result,failure;
      tx.oncomplete=()=>resolve(result);
      tx.onabort=()=>reject(failure||tx.error||Error('Restore interrupted'));
      s.onsuccess=()=>{
        try{
          result={notes:n.result||[],reading:s.result||{marks:[],preferences:{}}};
          if(!expected)return;
          check(encode(result)===encode(expected),'Another tab changed saved work. Preview again.');
          backup(next.notes);
          bucket.put(next.notes,'active');
          bucket.put(next.reading,'shelf');
          result=next;
        }catch(err){failure=err;tx.abort()}
      };
    });
  }
  return {backup,decode,merge,mutate,seal,shelf,load:()=>state(),legacy:()=>localStorage.getItem(filename),bytes};
}
