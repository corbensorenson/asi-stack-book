"""Non-deploying edition builder. Never opens a registered Site or a mutable latest URL."""
import argparse, hashlib, json, os, platform, shutil, subprocess, sys, time, tempfile
from pathlib import Path
import assemble, edge, edition
from assemble import read, save, require, sha, files, HERE
from edition import ROOT


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()


def identity(path):
    return hashlib.file_digest(path.open('rb'),'sha256').hexdigest()


def inspect(folder,expected):
    receipt=read(folder/'candidate.json')
    require(identity(folder/'candidate.json')==expected,'Descriptor changed')
    require(receipt['eligible_for_deployment'] is False and receipt['audience']=='local','Audience drift')
    store=folder/'objects'
    for key in receipt['objects']:
        require(identity(store/key)==key, key)
    require(identity(folder/'stage/dist/server/index.js')==receipt['worker'],'Worker changed')
    require(identity(store/'edition.json')==receipt['directory'],'Directory changed')
    require(identity(folder/'site/explore/manifest.json')==receipt['manifest'],'Manifest changed')
    index=read(folder/'site/explore/manifest.json')
    paths={p for p,_ in files(folder/'site')}
    require(paths==set(index['files'])|{'explore/manifest.json'},'Unexpected material')
    for p,(h,n,*_) in index['files'].items():
        f=folder/'site'/p
        require(f.stat().st_size==n and identity(f)==h,p)
    return receipt


def adapter_snapshot(revision):
    require(git('rev-parse','HEAD')==revision and not git('status','--porcelain'),'Uncommitted or stale adapter')
    return {p:identity(f) for p,f in files(HERE) if '__pycache__' not in p and not p.endswith('.pyc')}


def confirm_inputs(revision,inputs):
    require(adapter_snapshot(revision)==inputs,'Adapter inputs changed during the build')


def build(a):
    require(not a.out.exists(),'Select a new candidate directory')
    require(not sys.flags.optimize,'Assertions required')
    inputs=adapter_snapshot(a.adapter)
    require(git('merge-base',a.book,a.adapter)==a.book,'Book is not an ancestor')
    meta=a.bundle/'tested-site-bundle.json'
    require(identity(meta)==a.pin,'Book manifest digest mismatch')
    manifest=read(meta)
    require(manifest['source_commit']==a.book and not manifest['assembly']['allow_local'],'Wrong book or diagnostic render')
    subprocess.run([sys.executable,'-B','scripts/validate_tested_site_bundle.py','--bundle',str(a.bundle),'--expected-commit',a.book],cwd=ROOT,check=True)
    src=a.bundle/'site'
    counts=edition.inventory(src,a.history,a.book)
    require(not git('diff','--name-only',a.book,a.adapter,'--','assets/architecture','papers/paper_library.json','docs/builder_curriculum/chapters.csv','sources/source_inventory.json','book_structure.json'),'Editorial inputs must match the book')
    require(a.baseline and identity(a.baseline/'explore/manifest.json')==read(HERE/'change.json')['v6'],'Missing trusted v6')
    preview=getattr(a,'preview',None)
    require(preview and identity(preview/'explore/manifest.json')==read(HERE/'change.json')['preview'],'Missing trusted preview')
    last=a.v11
    require(last and identity(last/'explore/manifest.json')==read(HERE/'change.json')['v11'],'Missing trusted v11')
    prior=getattr(a,'v9',None)
    require(prior and identity(prior/'explore/manifest.json')==read(HERE/'change.json')['v9'],'Missing trusted v9')
    import history
    compatible=[]
    for key in ('v13','v15','v17','v19','v21','v23','v25','v27'):
        successor=getattr(a,key)
        require(successor,'Missing trusted '+key)
        compatible.append(history.equivalent_frontend(last,successor,key,compatible))
    require(a.v29 and identity(a.v29/'explore/manifest.json')==read(HERE/'change.json')['v29'],'Missing trusted v29')
    require(a.v31 and identity(a.v31/'explore/manifest.json')==read(HERE/'change.json')['v31'],'Missing trusted v31')
    assemble.BOOK=a.book
    site=a.out/'site'
    assemble.build(src,site,manifest,history=a.history,baseline=a.baseline,preview=preview,prior=prior,last=last,compatible=compatible,v29=a.v29,v31=a.v31,reading=a.reading)
    store=a.out/'objects';store.mkdir()
    directory=edge.blocks(site,store)
    stage=a.out/'stage';(stage/'.openai').mkdir(parents=True)
    save(stage/'.openai/hosting.json',{})
    edge.worker(store,stage,store,False)
    descriptor=dict(schema='atlas-local/1',book=a.book,adapter=a.adapter,book_pin=a.pin,source_tree=manifest['site']['tree_sha256'],
       baseline=identity(a.baseline/'explore/manifest.json'),previous=identity(a.history/'explore/manifest.json'),clean=True,counts=counts,frontend=read(site/'explore/release.json')['frontend'],
       inputs=inputs,v31=identity(a.v31/'explore/manifest.json'),v29=identity(a.v29/'explore/manifest.json'),v27=identity(a.v27/'explore/manifest.json'),v25=identity(a.v25/'explore/manifest.json'),v23=identity(a.v23/'explore/manifest.json'),v21=identity(a.v21/'explore/manifest.json'),v19=identity(a.v19/'explore/manifest.json'),v17=identity(a.v17/'explore/manifest.json'),v15=identity(a.v15/'explore/manifest.json'),v13=identity(a.v13/'explore/manifest.json'),v9=identity(prior/'explore/manifest.json'),v11=identity(last/'explore/manifest.json'),preview=identity(preview/'explore/manifest.json') if preview else None,
       environment=dict(python=platform.python_version(),node=subprocess.check_output(['node','-v'],text=True).strip(),system=platform.system()),
       worker=identity(stage/'dist/server/index.js'),directory=identity(store/'edition.json'),objects=directory['blocks'],
       manifest=directory['id'],audience='local',eligible_for_deployment=False,ci=None,provenance='Local render of verified merge. No hosted release.')
    confirm_inputs(a.adapter,inputs)
    save(a.out/'candidate.json',descriptor)
    print('Verified local input. Descriptor',identity(a.out/'candidate.json'))


def restore(folder,destination,expected):
    import unpack
    require(identity(folder/'candidate.json')==expected,'Descriptor mismatch')
    d=read(folder/'candidate.json')
    require(identity(folder/'objects/edition.json')==d['directory'],'Changed object map')
    unpack.unpack(folder/'objects',destination,d['manifest'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest='mode',required=True)
    builder=sub.add_parser('build')
    builder.add_argument('--baseline',type=Path)
    builder.add_argument('--v31',type=Path,help='Previous private reading edition')
    builder.add_argument('--v29',type=Path,help='Pinned reader from the prior book revision')
    builder.add_argument('--v27',type=Path,help='Pinned reading profile with figure descriptions')
    builder.add_argument('--v25',type=Path,help='Pinned reading profile with projected source inventory')
    builder.add_argument('--v23',type=Path,help='Pinned reading profile with dark mode corrections')
    builder.add_argument('--v21',type=Path,help='Pinned reading profile with client integrity checks')
    builder.add_argument('--v19',type=Path,help='Pinned reading profile with enlarged text support')
    builder.add_argument('--v17',type=Path,help='Pinned reading profile with component notices')
    builder.add_argument('--v15',type=Path,help='Pinned reading profile after desktop accessibility fixes')
    builder.add_argument('--v13',type=Path,help='Pinned reading profile with the same book as v11')
    builder.add_argument('--v11',type=Path,help='Verified private edition for passage recovery')
    builder.add_argument('--v9',type=Path,help='Verified predecessor for passage recovery')
    builder.add_argument('--reading',action='store_true',help='Limit search to literal text, titles and identifiers')
    builder.add_argument('--preview',type=Path,help='Pinned integrated edition for preview bookmark recovery')
    for x in ('bundle','out','history','book','adapter','pin'):
        builder.add_argument('--'+x,required=True,type=Path if x in ('bundle','out','history') else str)
    for command in ['verify','restore']:
        p=sub.add_parser(command)
        p.add_argument('folder',type=Path);p.add_argument('--digest',required=True)
        if command=='restore':p.add_argument('destination',type=Path)
    a=parser.parse_args()
    if a.mode=='build':build(a)
    elif a.mode=='restore':restore(a.folder,a.destination,a.digest)
    else:print(inspect(a.folder,a.digest)['manifest'])
