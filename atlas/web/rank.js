// BM25, one winning section per page. Shared by the browser and local tools.
// No lessons, query logs or topic-specific rules enter these scores.
const wordIndex=(()=>{
  const stop=new Set('a an and are as at be by can could do does for from how i in is it my of on or should that the this to vs versus was what when where which who why with would you your'.split(' '));
  const words=s=>(s.toLowerCase().match(/[\p{L}\p{N}]+/gu)||[]).filter(w=>!stop.has(w))
    .map(w=>w.length>4?w.replace(/(ings?|ed|es|s)$/,''):w);
  const volumes={'':'book','reader/':'reader','papers/':'papers'};
  const cache=new WeakMap();
  async function open(prefix,get){
    if(!Object.hasOwn(volumes,prefix))throw Error('Unknown volume');
    const file=await get('words-'+volumes[prefix]+'.json');
    if(!cache.has(file))cache.set(file,(async()=>{
      const bytes=Uint8Array.from(atob(file.compressed),x=>x.charCodeAt(0));
      const stream=new Response(bytes).body.pipeThrough(new DecompressionStream('gzip'));
      return new Response(stream).json();
    })());
    return cache.get(file);
  }
  const indexes=new WeakMap();
  function index(rows){
    if(indexes.has(rows))return indexes.get(rows);
    const postings=new Map(),lengths=[];
    let total=0;
    for(const [i,[,title,h,text]] of rows.entries()){
      const freq=new Map();
      let length=0;
      for(const [s,w] of [[text,1],[title,3],[h,3]])for(const t of words(s)){
        length+=w;freq.set(t,(freq.get(t)||0)+w);
      }
      lengths.push(length);total+=length;
      for(const [term,f] of freq){
        if(!postings.has(term))postings.set(term,[]);
        postings.get(term).push(i,f);
      }
    }
    const entry={postings,lengths,total,rows};
    indexes.set(rows,entry);return entry;
  }
  async function ranked(q,get,volume='all'){
    const exact=volume==='all'?await addresses(q,get):[];
    if(exact.length||(!/\s/.test(q)&&/^(?:[\w-]+[:#.]|[\w-]+-\d{5,}$|ext_)/i.test(q)))
      return {rows:exact,why:'Exact address'};
    const quoted=Array.from(q.matchAll(/["“]([^"”]+)["”]/g),m=>m[1].toLowerCase());
    const terms=[...new Set(words(q))];
    if(!terms.length&&!quoted.length)quoted.push(q.toLowerCase());
    const sources=volume==='all'?Object.keys(volumes):[volume];
    const books=await Promise.all(sources.map(async p=>index(await open(p,get))));
    const n=books.reduce((s,b)=>s+b.rows.length,0),avg=books.reduce((s,b)=>s+b.total,0)/n;
    const winners=new Map();
    for(const [j,{rows,postings,lengths}] of books.entries()){
      const scores=new Float64Array(rows.length);
      for(const t of terms){
        const p=postings.get(t);
        if(!p)continue;
        const df=books.reduce((s,b)=>s+(b.postings.get(t)?.length||0)/2,0);
        const idf=Math.log(1+(n-df+.5)/(df+.5));
        for(let k=0;k<p.length;k+=2){
          const i=p[k],f=p[k+1];
          scores[i]+=idf*f*2.2/(f+1.2*(.25+.75*lengths[i]/avg));
        }
      }
      for(let i=0;i<rows.length;i++){
        if(!scores[i]&&!quoted.length)continue;
        const [url,title,h,text]=rows[i],page=url.split('#')[0];
        if(quoted.length&&!quoted.every(s=>[title,h,text].some(v=>v.toLowerCase().includes(s))))continue;
        const weight=/^\/(?:reader\/)?(?:chapters|training|inference)\//.test(page)?1:
          /^\/papers\//.test(page)?.82:.58;
        const score=(scores[i]+quoted.length)*weight;
        if((winners.get(page)?.score||0)>=score)continue;
        winners.set(page,{score,id:'text:'+volumes[sources[j]]+':'+i,url,title,h,text});
      }
    }
    const rows=[...winners.values()].sort((a,b)=>b.score-a.score).map(({id,title,h,url,text})=>{
      const pos=quoted.length?text.toLowerCase().indexOf(quoted[0]):
        text.search(terms.length?new RegExp('\\b(?:'+terms.join('|')+')','iu'):/^/);
      const start=Math.max(0,pos-53);
      return [id,[...new Set([title,h].filter(Boolean))].join(' · '),url,'Text',
        (start?'…':'')+text.slice(start,start+179)+(start+179<text.length?'…':'')];
    });
    return {rows,why:quoted.length?'Quoted phrase':'Ranked by matching words'};
  }
  async function passage(id,get){
    const [,part,num]=/^text:(book|reader|papers):(\d+)$/.exec(id)||[];
    if(!part)throw Error('Invalid arguments');
    const prefix=Object.keys(volumes).find(k=>volumes[k]===part);
    const row=(await open(prefix,get))[Number(num)];
    if(!row)throw Error('Invalid arguments');
    const [url,title,section,text]=row;
    return {id,url,title,section,text:text.slice(0,6000),truncated:text.length>6000};
  }
  return {ranked,passage};
})();
