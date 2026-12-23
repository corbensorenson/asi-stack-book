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
      const [legacyMap,catalog]=await Promise.all(['data/legacy','v1-models'].map(async path=>(await fetch(asiMount+'/explore/'+path+'.json')).json()));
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

// A paired first screen for the book's existing architecture/2 calculator.
(()=>{
 const root=$('compare'),grid=root.querySelector('.grid');
 const pair=document.createElement('div');pair.className='u-pair';
 grid.before(pair);
 for(const side of ['a','b']){
   const select=$(side),label=root.querySelector('label[for="'+side+'"]');
   const box=document.createElement('div');
   box.append(label,select);pair.append(box);
 }
 const screen=document.createElement('section');screen.id='layout-difference';
 screen.innerHTML='<h3>Which difference matters?</h3><p>Each tick is one distinct block. Select a row to inspect the source field for each checkpoint.</p><div id="schedule"></div><div id="compare-rows"></div><p id="inspect-field" role="status"></p><label>KV budget per sequence in MiB <input type="number" min="0" max="100000000" step="any" id="kv-budget" value="600"></label><output id="kv-fit" aria-live="polite"></output><p>Analytical BF16 payload only. Weights, allocator overhead, execution time and answer quality require separate measurements.</p>';
 grid.before(screen);
 const original=grid.nextElementSibling;
 if(original.querySelector('#exact'))screen.before(original);
 const shared=$('share').closest('.flex');
 screen.after(shared);
 const explanations={
  blocks:'Count schedule entries once. Repeated execution does not add distinct blocks.',
  applications:'Prelude + core × passes + coda. Expected passes describe an average.',
  counts:'Each letter denotes one block type. A composite mixes mechanisms within one block. Add its count only once.',
  width:'Hidden coordinates per token. Width is separate from the width of a key.',
  moe_blocks:'Count blocks with routed experts. They can overlap any attention category.',
  pool:'Number of available routed experts per layer. Shared experts are counted separately.',
  kv_shared_layers:'Layers reusing earlier keys and values. A shared cache is different from sharing heads within a layer.',
  loop_core:'Distinct repeated blocks. The number of passes sets execution depth.',
  headline_b:'Headline billions may be nominal, rounded or reported. Compare only equal accounting conventions.',
  active_b:'Active billions depend on which experts execute. A stored expert may be idle for a token.',
  effective_b:'The publisher’s effective count can differ from the physical weight count.',
  prefill_b:'Reported billions for prompt processing. Never multiply by output length to estimate decode runtime.',
  decode_b:'Reported billions during generation. Token routing and memory traffic still matter.',
  kv_bytes:'For each supported layer multiply retained positions by KV heads, coordinates per head and four bytes for BF16 keys plus values. Sum the layers.'
 };
 const show=(v)=>v===null||v===undefined?'Unknown':String(v);
 const add=(parent,tag,text)=>{const el=document.createElement(tag);if(text!==undefined)el.textContent=text;parent.append(el);return el};
 function render(){
  const tracks=$('schedule'),target=$('compare-rows'),info=$('inspect-field');
  tracks.replaceChildren();target.replaceChildren();info.replaceChildren();
  const models=[$('a').value,$('b').value].map(by);
  let scenario;
  try{if($('exact').checkValidity()&&$('exact').value)scenario=selected()}catch{}
  if(!scenario){$('kv-fit').textContent=' Check the pair and inputs.';return}
  const table=add(target,'table'),head=add(table,'thead'),tr=add(head,'tr'),body=add(table,'tbody');
  add(tr,'th','Field').scope='col';
  const names=['A','B'],max=Math.max(...models.map(m=>m.blocks));
  models.forEach((m,i)=>{
   add(tr,'th',names[i]+' · '+name(m)).scope='col';
   const bar=add(tracks,'div');bar.setAttribute('aria-hidden','true');
   bar.style.gridTemplateColumns='repeat('+max+',1fr)';
   for(const code of m.pattern){const tick=add(bar,'span');tick.style.backgroundColor=colors[code];tick.title=legend[code]}
  });
  function row(label,field,format=m=>show(m[field])){
    const line=add(body,'tr'),cell=add(line,'th');cell.scope='row';
    const btn=add(cell,'button',label);btn.type='button';
    const values=models.map(format);
    if(values[0]!==values[1])line.className='u-different';
    for(const v of values)add(line,'td',v);
    btn.onclick=()=>{
      info.textContent=explanations[field];
      for(const [i,m] of models.entries()){
        const source=m.evidence.config_fields?.[field]||field;
        const a=add(info,'a',names[i]+' · '+source);a.href=m.config||m.card||m.references[0];
      }
      info.scrollIntoView({block:'nearest'});
    };
  }
  row('Blocks','blocks');row('Applications','applications',(m,i)=>show(scenario.rows[i].depth.selected_applications??m.applications)+' · '+(scenario.rows[i].depth.selected_passes?'selected':m.execution));
  row('KV MiB','kv_bytes',(m,i)=>scenario.rows[i].kv_bytes===null?'Unsupported':show(scenario.rows[i].kv_bytes/1048576));
  // Preserve architecture/2's refusal for mixed geometry. A separate
  // worked calculation can answer a narrower question for this exact pair.
  if(models.map(m=>m.id).join('|')==='google/gemma-3-12b-pt|google/gemma-4-12B-it'&&scenario.tokens===8192){
    const local=scenario.retention==='bounded'?1024:8192;
    const amounts=models.map(m=>(40*local*8*256+8*8192*(m.global_kv_override||8)*(m.global_dim_override||256))*4/1048576);
    const note=add(target,'p','Separate calculation at 8,192 tokens · '+amounts.join(' and ')+' MiB. The general calculator leaves B open because its global layers have different dimensions. ');
    add(note,'a','Check the geometry').href='/explore/gemma/';
  }
  row('Width','width');row('Mixers','counts',m=>Object.entries(m.counts).map(([k,n])=>n+' '+legend[k]).join(', '));
  row('Routed blocks','moe_blocks');row('Experts','pool',m=>m.moe_blocks?show(m.top_k)+' of '+show(m.pool)+' + '+show(m.shared_count)+' shared':'Dense');
  row('Shared KV layers','kv_shared_layers');
  row('Loop','loop_core',(m,i)=>m.loop_core?m.loop_core+' × '+(scenario.rows[i].depth.selected_passes??m.passes):'Single pass');
  for(const [label,k] of [['Total','headline'],['Active','active'],['Effective','effective'],['Prefill','prefill'],['Decode','decode']])
    row(label+' B',k+'_b',m=>show(m[k+'_b'])+(k==='headline'?' · '+m.basis:''));
  const budget=$('kv-budget').valueAsNumber;
  $('kv-fit').textContent=!$('kv-budget').checkValidity()||!Number.isFinite(budget)?' Enter a nonnegative budget.':
    scenario.rows.map((m,i)=>names[i]+' · '+(m.kv_bytes===null?'undetermined':m.kv_bytes<=budget*1048576?'fits':'over budget')).join(' / ');
 }
 $('kv-budget').addEventListener('input',render);
 new MutationObserver(render).observe($('result'),{childList:true,subtree:true,characterData:true});
 render();
})();

$('save-pair').onclick=async()=>{
 const line=$('pair-status');
 try{
   if(!$('exact').checkValidity()||!$('exact').value)throw Error();
   const scenario=selected(),store=researchStore();
   const citation=await citations.read('reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html','parameter-history-reader');
   const original={id:citation.id,source:'/'+citation.page+'#'+citation.heading,claim:citation.title,
     finding:citation.excerpt,limit:citation.evidence};
   const fields=[scenario.pair.join(' vs ')+' · '+scenario.tokens+' tokens · '+scenario.retention,
     '',citation.canonical,scenario.rows.map(x=>x.kv_bytes===null?'Unsupported':x.kv_bytes+' bytes').join(' vs '),
     'The retention rule changes the estimate.','Verify this pair with the offline calculator.','Cache only. Measure throughput separately.',''];
   await store.mutate(null,await store.seal({uid:crypto.randomUUID(),version:1,fields,revision:citation.edition,original,scenario,citation}));
   line.textContent='Saved with the assumptions and a Unit 19 citation.';
 }catch{line.textContent='Unable to save. Check the controls or export the comparison.'}
};
