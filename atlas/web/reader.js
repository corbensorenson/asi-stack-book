(() => {
  const panel=document.querySelector('.atlas-reader'), box=document.getElementById('reading-tools');
  const rev=document.querySelector('[name=book-revision]').content;
  const {unit,page,source}=panel.dataset;
  const key='atlas.reading.v2', progress='atlas.scroll.'+rev+'.'+page;
  const sections=[...document.querySelectorAll('main section[id]')];
  let chosen=null, memory=[], timer;
  const read=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}};
  const keep=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return localStorage.getItem(k)===JSON.stringify(v)}catch{return false}};
  const current=()=>sections.findLast(s=>s.getBoundingClientRect().top<=150)||sections[0];
  const text=(s)=>s?.querySelector('h2,h3,h4,h5')?.textContent.trim()||document.title;
  const active=()=>chosen||current();
  const book=()=>({edition:rev,unit,page,heading:active().id,source,readerSource:panel.dataset.reader,position:Math.round(scrollY),title:text(active()),
    excerpt:active().innerText.slice(0,640),canonical:'https://corbensorenson.github.io/asi-stack-book/'+page+'#'+encodeURIComponent(active().id)});
  const snapshot=async r=>{
    const bytes=new TextEncoder().encode(active().innerText);
    r.section=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
    return r;
  };
  const address=r=>'/'+r.page+'#'+encodeURIComponent(r.heading);
  const message=document.createElement('span');
  message.setAttribute('role','status');
  const tell=s=>message.textContent=s;
  function button(parent,t,fn){
    const b=document.createElement('button');b.type='button';b.textContent=t;b.onclick=fn;parent.append(b);return b;
  }
  const zoom=n=>{document.documentElement.style.setProperty('--reading-size',n+'%');document.body.classList.add('atlas-size');return n};
  let size=zoom(Math.min(180,Math.max(90,Number(read('atlas.size',110))||110)));
  const marks=()=>[...new Map([...read(key,[]),...memory].map(r=>[r.edition+address(r),r])).values()];
  async function save(){
    const r=await snapshot(book());memory.push(r);
    const all=marks();
    if(keep(key,all)){memory=[];tell('Saved · '+r.title)}
    else tell('Temporary bookmark. Export before closing this page.');
  }
  function copy(){
    const url=new URL(address(book()),location.origin);
    navigator.clipboard?.writeText(url.href).then(()=>tell('Copied · '+url.hash),()=>tell(url.href))??tell(url.href);
  }
  const modal=document.createElement('dialog');modal.className='atlas-modal';document.body.append(modal);
  function library(){
    modal.replaceChildren();button(modal,'Close',()=>modal.close());
    const h=document.createElement('h2');h.textContent='Saved passages';modal.append(h);
    for(const r of marks()){
      const p=document.createElement('p'),a=document.createElement('a');
      a.textContent=r.title+' · '+r.edition.slice(0,9);if(r.edition===rev)a.href=address(r);
      a.onclick=()=>{chosen=null;modal.close()};
      p.append(a);
      if(r.edition!==rev)citations.show(p,r).catch(()=>p.append(' Archive offline. '+(r.excerpt||'')));
      button(p,'Remove',()=>{const rows=marks().filter(x=>x.edition+address(x)!==r.edition+address(r));memory=rows;if(keep(key,rows)){memory=[];library()}else tell('Storage unavailable')});
      modal.append(p);
    }
    if(!marks().length) modal.append('Choose a heading to save a passage.');
    if(!modal.open) modal.showModal();
  }
  function choose(s,mark=false){
    chosen=s;history.replaceState(null,'','#'+encodeURIComponent(s.id));
    if(mark)save();else tell('Selected · '+text(s));
  }
  if(!sections.length)return;
  for(const s of sections){
    const h=s.querySelector(':scope > :is(h2,h3,h4,h5)');
    if(!h)continue;
    const actions=document.createElement('div');actions.className='atlas-actions';
    button(actions,'Save passage',()=>choose(s,true));button(actions,'Copy link',()=>{choose(s);copy()});
    const editionBox=document.createElement('details');
    const label=document.createElement('summary');label.textContent='Source, question and evidence';editionBox.append(label);
    editionBox.addEventListener('toggle',()=>{
      if(!editionBox.open||editionBox.dataset.ready)return;editionBox.dataset.ready='yes';
      const copy=panel.querySelector('details').cloneNode(true);copy.open=true;editionBox.append(copy);
      const question=button(editionBox,'Ask privately about this passage',async()=>{
        choose(s);
        const passage=await snapshot(book());
        if(!keep('atlas.passage',passage)){tell('Storage unavailable. Copy the citation before opening the notebook.');return}
        location.href='/explore/notebook/?from=passage';
      });
      button(editionBox,'Copy citation',async()=>{
        choose(s);const r=await snapshot(book());
        const citation=[r.title,document.title,r.canonical,'Book '+r.edition,'Source '+r.source,'Section '+r.section].join(' · ');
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
  }
  button(box,'Smaller',()=>{size=zoom(Math.max(90,size-10));keep('atlas.size',size)});
  button(box,'Larger',()=>{size=zoom(Math.min(180,size+10));keep('atlas.size',size)});
  button(box,'Reset size',()=>{size=zoom(110);keep('atlas.size',size)});
  button(box,'Saved passages',library);
  modal.setAttribute('aria-label','Saved passages');
  panel.querySelectorAll('a[data-hop]').forEach(a=>a.addEventListener('click',()=>{
    const s=sections.find(s=>s.id===location.hash.slice(1))||current();if(s)choose(s)
  }));
  button(box,'Export bookmarks',()=>{
    const a=document.createElement('a');a.download='asi-passages.json';a.href=URL.createObjectURL(new Blob([JSON.stringify({schema:'passages/3',marks:marks()})]));
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  });
  const input=document.createElement('input');input.type='file';input.accept='.json';input.hidden=true;
  button(box,'Import bookmarks',()=>input.click());
  input.onchange=async()=>{
    try{
      const file=input.files[0];if(!file||file.size>2000000)throw Error();
      const data=JSON.parse(await file.text()),old=await (await fetch('/explore/data/legacy.json')).json();
      let rows;
      if(Array.isArray(data)){
        rows=data.map(position=>{
          if(!/^\d+\/\d+$/.test(position))throw Error();
          const [u,n]=position.split('/'),a=old.units[u];
          return {page:a.path,unit:a.id,heading:a.anchors[n],title:a.anchors[n],edition:old.source_commit,source:'v1'};
        });
      }else if(['passages/2','passages/3'].includes(data.schema))rows=data.marks;
      const routes=await (await fetch('/explore/routes.json')).json();
      const archive=await citations.history();
      if(routes.source_commit!==rev||!Array.isArray(rows)||rows.some(r=>{
        if(!r||typeof r.title!=='string'||!/^([a-f0-9]{40})$/.test(r.edition)||typeof r.page!=='string'||typeof r.heading!=='string')return true;
        const oldPage=archive.pages[r.page];
        if(r.edition===archive.previous&&oldPage?.entries[r.heading]&&oldPage.old.unit===r.unit)return false;
        return ![rev,old.source_commit].includes(r.edition)||!routes.anchors[r.page]?.includes(r.heading)||!routes.crosswalk.some(x=>x.unit_id===r.unit&&(x.technical_path===r.page||'reader/'+x.reader_path===r.page));
      }))throw Error();
      memory.push(...rows);tell(keep(key,marks())?'Imported passages.':'Temporary import. Export before closing.');
    }catch{tell('Invalid or unavailable passage. Existing bookmarks retained.')}finally{input.value=''}
  };
  box.append(input,message);
  const track=document.createElement('progress');track.max=1;track.className='atlas-progress';track.setAttribute('aria-label','Reading position');box.append(track);
  function scroll(){
    track.value=scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight);
    clearTimeout(timer);timer=setTimeout(()=>{const s=current();keep(progress,[s.id,Math.round(s.getBoundingClientRect().top)])},220);
  }
  addEventListener('scroll',scroll,{passive:true});
  const saved=read(progress,null);
  if(!location.hash&&saved&&Array.isArray(saved))addEventListener('load',()=>{const s=sections.find(x=>x.id===saved[0]);if(s&&scrollY<10)scrollBy(0,s.getBoundingClientRect().top-saved[1])},{once:true});
  scroll();
})();
