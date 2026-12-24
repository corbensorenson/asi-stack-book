(async() => {
  const panel=document.querySelector('.atlas-reader'), box=document.getElementById('reading-tools');
  box.querySelector('[data-release-error]')?.remove();
  const rev=document.querySelector('[name=book-revision]').content;
  const {unit,page,source}=panel.dataset;
  const key='atlas.reading.v2', progress='atlas.scroll.'+rev+'.'+page;
  let pages;
  try{
    const index=await citations.load('citation-index');
    pages=(await citations.load('citations/'+index.paths[page])).records;
    if(!Object.values(pages).every(r=>r.release===index.release&&r.page===page&&r.edition===rev&&r.unit===unit&&r.source===source))throw Error();
  }catch{
    box.append('Citation data unavailable. The chapter remains readable. ');
    const retry=document.createElement('button');retry.textContent='Reload citations';
    retry.onclick=()=>location.reload();box.append(retry);return;
  }
  // Keep every heading and citation address in the document, including in print.
  if(page.startsWith('chapters/')){
    const main=document.querySelector('main');
    for(const id of ['chapter-status','drafting-guardrail']){
      const section=main.querySelector('section#'+id);
      if(section)main.append(section);
    }
    const paragraphs=[...main.querySelectorAll('#core-claim > p')];
    const plain=paragraphs.find(p=>p.textContent.includes('Reader claim.'));
    const formal=paragraphs.find(p=>/^\[[^\]]+\.core, label:/.test(p.textContent.trim()));
    const fields=formal?.textContent.trim().match(/^\[([^,]+), label: ([^,]+), support: ([^\]]+)\]/);
    if(plain&&fields){
      const detail=document.createElement('details'), summary=document.createElement('summary');
      summary.textContent='Full claim and evidence status';
      const table=document.createElement('table');
      ['Claim','Kind','Support'].forEach((name,i)=>{
        const row=table.insertRow(), th=document.createElement('th');
        th.scope='row';th.textContent=name;row.append(th);
        row.insertCell().textContent=fields[i+1];
      });
      plain.after(detail);detail.append(summary,table,formal);
    }
    if(/\/(integrated-reference-architecture|resource-economics-and-token-budgets)\.html$/.test(page)){
      const parts=[...main.querySelectorAll(':scope > section.level2')];
      const group=id=>/^(chapter-status|drafting-guardrail|interfaces|invariants|source-crosswalk|handoff|the-adaptive|predictive-state)/.test(id)?'reference':
        /^(price-|missing-reply|after-repair|one-transaction|what-scales-first|post-|qcsa-|p4|how-much|evidence-|codex-test|mature-research|failure-modes)/.test(id)?'evidence':'argument';
      const nav=document.createElement('nav');
      nav.className='chapter-parts';nav.setAttribute('aria-label','Chapter views');
      const view=new URLSearchParams(location.search).get('view');
      for(const [id,title] of [['all','Full chapter'],['argument','Argument'],['evidence','Evidence and tests'],['reference','Reference']]){
        const a=document.createElement('a');a.textContent=title;
        a.href=location.pathname+(id==='all'?'':'?view='+id);
        if((view||'all')===id)a.setAttribute('aria-current','page');
        nav.append(a);
      }
      if(new Set(parts.map(s=>group(s.id))).size===3){
        parts[0].before(nav);
        if(['argument','evidence','reference'].includes(view)){
          for(const part of parts)part.hidden=group(part.id)!==view;
        }
      }
    }
    function reveal(){
      const target=document.getElementById(location.hash.slice(1));
      if(!target)return;
      const hidden=target.closest('section[hidden]');
      if(hidden)hidden.hidden=false;
      const detail=target.closest('details');
      if(detail)detail.open=true;
      if(hidden||detail)target.scrollIntoView();
    }
    addEventListener('hashchange',reveal);reveal();
  }
  const sections=[...document.querySelectorAll('main section[id]')].filter(s=>Object.hasOwn(pages,s.id));
  let chosen=null, memory=[], timer;
  const read=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}};
  const keep=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return localStorage.getItem(k)===JSON.stringify(v)}catch{return false}};
  const current=()=>sections.findLast(s=>!s.closest('section[hidden]')&&s.getBoundingClientRect().top<=150)||sections.find(s=>!s.closest('section[hidden]'));
  const text=(s)=>s?.querySelector('h2,h3,h4,h5')?.textContent.trim()||document.title;
  const active=()=>chosen||current();
  const book=()=>({page,heading:active().id});
  const snapshot=r=>({...pages[r.heading],position:Math.round(scrollY)});
  const address=r=>'/'+r.page+'#'+encodeURIComponent(r.heading);
  const message=document.createElement('span');
  message.setAttribute('role','status');
  const tell=s=>message.textContent=s;
  function button(parent,t,fn){
    const b=document.createElement('button');b.type='button';b.textContent=t;b.onclick=fn;parent.append(b);return b;
  }
  const zoom=n=>{document.documentElement.style.setProperty('--reading-size',n+'%');document.body.classList.add('atlas-size');return n};
  const store=researchStore();
  let restored;
  try{restored=await store.shelf()}catch{/* Local-only bookmarks remain usable. */}
  let size=zoom(Math.min(180,Math.max(90,Number(read('atlas.size',restored?.reading.preferences.size??110))||110)));
  const marks=()=>[...new Map([...(restored?.reading.marks||[]),...read(key,[]),...memory].map(r=>[r.edition+address(r),r])).values()];
  if(restored?.reading.preferences.sans)document.querySelector('main').style.fontFamily='StackText,system-ui,sans-serif';
  if(restored?.reading.preferences.theme)window.dispatchEvent(new CustomEvent('reading-theme',{detail:restored.reading.preferences.theme}));
  const originalRows=()=>[...new Map([...read(key,[]),...memory].map(r=>[r.edition+address(r),r])).values()];
  async function save(){
    let r;try{r=snapshot(book())}catch{tell("Passage unavailable. Retry to save.");return}memory.push(r);
    const all=originalRows();
    if(keep(key,all)){memory=[];tell('Saved · '+r.title)}
    else tell('Temporary bookmark. Export before closing this page.');
  }
  function copy(){
    const url=new URL(asiMount+address(book()),location.origin);
    navigator.clipboard?.writeText(url.href).then(()=>tell('Copied · '+url.hash),()=>tell(url.href))??tell(url.href);
  }
  const modal=document.createElement('dialog');modal.className='atlas-modal';document.body.append(modal);
  function library(){
    modal.replaceChildren();button(modal,'Close',()=>modal.close());
    const h=document.createElement('h2');h.textContent='Saved passages';modal.append(h);
    for(const r of marks()){
      const p=document.createElement('p'),a=document.createElement('a');
      a.textContent=r.title+' · '+r.edition.slice(0,9)+(r.schema?'':' · legacy fingerprint');if(r.edition===rev)a.href=address(r);
      a.onclick=()=>{chosen=null;modal.close()};
      p.append(a);
      if(r.edition!==rev||!r.schema)citations.show(p,r).catch(()=>p.append(' Archive offline. '+(r.excerpt||'')));
      button(p,'Remove',async()=>{
        const other=x=>x.edition+address(x)!==r.edition+address(r);
        try{
          if(restored?.reading.marks.some(x=>!other(x))){
            const next=structuredClone(restored);
            next.reading.marks=next.reading.marks.filter(other);
            restored=await store.shelf(restored,next);
          }
          const rows=originalRows().filter(other);
          if(!keep(key,rows))throw Error('Storage unavailable');
          memory=[];library();
        }catch(err){p.append(' '+err.message)}
      });
      modal.append(p);
    }
    if(!marks().length) modal.append('Choose a heading to save a passage.');
    if(!modal.open) modal.showModal();
  }
  function choose(s,mark=false){
    try{localStorage.setItem('atlas.last','/'+page+'#'+s.id)}catch{}
    chosen=s;history.replaceState(null,'','#'+encodeURIComponent(s.id));
    if(mark)save();else tell('Selected · '+text(s));
  }
  if(!sections.length)return;
  const nav=JSON.parse(document.getElementById('u-depth').textContent);
  const options=panel.querySelector('.reading-options');
  const limit='When logging hides two failures, the visible 2/8 does not replace the full 4/10. Check an independent ledger covering all ten jobs.';
  const terms=[
    ['baseline','The alternative against which the proposed method is judged.'],
    ['authority','The actions a person or system has permission to take.'],
    ['observation','A recorded event. Its interpretation depends on how the event was selected and measured.'],
    ['ablation','A comparison that removes or changes a component to test its contribution.'],
    ['counterfactual','What would have happened under a different choice.'],
    ['inference','Using a trained model to compute an output.'],
    ['calibration','How closely stated probabilities match observed frequencies.']
  ];
  function depth(box,s){
    const precise=nav.pairs[s.id],choices=precise||nav.choices;
    const note=document.createElement('p');
    note.textContent=precise?'Continue at a related passage.':'This section has no direct match. Read the broader argument in '+(page.startsWith('reader/')?'the technical book.':'the Human Reader.');
    box.append(note);
    for(const [url,why] of choices){
      const a=citations.link(note,'/'+url,why);
      a.dataset.depth='true';
    }
    const passage=pages[s.id];
    const definitions=terms.filter(([word])=>passage.excerpt.toLowerCase().includes(word));
    for(const [word,text] of definitions){
      const line=document.createElement('p');
      line.textContent=word[0].toUpperCase()+word.slice(1)+' · '+text;box.append(line);
    }
    if(passage.uses.length)citations.load('sources').then(data=>{
      const group=document.createElement('div');
      for(const use of passage.uses){
        const record=data.records.find(x=>'source:'+x.id===use.id);
        if(!record)continue;
        const p=document.createElement('p');citations.link(p,record.path,record.title);
        p.append(' · '+use.limit);group.append(p);
      }
      box.prepend(group);
    }).catch(()=>note.append(' Sources offline. See the chapter bibliography.'));
    button(box,'Report an error',()=>{
      choose(s);
      const report=document.createElement('textarea');
      report.setAttribute('aria-label','Public locator and description of the error');
      report.value=passage.canonical+'\nBook '+rev+' · '+passage.section+'\nWhat needs correction? ';
      const hint=document.createElement('p');
      hint.textContent='Copy this draft into a repository issue. Leave out any private information. Nothing is sent automatically.';
      box.append(hint,report);
      citations.link(hint,'https://github.com/corbensorenson/asi-stack-book/issues/new','Issue tracker address');
      report.focus();
    });
  }
  for(const s of sections){
    const h=s.querySelector(':scope > :is(h2,h3,h4,h5)');
    if(!h)continue;
    const actions=document.createElement('div');actions.className='atlas-actions';
    button(actions,'Save passage',()=>choose(s,true));button(actions,'Copy link',()=>{choose(s);copy()});
    const editionBox=document.createElement('details');
    const label=document.createElement('summary');label.textContent='Source, question and evidence';editionBox.append(label);
    editionBox.addEventListener('toggle',()=>{
      if(!editionBox.open||editionBox.dataset.ready)return;editionBox.dataset.ready='yes';
      depth(editionBox,s);
      const copy=panel.querySelector('details').cloneNode(true);copy.open=true;editionBox.append(copy);
      const question=button(editionBox,'Ask privately about this passage',async()=>{
        choose(s);
        const passage=snapshot(book());
        location.href=asiMount+'/explore/notebook/?from=passage#'+encodeURIComponent(JSON.stringify([passage.edition,passage.release,passage.id]));
      });
      button(editionBox,'Copy citation',async()=>{
        choose(s);const r=snapshot(book());
        const citation=[r.title,document.title,r.canonical,'Book '+r.edition,'Source '+r.source,'Section '+r.section].join(' · ')+(s.id==='visibility-test'?' · '+limit:'');
        try{await navigator.clipboard.writeText(citation);tell('Copied citation for '+r.title)}
        catch{const t=document.createElement('textarea');t.readOnly=true;t.value=citation;t.setAttribute('aria-label','Citation');editionBox.append(t);t.select()}
      });
      const owner=page.split('/').pop().replace('.html','');
      const anchor=(page.startsWith('reader/')?unit:owner)+'#'+s.id;
      citations.link(editionBox,'/explore/search/#q='+encodeURIComponent(anchor),'Look up this heading');
      if(page.startsWith('reader/'))citations.link(editionBox,'/explore/map/#'+unit,'How this unit connects');
      if(['prefix-length-cost','parity-start'].includes(s.id))citations.link(editionBox,'/explore/search/#q=Shaw','Find Shaw and both chapter uses');
      editionBox.querySelectorAll('a').forEach(a=>a.onclick=()=>choose(s));
    });
    actions.append(editionBox);h.after(actions);
    if(s.id==='visibility-test'){
      const aside=document.createElement('aside');aside.className='u-reality';
      aside.textContent=limit+' A second dashboard fed by the same incomplete log will miss the same jobs.';
      const a=nav.pairs[s.id]?.[0];if(a)citations.link(aside,'/'+a[0],a[1]);
      s.append(aside);
    }
  }
  button(options,'Print',()=>window.print());
  button(options,'Change text width',()=>document.body.classList.toggle('u-narrow'));
  button(options,'Smaller',()=>{size=zoom(Math.max(90,size-10));keep('atlas.size',size)});
  button(options,'Larger',()=>{size=zoom(Math.min(180,size+10));keep('atlas.size',size)});
  button(options,'Reset size',()=>{size=zoom(110);keep('atlas.size',size)});
  const marksMenu=document.createElement('details'), toggle=document.createElement('summary');
  toggle.textContent='Bookmarks';marksMenu.append(toggle);box.append(marksMenu);
  button(marksMenu,'Save current passage',()=>choose(current(),true));
  button(marksMenu,'Saved passages',library);
  citations.link(marksMenu,'/explore/backup/','Back up or restore saved work');
  modal.setAttribute('aria-label','Saved passages');
  panel.querySelectorAll('a[data-hop]').forEach(a=>a.addEventListener('click',()=>{
    const s=sections.find(s=>s.id===location.hash.slice(1))||current();if(s)choose(s)
  }));
  button(marksMenu,'Export bookmarks',()=>{
    const a=document.createElement('a');a.download='asi-passages.json';a.href=URL.createObjectURL(new Blob([JSON.stringify({schema:'passages/3',marks:marks()})]));
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  });
  const input=document.createElement('input');input.type='file';input.accept='.json';input.hidden=true;
  button(marksMenu,'Import bookmarks',()=>input.click());
  input.onchange=async()=>{
    try{
      const file=input.files[0];if(!file||file.size>2000000)throw Error();
      const data=JSON.parse(await file.text());
      const rows=Array.isArray(data)?await Promise.all(data.map(citations.numeric)):
        ['passages/2','passages/3'].includes(data?.schema)?data.marks:null;
      if(!Array.isArray(rows)||!rows.length)throw Error();
      for(const row of rows)await citations.validate(row);
      const seen=new Map(marks().map(r=>[r.edition+address(r),r]));
      for(const r of rows){
        const k=r.edition+address(r),prior=seen.get(k);
        if(prior&&JSON.stringify(prior)!==JSON.stringify(r))throw Error('Conflicting bookmark. Use backup preview.');
        seen.set(k,r);
      }
      memory.push(...rows);tell(keep(key,originalRows())?'Imported passages.':'Temporary import. Export before closing.');
    }catch{tell('Invalid or unavailable passage. Existing bookmarks retained.')}finally{input.value=''}
  };
  box.append(input,message);
  const track=document.createElement('progress');track.max=1;track.className='atlas-progress';track.setAttribute('aria-label','Reading position');box.append(track);
  function scroll(){
    track.value=scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight);
    clearTimeout(timer);timer=setTimeout(()=>{const s=current();keep(progress,[s.id,Math.round(s.getBoundingClientRect().top)]);
      try{localStorage.setItem('atlas.last','/'+page+'#'+s.id)}catch{}},220);
  }
  addEventListener('pagehide',()=>{
    clearTimeout(timer);
    const s=chosen||current();
    try{localStorage.setItem('atlas.last','/'+page+'#'+s.id)}catch{}
  });
  addEventListener('scroll',scroll,{passive:true});
  const saved=read(progress,null);
  if(!location.search&&!location.hash&&saved&&Array.isArray(saved))addEventListener('load',()=>{const s=sections.find(x=>x.id===saved[0]);if(s&&scrollY<10)scrollBy(0,s.getBoundingClientRect().top-saved[1])},{once:true});
  scroll();
})();
