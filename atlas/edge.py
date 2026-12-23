"""Encode a complete installation into immutable, individually addressable records."""
from assemble import *
import gzip
from island import POLICY

SUFFIXES={'.html','.css','.js','.cjs','.json','.jsonl','.xml','.csv','.pdf','.qmd','.md','.txt','.bib',
          '.py','.lean','.sha256','.gz','.zip','.woff','.woff2','.png','.svg'}


def blocks(root,store):
    index=root/'explore/manifest.json'
    manifest=read(index)
    entries=manifest['files']
    paths={p for p,f in files(root) if f.name!='.DS_Store'}
    require(paths==set(entries)|{'explore/manifest.json'},'file inventory drift')
    edition=dict(id=sha(index.read_bytes()),book=manifest['release']['source_commit'],blocks=[],files={})
    block=bytearray()
    def flush():
        if block:
            h=sha(block)
            (store/h).write_bytes(block)
            edition['blocks'].append(h)
            block.clear()
    # Keep infrequently changed assets together, independent of the page builds.
    # Preserve lexical order inside each block for the recovery verifier.
    static = {'.zip','.woff','.woff2','.pdf','.png','.svg','.lean'}
    locations = {}
    phase = False
    for p in sorted(paths,key=lambda p:(Path(p).suffix in static,p)):
        if not phase and Path(p).suffix in static:
            flush()
            phase = True
        parts=Path(p).parts
        require(Path(p).suffix in SUFFIXES and all(not x.startswith('.') for x in parts)
                and parts[0] not in ('_stage','mcp','_edition','asi-stack-book'),'Unexpected route '+p)
        data=(root/p).read_bytes()
        digest=sha(data)
        if p in entries:
            require(entries[p][:2]==[digest,len(data)],p)
        if p.startswith('latest/'):
            require(entries[p][0]==entries[p[7:]][0],p)
            continue
        if not p.startswith('explore/') and p!='404.html':
            require('latest/'+p in paths,p)
        if p=='404.html' or p.startswith('explore/'):
            require(b'/Users/' not in data and b'file:///' not in data,p)
        if digest in locations:
            edition['files'][p]=[*locations[digest],media(p),digest]
            continue
        compressed=gzip.compress(data,compresslevel=6,mtime=0)
        if len(block)+len(compressed)>3_500_000:flush()
        locations[digest]=[len(edition['blocks']),len(block),len(compressed)]
        edition['files'][p]=[*locations[digest],media(p),digest]
        block.extend(compressed)
    flush()
    save(store/'edition.json',edition)
    print(edition['id'],len(edition['blocks']),sum((store/k).stat().st_size for k in edition['blocks']))
    if (root/'explore/tools.js').exists():shutil.copyfile(root/'explore/tools.js',store/'tools.js')
    return edition

def worker(store,stage,current,prepare):
    edition=read(current/'edition.json')
    pending={k:(store/k).stat().st_size for k in read(store/'edition.json')['blocks']} if prepare else {}
    hosting=stage/'.openai/hosting.json'
    conf=read(hosting)
    conf.pop('static',None)
    conf['r2']='BUCKET'
    enable=(current/'tools.js').exists()
    if enable:conf['capabilities']=['mcp']
    # Packaging a local recovery stays available after the hosting review date.
    if prepare or conf.get('project_id'):
        import hosting as limits
        limits.check_staging(conf)
    save(hosting,conf)
    server=stage/'dist/server'
    server.mkdir(parents=True,exist_ok=True)
    save(stage/'dist/.openai/hosting.json',conf)
    (stage/'.gitignore').write_text('.DS_Store\n')
    (server/'index.js').write_bytes(b'const edition='+encode(edition)+b';\nconst pending='+encode(pending)+b';\n'+(b'const callTool=(()=>{'+(current/'tools.js').read_bytes()+b'\nreturn rpc;})();\n' if enable else b'')+(HERE/'edge/worker.js').read_bytes().replace(b"'__ISLAND_POLICY__'",encode(POLICY)).replace(b'await rpc(data,',b'await callTool(data,'))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('store',type=Path)
    parser.add_argument('stage',type=Path)
    parser.add_argument('--assemble',type=Path)
    parser.add_argument('--previous',type=Path)
    parser.add_argument('--prepare',action='store_true')
    a=parser.parse_args()
    if a.assemble:
        a.store.mkdir()
        blocks(a.assemble,a.store)
    worker(a.store,a.stage,a.previous or a.store,a.prepare)
