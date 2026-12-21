(async()=>{
  const $=s=>document.getElementById(s), note=$('note'), status=s=>$('notes-status').textContent=s;
  const key='atlas.notebook.v1', revision=document.querySelector('[name=book-revision]').content;
  const names=['Question','Prediction','Passage or citation','Result','Competing explanation','Next observation','Uncertainty','Revised interpretation'];
  let notes=[],index=-1,selected=null,pending=null,verify;
  const msg=(parent,tag,text)=>{const e=document.createElement(tag);e.textContent=text;parent.append(e);return e};
  const digest=async x=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(x)))),n=>n.toString(16).padStart(2,'0')).join('');
  const read=async f=>{if(!f||f.size>5000000)throw Error();return JSON.parse(await f.text())};
  const download=(name,data)=>{
    const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.download=name+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  try{
    const get=async p=>{const r=await fetch('/explore/'+p+'.json');if(!r.ok)throw Error();return r.json()};
    const front=await get('frontier');
    if(front.book!==revision)throw Error();
    const records=new Map(front.records.map(r=>[r.id,r]));
    const validate=async obj=>{verify??=calculator(await get('calculator')).verify;return verify(obj)};
    const existing=async bundle=>{
      if(bundle.schema!=='atlas-notes/1'||!Array.isArray(bundle.notes)||bundle.notes.length>300)throw Error();
      for(const {data:d,checksum}of bundle.notes){
        if(!d||await digest(d)!==checksum||!Array.isArray(d.fields)||d.fields.length!==names.length||
           d.fields.some(x=>typeof x!=='string'||x.length>5000)||!/^([a-f0-9]{40})$/.test(d.revision)||
           !records.has(d.original.id)||typeof d.original.finding!=='string'||!/^\/[a-zA-Z0-9_./#-]+$/.test(d.original.source)||d.original.source.startsWith('//'))throw Error();
        if(d.scenario)await validate(d.scenario);
      }
      return bundle.notes;
    };
    let canStore=true;
    try{notes=await existing(JSON.parse(localStorage.getItem(key)||'{"schema":"atlas-notes/1","notes":[]}'))}
    catch{canStore=false}
    const bundle=()=>({schema:'atlas-notes/1',notes});
    function persist(){
      try{if(!canStore)throw Error();localStorage.setItem(key,JSON.stringify(bundle()));status('Saved on this device.')}
      catch{status('Temporary session. Storage unavailable or existing backup invalid. Export before leaving.')}
      render();
    }
    const fields=names.map(n=>{const label=msg($('fields'),'label',n),input=msg(label,'textarea','');input.maxLength=5000;input.rows=2;return input});
    for(const [id,r]of records)msg($('subject'),'option',r.claim).value=id;
    function summary(){
      const r=index<0?records.get($('subject').value):notes[index].data.original;
      const change=front.changes.find(x=>x.previous===r.id),now=records.get(change?.current||r.id);
      $('original').textContent='Original · '+r.finding+' ';
      const a=msg($('original'),'a','Open citation');a.href=r.source;
      const changes=[r.source!==now.source&&'source',r.state!==now.state&&'support or decision',r.finding!==now.finding&&'data or interpretation'].filter(Boolean);
      $('now').textContent=(changes.length?'Changed '+changes.join(', ')+' · '+now.finding:'No recorded change in source, support or result.')+' ';
      msg($('now'),'a','Current reading').href='/explore/frontier/#'+now.id;
      $('selected').textContent=selected?[...selected.pair,selected.tokens+' tokens',selected.retention].join(' · '):'No comparison attached.';
      // Construct the public packet from current canonical data only. Never spread note fields.
      const packet={revision,id:now.id,source:now.source,scope:now.limit};
      if(selected&&$('include').checked)packet.scenario=selected;
      $('preview').textContent=JSON.stringify(packet,null,2);
      $('apply').hidden=true;pending=null;
    }
    function open(i){
      index=i;
      const d=notes[i]?.data;
      $('subject').disabled=!!d;$('subject').value=d?.original.id||'atlas-corrected-decision';
      fields.forEach((el,n)=>{el.value=d?.fields[n]||''});
      selected=d?.scenario||null;$('include').checked=false;$('changes').textContent='';
      $('remove').disabled=!d;summary();
    }
    function render(){
      const shelf=$('shelf');shelf.replaceChildren();msg(shelf,'p',notes.length+' investigations · '+notes.filter(x=>x.data.fields[7]).length+' revisited');
      notes.forEach(({data:d},i)=>{const b=msg(shelf,'button',d.fields[0]||d.original.claim);b.className='btn';b.onclick=()=>open(i)});
    }
    for(const id of ['subject','include'])$(id).onchange=summary;
    note.onsubmit=async e=>{
      e.preventDefault();
      const prior=notes[index]?.data;
      const data={fields:fields.map(f=>f.value),revision:prior?.revision||revision,original:prior?.original||records.get($('subject').value),scenario:selected};
      const row={data,checksum:await digest(data)};
      if(index<0)index=notes.length;
      notes[index]=row;persist();open(index);
    };
    $('fresh').onclick=()=>open(-1);
    $('remove').onclick=()=>{if(index>=0){notes.splice(index,1);open(-1);persist()}};
    $('backup').onclick=()=>download('private-asi-notes',bundle());
    $('packet').onclick=()=>download('asi-public-context',JSON.parse($('preview').textContent));
    for(const id of ['restore','scenario','reply'])$(id).onchange=async e=>{
      $('apply').hidden=true;pending=null;
      try{
        const data=await read(e.target.files[0]);
        if(id==='restore'){
          const rows=await existing(data);notes=[...new Map([...notes,...rows].map(r=>[r.checksum,r])).values()];
          persist();open(notes.length-1);return;
        }
        const c=await validate(data);
        if(id==='scenario'){selected=c;summary();status('Comparison verified. Save the note to keep it.');return}
        if(!selected||String(c.pair)!==String(selected.pair))throw Error();
        const get=c=>({tokens:c.tokens,retention:c.retention,...c.overrides});
        const a=get(selected),b=get(c),keys=[...new Set([...Object.keys(a),...Object.keys(b)])].filter(k=>a[k]!==b[k]);
        if(keys.length!==1)throw Error();
        const k=keys[0];pending=c;$('changes').textContent=k+' changed from '+(a[k]??'reference')+' to '+(b[k]??'reference')+'. The original stays saved.';
        $('apply').hidden=false;status('Verified one assumption change.');
      }catch{status('Rejected. Check the edition, checksum, calculation and number of changes. Saved work is intact.')}
      finally{e.target.value=''}
    };
    $('apply').onclick=()=>{if(!pending)return;selected=pending;index=-1;note.requestSubmit()};
    note.hidden=false;render();open(notes.length-1);
    const id=new URLSearchParams(location.search).get('id');
    if(id&&records.has(id)){open(-1);$('subject').value=id;fields[0].value=records.get(id).claim;summary()}
    status(id&&!records.has(id)?'Unknown record. Select a source.':canStore?'Local only.':'Storage unavailable. Export your work.');
  }catch{status('Notebook data unavailable. Reload to retry. Saved notes have not been changed.')}
})();
