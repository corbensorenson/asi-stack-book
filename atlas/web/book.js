// Public Pages uses a project prefix. Stored citations stay relative to the book.
const asiMount=document.querySelector('meta[name="book-root"]')?.content||'';
(() => {
  "use strict";
  const revision = document.querySelector('meta[name="book-revision"]')?.content;
  const localPath = location.pathname.slice(asiMount.length);
  // Fixed reading and disclosure IDs only. The search text never enters the address.
  const revealed=new Set();
  function revealReading(){
    // Undo only the opening we did, leaving other notes and the reader's
    // own open controls alone when moving back to an exercise.
    for(const note of revealed)note.open=false;
    revealed.clear();
    if(!/^#[a-z0-9_.-]+$/i.test(location.hash))return;
    const el=document.getElementById(location.hash.slice(1));
    if(el?.hasAttribute('data-worked')){
      const section=el.closest('section[id]');
      if(!section||el.id!==section.id+'--worked')return;
      for(const note of section.querySelectorAll('details[id^=note-]')){
        if(note.open||note.closest('section')!==section)continue;
        revealed.add(note);
        note.open=true;
      }
      el.scrollIntoView({block:'start'});
      return;
    }
    if(!el?.matches('details.reading,details[id^=note-],details.branches[id]'))return;
    if(!el.open&&el.matches('details.branches'))revealed.add(el);
    el.open=true;
    el.scrollIntoView({block:'start'});
  }
  if(document.querySelector('details.reading,details[id^=note-],details.branches[id]')){
    revealReading();
    window.addEventListener('hashchange',revealReading);
  }
  function resolveLegacy(hash,data) {
      const [mode,...args] = hash.slice(1).split('/');
      if(!['read','map','home','compare'].includes(mode))throw Error('Unsupported location');
      const demand = ok => {if (!ok) throw Error('Invalid saved location')};
      const number = (n,max,min=0) => {
        demand(/^\d+$/.test(n) && +n>=min && +n<=max);
        return +n;
      };
      let url = '/';
      if (mode==='read'||mode==='map') {
        demand(args.length<=(mode==='map'?1:2));
        const unit = data.units[number(args[0]??1,26,1)];
        url = mode==='map'?'/explore/map/#'+unit.id:'/'+unit.path+(args.length===2?'#'+unit.anchors[number(args[1],unit.anchors.length-1)]:'');
      } else if (mode==='compare') {
        demand(args.length===0 || (args.length>=2 && args.length<=6));
        const [a,b] = [args[0]??27,args[1]??33].map(x=>data.models[number(x,data.models.length-1)]);
        const retention=args[3]??'bounded';
        demand(a!==b && ['bounded','full'].includes(retention));
        const params=new URLSearchParams({v:2,a,b,tokens:number(args[2]??8192,1048576,1),retention});
        [a,b].forEach((id,i)=>{
          const k=data.loops[id]?.[0], x=args[i+4];
          if (x!==undefined) {
            if (k) params.set('passes'+k,number(x,k===48?4:64,1));
            else demand(x==='0');
          }
        });
        url='/architecture/?'+params+'#compare';
      } else demand(args.length===0);
      return url;
  }
  if(localPath.startsWith('/explore/backup/'))window.resolveLegacy=resolveLegacy;
  async function legacy() {
    if (!/^#(read|map|compare|home)(\/|$)/.test(location.hash)) return;
    try {
      const data = await (await fetch(asiMount+'/explore/data/legacy.json')).json();
      location.replace(asiMount+resolveLegacy(location.hash,data));
    } catch {
      const banner=document.createElement('div');
      banner.setAttribute('role','alert');
      banner.innerHTML='Could not restore this link. Check the original numbers and limits. <a href="/explore/">Open the guide</a> or <button>Retry</button>';
      banner.querySelector('button').onclick=()=>location.reload();
      document.body.prepend(banner);
    }
  }
  if (['/','/index.html','/explore/','/explore/index.html'].includes(localPath)) {
    addEventListener('hashchange',legacy);
    legacy();
  }
})();
(() => {
  const bar=document.getElementById('atlas-bar')||document.querySelector('header .actions');
  if(!bar)return;
  const theme=document.createElement('button');
  const apply=dark=>{theme.textContent=dark?'Light':'Dark';document.body.classList.toggle('atlas-night',dark);document.documentElement.dataset.theme=dark?'dark':'light'};
  let dark=false;try{dark=localStorage.getItem('atlas.theme')==='dark'}catch{}
  apply(dark);
  addEventListener('reading-theme',e=>{
    try{if(!localStorage.getItem('atlas.theme')){dark=e.detail==='dark';apply(dark)}}catch{}
  });
  const actions=bar.querySelector('.u-actions')||bar;
  const drawer=bar.querySelector('.u-drawer');
  actions.append(theme);theme.className='u-theme';
  const resume=document.querySelector('.u-resume');
  if(resume)try{
    const last=localStorage.getItem('atlas.last');
    if(/^\/(reader\/)?chapters\/[a-z0-9_-]+\.html#[a-z0-9_.-]+$/i.test(last)&&last!==localStorage.getItem('atlas.dismiss')){
      const a=resume.querySelector('a');
      a.href=last;a.textContent='Continue reading · '+last.split('#')[1].replaceAll('-',' ');
      resume.hidden=false;
      resume.querySelector('button').onclick=()=>{resume.hidden=true;try{localStorage.setItem('atlas.dismiss',last)}catch{}};
    }
  }catch{}
  const menu=bar.querySelector('.u-menu');
  if(menu){
    menu.addEventListener('keydown',e=>{if(e.key==='Escape'){menu.open=false;menu.querySelector('summary').focus()}});
    document.addEventListener('click',e=>{if(!menu.contains(e.target)||e.target.closest('a'))menu.open=false});
    menu.addEventListener('focusout',e=>{if(e.relatedTarget&&!menu.contains(e.relatedTarget))menu.open=false});
  }
  theme.onclick=()=>{dark=!dark;apply(dark);try{localStorage.setItem('atlas.theme',dark?'dark':'light')}catch{}};
  // Only a public, same-origin reading location survives a reload.
  const originKey='asi.from.'+location.pathname;
  let prev;
  try{prev=sessionStorage.getItem(originKey)}catch{}
  if(prev&&/^\/(reader\/)?(chapters|appendices)\/[a-z0-9_.-]+\.html#[a-z0-9_.-]+$/i.test(prev)){
    const a=document.createElement('a');a.textContent='Return to passage';a.href=prev;
    const target=document.querySelector('.atlas-reader')||document.querySelector('main');
    if(target)target.prepend(a);
  }
})();
if(document.getElementById('all-tokens')){
  const el=document.getElementById('all-tokens'),launch=document.getElementById('launch');
  const calculation=el.closest('details#calculation');
  let openedByLink=false;
  function showCalculation(){
    if(!calculation)return;
    if(location.hash==='#calculation'){
      if(!calculation.open){calculation.open=true;openedByLink=true}
      calculation.scrollIntoView({block:'start'});
    }else if(openedByLink){
      calculation.open=false;
      openedByLink=false;
    }
  }
  showCalculation();
  window.addEventListener('hashchange',showCalculation);
  el.onchange=()=>{
    const bill=document.getElementById('bill');
    const costs=JSON.parse(bill.dataset.costs)[el.checked?'full':'bounded'];
    const fit=costs.map((v,i)=>v<=600?'Gemma '+(3+i):'').filter(Boolean);
    bill.textContent=costs.map(n=>n.toLocaleString('en-US')).join(' and ')+' MiB · '+(fit.length===2?'both fit':fit.length?'only '+fit[0]+' fits':'neither fits');
    const u=new URL(launch.href);u.searchParams.set('retention',el.checked?'full':'bounded');launch.href=u.href;
  };el.onchange();
}
(() => {
  const bar=document.getElementById('atlas-bar'),page=document.querySelector('[name=atlas-path]')?.content;
  const zoom=document.getElementById('mapzoom');
  if(zoom)zoom.oninput=()=>{document.querySelector('#overview svg').style.width=zoom.value+'%'};
  if(!bar)return;
  const shelf=document.querySelector('.reading-options')||document.querySelector('main')||bar;
  const drawer=bar.querySelector('.u-drawer');
  const add=(t,fn)=>{const b=document.createElement('button');b.textContent=t;b.onclick=fn;shelf.prepend(b);return b};
  const isPaper=/^papers\/[a-zA-Z0-9_.-]+\.html$/.test(page)&&page!=='papers/index.html';
  if(isPaper){
    const b=add('Pin paper',()=>{
      try{localStorage.setItem('atlas.paper',page);b.textContent='Pinned for reading'}catch{b.textContent='Storage unavailable'}
    });
    const a=document.createElement('a');a.textContent='Chapter citations';a.href='/explore/library/#'+page.slice(7,-5);(document.querySelector(".atlas-reader")||drawer||bar).append(a);
  }
  if(page?.startsWith('chapters/')||page?.startsWith('reader/chapters/')){
    let saved;try{saved=localStorage.getItem('atlas.paper')}catch{}
    if(/^papers\/[a-zA-Z0-9_.-]+\.html$/.test(saved)){
      const side=document.createElement('aside');side.className='paper-side';side.hidden=true;
      side.innerHTML='<button type="button">Close</button> <button type="button">Unpin</button><iframe title="Pinned manuscript" loading="lazy"></iframe>';
      const b=add('Read beside paper',()=>{side.hidden=false;side.lastChild.src=asiMount+'/'+saved;side.firstChild.focus()});
      side.firstChild.onclick=()=>{side.hidden=true;b.focus()};
      side.children[1].onclick=()=>{try{localStorage.removeItem('atlas.paper');b.remove();side.remove()}catch{}};
      document.body.append(side);
    }
  }
  if(page?.startsWith('reader/chapters/')||page?.startsWith('chapters/')){
    const b=add('Quiet reading',()=>{b.textContent=document.body.classList.toggle('quiet-book')?'Show contents':'Quiet reading'});
  }
  if(page==='products/evidence-registry/knowledge-graph/index.html'){
    const labels=document.querySelectorAll('h1');
    if(labels.length){const a=document.createElement('a');a.href='/explore/map/';a.textContent='Return to reading connections';labels[0].after(a)}
  }
})();
(() => {
 const menu=document.querySelector('.atlas-menu');
 if(menu){
   menu.onkeydown=e=>{if(e.key==='Escape'){menu.open=false;menu.querySelector('summary').focus()}};
   document.addEventListener('click',e=>{if(!menu.contains(e.target))menu.open=false});
   menu.addEventListener('focusout',e=>{if(e.relatedTarget&&!menu.contains(e.relatedTarget))menu.open=false});
 }
 // Fragment navigation also works when the destination starts in a folded unit.
 if(document.querySelector('details.reading-group')){
   const reveal=()=>{
     const entry=document.querySelector(':target');
     const group=entry?.closest('details.reading-group');
     if(!group)return;
     group.open=true;
     entry.scrollIntoView({block:'start'});
   };
   addEventListener('hashchange',reveal);
   reveal();
 }
 const target=document.querySelector('main');
 if(target)target.addEventListener('click',e=>{
   const a=e.target.closest('a'),section=a?.closest('section[id]');
   if(a&&section&&a.origin===location.origin&&a.pathname!==location.pathname){
     const fragment='#'+encodeURIComponent(section.id);
     history.replaceState(history.state,'',fragment);
     if(document.querySelector('.atlas-reader')){
       try{sessionStorage.setItem('asi.from.'+a.pathname,location.pathname.slice(asiMount.length)+fragment)}catch{}
     }
   }
 });
 addEventListener('beforeprint',()=>document.querySelectorAll('main details:not([open])').forEach(el=>{el.dataset.printOpen='';el.open=true}));
 addEventListener('afterprint',()=>document.querySelectorAll('[data-print-open]').forEach(el=>{el.open=false;delete el.dataset.printOpen}));
})();

// Expand the original introduction before landing on a historical fragment.
if(document.querySelector('.u-contents')){
  const reveal=()=>{
    const target=document.querySelector('.u-contents :target');
    if(!target)return;
    for(let node=target;node;node=node.parentElement)if(node.matches('details'))node.open=true;
    target.scrollIntoView({block:'start'});
  };
  addEventListener('hashchange',reveal);
  reveal();
}

// Keep queries and free text out of saved links. Only retain a real page anchor.
(()=>{
 const drawer=document.querySelector('.u-drawer');
 if(!drawer||!location.pathname.match(/^\/[a-zA-Z0-9_./-]+$/))return;
 const revision=document.querySelector('[name=book-revision]')?.content;
 if(!revision)return;
 const address=()=>location.pathname+(/^#[a-z0-9_.-]+$/i.test(location.hash)&&document.getElementById(location.hash.slice(1))?location.hash:'');
 const status=document.createElement('span');status.setAttribute('role','status');
 function action(label,fn){
   const b=document.createElement('button');b.type='button';b.textContent=label;b.onclick=fn;drawer.append(b);
 }
 action('Copy page link',async()=>{
   const url=location.origin+address();
   try{await navigator.clipboard.writeText(url);status.textContent='Copied · '+revision.slice(0,9)}
   catch{status.textContent=url}
 });
 action('Save this page',async()=>{
   const source=address();
   try{
     if(typeof researchStore==='undefined')await new Promise((ok,fail)=>{
       const script=document.createElement('script');script.src=asiMount+'/explore/store.js';script.onload=ok;script.onerror=fail;document.head.append(script);
     });
     const store=researchStore(),claim=document.title;
     const original={source,id:'page:'+source,claim,finding:'Page bookmark · '+source,limit:'Location only. Check the linked edition before citing.'};
     await store.mutate(null,await store.seal({uid:crypto.randomUUID(),version:1,fields:[claim,'',source,'','','','',''],revision,original,scenario:null,citation:null}));
     status.textContent='Saved in the notebook · '+revision.slice(0,9);
   }catch{status.textContent='Unable to save. Copy the link instead.'}
 });
 drawer.append(status);
})();

// Give keyboard access to overflow only while the contents exceed the viewport.
(()=>{
 const nodes=document.querySelectorAll('main :is(table,pre,figure,.math.inline,.math.display,.table-responsive),.u-cover pre');
 if(!nodes.length||!window.ResizeObserver)return;
 let hint;
 const observer=new ResizeObserver(entries=>{
   for(const {target:el} of entries){
     const css=getComputedStyle(el);
     const wide=el.clientWidth>0&&['auto','scroll'].includes(css.overflowX)&&el.scrollWidth>el.clientWidth;
     if(wide&&!el.hasAttribute('tabindex')){
       if(!hint){
         hint=document.createElement('span');hint.hidden=true;hint.id='horizontal-help';
         hint.textContent='Use the left and right arrow keys to read across.';document.body.append(hint);
       }
       el.dataset.scrollHelp=el.getAttribute('aria-describedby')||'';
       el.setAttribute('tabindex','0');
       el.setAttribute('aria-describedby',(el.dataset.scrollHelp+' horizontal-help').trim());
     }else if(!wide&&el.hasAttribute('data-scroll-help')){
       el.removeAttribute('tabindex');
       if(el.dataset.scrollHelp)el.setAttribute('aria-describedby',el.dataset.scrollHelp);
       else el.removeAttribute('aria-describedby');
       delete el.dataset.scrollHelp;
     }
   }
 });
 for(const el of nodes)observer.observe(el);
})();

// Give keyboard users a stop only for equations that actually scroll.
(() => {
  const wrappers = document.querySelectorAll('.math.inline');
  if (!wrappers.length) return;
  function update(el) {
    if (el.scrollWidth > el.clientWidth || el.scrollHeight > el.clientHeight) el.tabIndex = 0;
    else el.removeAttribute('tabindex');
  }
  const resize = new ResizeObserver(rows => rows.forEach(row => update(row.target)));
  for (const el of wrappers) resize.observe(el);
  document.fonts.ready.then(() => wrappers.forEach(update));
})();

// Reference addresses are text. Reading a source record must not contact a publisher.
(() => {
  const mark=a=>{
    if(a.hasAttribute('href')){
      let url;
      try{url=new URL(a.getAttribute('href'),location.href)}catch{return}
      if(url.origin===location.origin){
        // Data records contain book-relative paths. Keep these stable across
        // hosting prefixes and only mount the link at the point of display.
        if(asiMount && !url.pathname.startsWith(asiMount+'/')){
          url.pathname=asiMount+url.pathname;
          a.href=url.href;
        }
        return;
      }
      if(['blob:','data:'].includes(url.protocol))return;
      a.dataset.reference=a.getAttribute('href');
      a.removeAttribute('href');
    }
    if(!a.hasAttribute('data-reference'))return;
    a.removeAttribute('target');
    a.setAttribute('role','button');
    a.setAttribute('aria-haspopup','dialog');
    a.tabIndex=0;
    a.title='Show source address';
  };
  const scan=el=>{
    if(el.matches('a,area'))mark(el);
    for(const child of el.querySelectorAll('a[href],a[data-reference],area[href]'))mark(child);
  };
  scan(document.documentElement);
  new MutationObserver(records=>{
    for(const r of records){
      if(r.type==='attributes'&&r.target.matches('a[href],area[href]'))mark(r.target);
      for(const child of r.addedNodes)if(child.nodeType===1)scan(child);
    }
  }).observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:['href']});
  function activate(e){
    const a=e.target.closest?.('a,area');
    if(!a)return;
    if(a.hasAttribute('href'))mark(a);
    if(!a.hasAttribute('data-reference'))return;
    e.preventDefault();e.stopImmediatePropagation();
    const dialog=document.createElement('dialog');
    dialog.className='source-address';
    dialog.setAttribute('aria-labelledby','source-heading');
    dialog.innerHTML='<h2 id="source-heading">Source address</h2><p>This reference stays in the book. Copy the address to consult the original separately.</p><label>Address<textarea rows="4" readonly></textarea></label><button type="button">Copy address</button> <button type="button">Close</button><p role="status"></p>';
    const field=dialog.querySelector('textarea'),[copy,close]=dialog.querySelectorAll('button');
    field.value=a.dataset.reference;
    copy.onclick=async()=>{
      const feedback=dialog.querySelector('[role=status]');
      try{await navigator.clipboard.writeText(field.value);feedback.textContent='Copied.'}
      catch{field.focus();field.select();feedback.textContent='Address selected. Use your device’s copy command.'}
    };
    close.onclick=()=>dialog.close();
    dialog.onclose=()=>{dialog.remove();a.focus({preventScroll:true})};
    document.body.append(dialog);dialog.showModal();
  }
  addEventListener('click',activate,true);
  addEventListener('auxclick',activate,true);
  addEventListener('keydown',e=>{
    if((e.key===' '||e.key==='Enter')&&e.target.matches('a[data-reference]'))activate(e);
  },true);
})();
