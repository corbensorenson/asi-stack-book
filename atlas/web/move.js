// Never parse an exported document as live HTML. In particular, do not fetch icons.
// Match only the three previous reader origins. Keep account-specific hostnames
// out of the public directory and never visit a submitted URL.
const formerOrigins = new Set([
  '40a0a2e073d73a612e84fed9f0ee95b0f34d84de1b19800b03b6ed053ec01333',
  'cf8e81003c7f771a7e7a49f04621fbfe8741df14e23a9262973ec18c41bf720f',
  '913331abe8802b65523ae496320792f28bc618df289644cd8ad50860fb2d1102'
]);
async function formerReader(text, cache) {
  let url;
  try {url=new URL(text)} catch {return null}
  if(url.protocol!=='https:'||!url.hostname.endsWith('.chatgpt.site'))return null;
  if(!cache.has(url.origin)){
    const digest=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(url.origin));
    const pin=Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('');
    cache.set(url.origin,formerOrigins.has(pin));
  }
  return cache.get(url.origin)?url.origin:null;
}

function migrateLink(text, files, here, former=null) {
  const old = 'https://corbensorenson.github.io';
  const raw = text.trim();
  if (!raw || raw.length > 8192 || /[\u0000-\u001f\\]/.test(raw)) return null;
  try {
    const u = new URL(raw);
    if (u.username || u.password) return null;
    const github=u.origin===old && /^\/asi-stack-book(?:\/|$)/.test(u.pathname);
    if (!github && u.origin!==former) return null;
    let path = github ? u.pathname.slice('/asi-stack-book'.length) || '/' : u.pathname;
    if (path.startsWith('//') || /%(?:2f|5c|00)/i.test(path)) return null;
    const decoded=decodeURIComponent(path.slice(1));
    if(decoded.startsWith('latest/explore/'))return null;
    let name = decoded.replace(/^latest\//,'');
    if (!name || name.endsWith('/')) name += 'index.html';
    if (!Object.hasOwn(files,name)) {
      if (Object.hasOwn(files,name+'/index.html')) {name+='/index.html';path+='/'}
      else if (Object.hasOwn(files,name+'.html')) {name+='.html';path+='.html'}
      else return null;
    }
    const address = new URL(path+u.search+u.hash, here);
    if (address.origin !== here) return null;
    const id = decodeURIComponent(u.hash.slice(1));
    return {url:address.href, name, review:!!id && name.endsWith('.html') &&
      id !== 'top' && !files[name].includes(id)};
  } catch {return null}
}

function readExport(text) {
  const links=[];
  // Exports from Chrome, Safari and Firefox use quoted HREFs. Ignore all source
  // markup, including event handlers and bookmark titles. Regenerate safe titles.
  for (const m of text.matchAll(/<a\s+[^<>]*?\shref\s*=\s*(?:"([^"]*)"|'([^']*)')|<a\s+href\s*=\s*(?:"([^"]*)"|'([^']*)')/gi)) {
    const url=m[1]||m[2]||m[3]||m[4]||'';
    links.push(url.replace(/&(?:amp|#38|#x26);/gi,'&').replace(/&quot;/gi,'"'));
  }
  return links;
}

function exportHTML(rows) {
  const escape = text=>text.replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;');
  return '<!DOCTYPE NETSCAPE-Bookmark-file-1>\n<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">\n'+
    '<TITLE>The ASI Stack</TITLE>\n<H1>Bookmarks</H1>\n<DL><p>\n<DT><H3>The ASI Stack</H3>\n<DL><p>\n'+
    rows.map(r=>'<DT><A HREF="'+escape(r.url)+'">'+escape(r.title)+'</A>').join('\n')+'\n</DL><p>\n</DL><p>\n';
}

if (typeof module !== 'undefined') module.exports={migrateLink,formerReader,readExport,exportHTML};
else (async()=>{
  const get=id=>document.getElementById(id);
  const status=get('move-status'),list=get('moved'),input=get('old-file'),button=get('convert');
  let rows=[],generation=0,files;
  function reset(){
    list.replaceChildren();get('move-actions').hidden=true;rows=[];return ++generation;
  }
  async function convert(values) {
    const seq=reset(),hosts=new Map();
    const seen=new Set();
    let review=0;
    for(const value of values){
      if(!value.trim())continue;
      const former=asiMount?await formerReader(value,hosts):null;
      if(seq!==generation)return;
      const item=migrateLink(value,files,location.origin,former);
      if(!item)continue;
      if(asiMount)item.url=location.origin+asiMount+item.url.slice(location.origin.length);
      if(seen.has(item.url))continue;
      seen.add(item.url);
      if(item.review)review++;
      const url=new URL(item.url);
      item.title=item.name.replace(/(?:^|\/)index\.html$/,'').replace(/\.html$/,'').replace(/[-_]/g,' ')||'The ASI Stack';
      if(url.hash)item.title+=' · '+decodeURIComponent(url.hash.slice(1));
      rows.push(item);
    }
    status.textContent=rows.length+' recognized · '+review+' fragments to check · '+
      (values.filter(v=>v.trim()).length-rows.length)+' skipped.'+(rows.length>20?' Showing the first 20. Both downloads include all recognized addresses.':'');
    get('move-actions').hidden=!rows.length;
    for(const row of rows.slice(0,20)){
      const li=document.createElement('li'),a=document.createElement('a');
      a.href=row.url;a.textContent=row.title;a.rel='noreferrer';
      li.append(a,document.createTextNode(row.review?'Check fragment':'Address found'));list.append(li);
    }
  }
  function download(text,name,type){
    if(!rows.length)return;
    const a=document.createElement('a'),url=URL.createObjectURL(new Blob([text],{type}));
    a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),30000);
  }
  try {
    const r=await fetch(asiMount+'/explore/moves.json',{redirect:'error'});
    const b=await r.arrayBuffer();
    const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),n=>n.toString(16).padStart(2,'0')).join('');
    if(!r.ok||hash!==document.querySelector('[data-index].u-move').dataset.index)throw Error();
    const data=JSON.parse(new TextDecoder().decode(b));
    if(data.book!==document.querySelector('[name=book-revision]').content)throw Error();
    files=data.files;
  }catch{
    status.textContent='The directory is unavailable or out of date. Reload before converting.';return;
  }
  input.disabled=button.disabled=false;
  status.textContent='Ready. Your file stays in this tab.';
  button.onclick=()=>{input.value='';convert(get('old-links').value.split(/\r?\n/))};
  get('old-links').oninput=()=>{reset();status.textContent='Choose Find links to check these addresses.'};
  input.onchange=async()=>{
    const seq=reset(),file=input.files[0];
    if(!file||file.size>10000000){status.textContent='Choose an HTML export up to 10 MB.';return}
    try{const text=await file.text();if(seq===generation)await convert(readExport(text))}
    catch{if(seq===generation)status.textContent='Could not read that file.'}
  };
  get('export-links').onclick=()=>download(exportHTML(rows),'asi-bookmarks.html','text/html;charset=utf-8');
  get('export-list').onclick=()=>download(rows.map(r=>r.url).join('\n')+'\n','asi-addresses.txt','text/plain;charset=utf-8');
})();
