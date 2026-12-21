// Run after the canonical comparison script. Keep one implementation of architecture/2.
(() => {
  const status=$('conversion'), geometry=$('geometry');
  function showGeometry(){
    geometry.replaceChildren();
    for(const side of ['a','b']){
      const m=by($(side).value);if(!m)continue;
      const line=document.createElement('p'),out=document.createElement('span');
      line.append(m.id+' ');
      for(const code of ['G','L']){
        if(!m.counts[code])continue;
        const b=document.createElement('button');b.type='button';b.textContent=legend[code];
        b.onclick=()=>{const g=code==='G',k=(g&&m.global_kv_override)||m.kv_heads,w=(g&&m.global_dim_override)||m.head_dim;
          out.textContent=k&&w?' '+m.counts[code]+' blocks · '+k+' KV heads × '+w+' coordinates'+(g?'':' · window '+m.window):' Geometry unavailable.'};
        line.append(b);
      }
      line.append(out);if(line.children.length>1)geometry.append(line);
    }
  }
  new MutationObserver(showGeometry).observe($('pa'),{childList:true});
  showGeometry();
  const eq=(a,b)=>JSON.stringify(sorted(a))===JSON.stringify(sorted(b));
  const check=ok=>{if(!ok)throw Error('Historical file or source mismatch')};
  $('historical').onchange=async e=>{
    const f=e.target.files[0];if(!f)return;
    try{
      check(f.size<128000);
      const record=JSON.parse(await f.text()),{tokens:t,retention:r}=record;
      const [legacyMap,catalog]=await Promise.all(['data/legacy','v1-models'].map(async path=>(await fetch('/explore/'+path+'.json')).json()));
      check(record.source_commit===legacyMap.source_commit && Number.isInteger(t)&&t>0&&t<=1048576&&['full','bounded'].includes(r));
      const pair=record.profiles.map(({id})=>catalog.models.find(m=>m.id===id));
      check(pair.length===2&&pair.every(Boolean)&&pair[0]!==pair[1]);
      const results=pair.map((m,j)=>{
        const passes=record.results[j].passes;
        check(m.loop_core?(Number.isInteger(passes)&&passes>=1&&passes<=256):passes===null);
        return {id:m.id,passes,applications:m.loop_core?m.blocks-m.loop_core+m.loop_core*passes:m.applications,kv:plain(m,t,r)};
      });
      const differences=Object.fromEntries(Object.keys(pair[0]).filter(k=>JSON.stringify(pair[0][k])!==JSON.stringify(pair[1][k])).map(k=>[k,pair.map(m=>m[k])]));
      check(eq(record,{schema:'asi-atlas/scenario-1',source_commit:legacyMap.source_commit,snapshot:catalog.as_of,profiles:pair,tokens:t,retention:r,precision:'BF16',sequences:1,results,differences,scope:'Analytical KV bytes for ordinary layers only. No speed or quality claim.'}));
      const changed=pair.flatMap(m=>Object.keys(m).filter(k=>!eq(m[k],by(m.id)?.[k])));
      status.textContent='Historical replay · '+results.map(x=>x.id+' '+x.applications+' applications').join(' / ')+'. Changed fields · '+([...new Set(changed)].join(', ')||'none')+'. ';
      try{
        const c=comparison(pair.map(m=>m.id),t,r,Object.fromEntries(results.filter(x=>x.passes).map(x=>[x.id,x.passes])));
        const b=document.createElement('button');b.textContent='Recompute in this edition';b.onclick=()=>restore(c);status.append(b);
      }catch{status.append('Outside current limits. Choose new settings.')}
    }catch{status.textContent='Rejected historical record. Reopen the original snapshot or start a fresh comparison.'}
    e.target.value='';
  };
})();
