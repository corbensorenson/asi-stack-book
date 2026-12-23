// Page identity and bytes are fixed at build time. User state never enters the bucket.
const hex = buf => Array.from(new Uint8Array(buf),n=>n.toString(16).padStart(2,"0")).join("");
const digest = async buf => hex(await crypto.subtle.digest("SHA-256",buf));
const key = h => 'book/'+h;
const failure = (status,error) => Response.json({error,edition:edition.id},{status,headers:{'cache-control':'no-store'}});
async function stage(request, bucket, hash) {
  if (!Object.hasOwn(pending, hash)) return failure(404,"Unknown object");
  const size=pending[hash];
  if (+request.headers.get("content-length")!==size) return failure(400,"Unexpected length");
  const body=await request.arrayBuffer();
  if (body.byteLength!==size || await digest(body)!==hash) return failure(422,"Digest mismatch");
  const old=await bucket.head(key(hash));
  if (!old) await bucket.put(key(hash),body,{sha256:hash});
  const stored=await bucket.get(key(hash));
  if (!stored || (await digest(await stored.arrayBuffer()))!==hash) return failure(502,"Readback failed");
  return Response.json({hash,size,existing:!!old});
}
async function serve(request,bucket) {
  const url=new URL(request.url);
  let path;
  try { path=decodeURIComponent(url.pathname.slice(1)); } catch { return failure(400,"Invalid path"); }
  if(path==='asi-stack-book'){url.pathname+='/';return Response.redirect(url.href,308);}
  const legacy=path.startsWith('asi-stack-book/');
  if(legacy)path=path.slice('asi-stack-book/'.length);
  // Operations are only available at their declared endpoints.
  if(legacy&&request.method==='POST')return failure(405,'Read only');
  if (path==='mcp' && request.method==='POST'){
    if(+(request.headers.get('content-length')||0)>90000)return failure(413,'Too large');
    // Bound streamed requests even when a client omits Content-Length.
    const decoder=new TextDecoder(), reader=request.body?.getReader();
    let raw='', total=0;
    while(reader){
      const {done,value}=await reader.read();
      if(done)break;
      total+=value.byteLength;
      if(total>90000){await reader.cancel();return failure(413,'Too large');}
      raw+=decoder.decode(value,{stream:true});
    }
    raw+=decoder.decode();
    let data;try{data=JSON.parse(raw)}catch{return failure(400,'JSON required')}
    if(!data||data.jsonrpc!=='2.0')return failure(400,'Invalid RPC');
    if(data.method==='notifications/initialized')return new Response(null,{status:202});
    const get=async file=>{
      const result=await serve(new Request(new URL('/'+file,url.origin)),bucket);
      if(!result.ok)throw Error();
      return new Uint8Array(await result.arrayBuffer());
    };
    return Response.json(await rpc(data,edition.book,get),{headers:{'Cache-Control':'no-store'}});
  }
  if (request.method==='POST' && path.startsWith('_stage/')) return stage(request,bucket,path.slice(7));
  if (!['GET','HEAD'].includes(request.method)) return failure(405,'Read only');
  const rawCopy=path.startsWith('_edition/');
  if(rawCopy){
    const prefix='_edition/'+edition.id+'/';
    if(!path.startsWith(prefix))return failure(409,'Edition mismatch');
    path=path.slice(prefix.length);
  }
  const alias=path.startsWith('latest/');
  if (alias) path=path.slice(7);
  if (/(?:^|\/)\.\.?($|\/)|[\\\x00-\x1f]/.test(path)) return failure(400,'Invalid route');
  if (!path || path.endsWith('/')) path+='index.html';
  const has = p=>Object.hasOwn(edition.files,p);
  if (!has(path) && has(path+'/index.html')) {
    url.pathname+='/';
    return Response.redirect(url.href,308);
  }
  if (!has(path) && has(path+'.html')) path+='.html';
  const missing=!has(path);
  if (missing && /\.[^/]+$/.test(path) && !path.endsWith('.html')) return failure(404,'Missing artifact');
  const [i,offset,length,type,hash]=edition.files[missing?'404.html':path];
  const headers={'Content-Type':type+(/^(text\/|application\/(json|javascript|xml))/.test(type)?'; charset=utf-8':''),
    'X-Robots-Tag':'noindex, nofollow','X-Content-Type-Options':'nosniff','X-Book-Revision':edition.book,'X-Atlas-Release':edition.id,
    'Cache-Control':missing?'no-store':'private, no-cache','ETag':'"'+hash+'"','Referrer-Policy':'same-origin'};
  // Only a separately projected canonical directory can opt into indexing.
  if(edition.index===true&&!missing&&!rawCopy&&!legacy&&!alias&&
     !path.startsWith('explore/archive/')&&path!=='404.html'&&type==='text/html'){
    delete headers['X-Robots-Tag'];
  }
  if(!missing&&/\.(?:zip|py)$/.test(path))headers['Content-Disposition']='attachment; filename="'+path.split('/').pop()+'"';
  if (rawCopy && !missing){
    headers['Content-Type']='application/octet-stream';
    headers['Content-Disposition']='attachment; filename="artifact"; filename*=UTF-8\'\''+encodeURIComponent(path.split('/').pop());
  }
  // Never cache a page, query, receipt, tool result or user data as immutable.
  // Only scripts and styles bound to the exact verified digest get a private TTL.
  if(!missing&&!rawCopy&&!legacy&&!alias&&/^explore\/[\w.-]+\.(?:css|js)$/.test(path)
     &&url.search==='?asset='+hash){
    headers['Cache-Control']='private, max-age=2592000, immutable';
  }
  if(type==='text/html'){
    headers['Content-Security-Policy']='__ISLAND_POLICY__';
    headers['X-DNS-Prefetch-Control']='off';
  }
  if (!missing && request.headers.get('If-None-Match')===headers.ETag) return new Response(null,{status:304,headers});
  const packed=await bucket.get(key(edition.blocks[i]),{range:{offset,length}});
  if (!packed) return failure(503,'Edition object unavailable. Retry shortly.');
  const raw=await new Response(packed.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  if (await digest(raw)!==hash) return failure(503,'Integrity check failed');
  return new Response(request.method==='HEAD'?null:raw,{status:missing?404:200,headers});
}
export default {async fetch(request,env) {
  try {return await serve(request,env.BUCKET);}
  catch {return failure(503,'Edition unavailable. Please retry.');}
}};
