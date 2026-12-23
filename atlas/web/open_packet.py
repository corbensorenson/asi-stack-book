"""Open public context with an independently trusted release manifest. Python 3.9+."""
import hashlib,json,sys,unicodedata
from pathlib import Path

def require(value):
    if not value:raise ValueError('Wrong record, changed edition or incomplete evidence')

def resolve(root,pin,packet,expected=None):
    digest=lambda b:hashlib.sha256(b).hexdigest()
    raw=(root/'explore/manifest.json').read_bytes()
    require(digest(raw)==pin)
    manifest=json.loads(raw)
    def read(path):
        h,n,*_=manifest['files'][path]
        content=(root/path).read_bytes()
        require(len(content)==n and digest(content)==h)
        return json.loads(content)
    identifier=packet['id']
    require(expected is None or expected==identifier)
    release=manifest['release']
    require(packet['schema']=='investigation/1' and packet['revision']==release['source_commit'] and packet['release']==release['frontend'])
    op=packet['follow']
    require(op['arguments']==dict(id=identifier,revision=packet['revision']))
    result=dict(id=identifier,source=packet['source'],release=packet['release'],revision=packet['revision'])
    if 'passage' in packet:
        require(op['name']=='passage')
        volume,key=identifier.split('#')
        v=next(x for x in read('agent/sections.json')['volumes'] if x['id']==volume)
        s=next(x for x in v['sections'] if x['anchor']==key)
        file=s['file']
        section=read(file)
        ref=read('explore/citations/'+volume+'.json')['records'][key]
        require(ref==packet['passage'] and ref['id']==identifier and ref['packet']==file and ref['packet_sha256']==manifest['files'][file][0])
        require(packet['source']=='/'+v['path']+'#'+key and section['url'].endswith(packet['source']))
        require(ref['title']==section['heading'] and ref['evidence']==packet['scope'] and ref['follow']==op)
        def normalize(x):
            if isinstance(x,str):return unicodedata.normalize('NFC',x.replace('\r\n','\n').replace('\r','\n'))
            if isinstance(x,list):return [normalize(t) for t in x]
            if isinstance(x,dict):return {k:normalize(t) for k,t in x.items()}
            return x
        fields=[section[k] for k in ['heading','heading_path','text','tables','links','footnotes']]
        canonical=json.dumps(['section/1',*normalize(fields)],sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
        require(digest(canonical)==ref['section'])
        result.update(schema='passage-reply/1',section=ref['section'],heading=s['heading'],uses=ref['uses'],complete=file)
    else:
        if identifier.startswith('source:'):
            require(op['name']=='passage')
            item=next(r for r in read('explore/sources.json')['records'] if 'source:'+r['id']==identifier)
            card=dict(source=item['path'],limit=item['status'],finding=item['credit'],next='Inspect the original source and its assignments.')
        else:
            require(op['name']=='inspect_claim')
            card=next(r for name in ['frontier','reviews'] for r in read('explore/'+name+'.json')['records'] if r['id']==identifier and r.get('finding'))
        require(card['source']==packet['source'] and card['limit']==packet['scope'])
        result.update(schema='study-reply/1',scope=card['limit'],finding=card['finding'],next=card['next'])
    if 'scenario' in packet:
        import subprocess,tempfile
        read('architecture/layers.json')
        code=root/'architecture/compare.py'
        require(digest(code.read_bytes())==manifest['files']['architecture/compare.py'][0])
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'scenario.json'
            path.write_text(json.dumps(packet['scenario']))
            subprocess.run([sys.executable,'-ISB',code,'--verify',path],stdout=subprocess.DEVNULL,check=True)
        result['comparison']='Verified with the supplied architecture calculator'
    return result

if __name__=='__main__':
    try:print(json.dumps(resolve(Path(sys.argv[1]),sys.argv[2],json.loads(Path(sys.argv[3]).read_bytes()),*sys.argv[4:])))
    except Exception as err:
        print(json.dumps(dict(error=type(err).__name__,next='Check the public ID and trusted manifest. Recover the original release or use its complete section packet.')),file=sys.stderr)
        sys.exit(1)
