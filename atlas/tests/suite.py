"""Bind individual local operations to the acceptance matrix. No hosted requests or publishing."""
import sys,json,os,re,shutil,threading,contextlib,functools,http.server,concurrent.futures,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import receipts as rec

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
@contextlib.contextmanager
def serve(root):
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:yield 'http://127.0.0.1:%s/'%server.server_port
    finally:server.shutdown();server.server_close()

candidate,twin,old,bundle,packet,out=map(lambda s:Path(s).resolve(),sys.argv[1:7])
out.mkdir(exist_ok=True);cap=out/'captures';cap.mkdir(exist_ok=True)
spec=rec.read(rec.HERE/'tests/plan.json')
ids=spec['expected']
site=candidate/'site';inputs=packet/'inputs';tests='atlas/tests/'
if (out/'candidate.json').exists():assert rec.identity(out)==rec.identity(candidate)
shutil.copy(candidate/'candidate.json',out)
card=rec.read(out/'candidate.json');manifest=card['manifest']
assert rec.digest(site/'explore/manifest.json')==manifest
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==card['adapter']
selected=set(sys.argv[7:]) or set(ids)
assert selected<=set(ids)
subprocess.run([sys.executable,'-ISB',site/'architecture/compare.py','google/gemma-3-12b-pt','google/gemma-4-12B-it','--tokens','8192','--retention','bounded','--save',cap/'bounded.json'],check=True,stdout=subprocess.DEVNULL)

def probe(key,cmd,measure,artifacts=(),scope='local'):
    if key not in selected:return
    def parse(log):
        values=measure(log)
        assert len(ids[key])==len(values),key
        return {k:dict(expected=w,actual=v,n=n) for k,(w,v,n) in zip(ids[key],values)}
    try:
        rec.execute(out,key,list(map(str,cmd)),ids[key],parse,artifacts,scope)
        print('Checked',key,flush=True)
    except Exception as exc:
        failures.append(key)
        print('FAILED',key,str(exc)[:180],flush=True)

def lines(*pairs):
    return lambda log:[(expected,log.count(label),n) for label,expected,n in pairs]
py=[sys.executable,'-B']
def js(k,*args):return ['node',tests+k+'.cjs',*args]
browser='browser automation';shared='shared logic';math='independent arithmetic'
failures=[]
def main(base,v4,overlay):
    def head():
        probe('grid',['node','scripts/validate_live_human_view_browser.js','--strict','--all-chapters','--all-viewports','--site',site,'--report',out/'grid-raw.json'],
            lambda s:[('pass',g['status'],234),(234,len(g['validated_pages'])+len(g['validated_reader_pages']),234),(6,len(g['edition_control_accessibility']),6)] if (g:=rec.read(out/'grid-raw.json')) else [],[out/'grid-raw.json'],browser)
    def desk():
        probe('pairs',py+[tests+'oracle.py',site,packet/'dimensions.json'],lambda s:[(2756,x['counts']['pairs by policy'],2756),(53,x['stored_profiles'],53),([36,132],x['huginn'],1),([[832,448],[3072,2688]],x['gemma'],4)] if (x:=json.loads(s)) else [],scope=math)
        probe('classes',py+[tests+'classes.py',site,inputs],lines(('384 336 336 36864',1,36864),('without producer grader 54 6',1,60),('saved strategy pairs 8',1,8),('rejected resealed',2,2)),scope=math)
        probe('kits',py+[tests+'kits.py',site],lines(('Rejected changed file',9,9),('Changed lesson receipt rejected',1,1),('Executed [',11,11)))
        probe('offline',py+[tests+'negative.py',site,base,candidate/'objects'],lines(('isolated ',4,4),('Rejected raw case digest',1,1),('downloaded LS-07 and reader kit OK',1,2)))
        probe('examples',['node','tests/check_architecture.cjs',site],lines(('interactive and exchange OK',3,3),('static and print OK',3,3)),scope=browser)
        probe('office',['node','tests/check_notice_budget.cjs',site/'appendices/research-experiment-templates.html'],lines(('Notice budget passed',6,6)),scope=browser)
    def edition():
        probe('build',py+[tests+'edition_check.py',candidate,twin,old,inputs],
            lambda s:[(manifest,x['manifest'],2),(14890,x['old'],14890),(2,len(x['mappings']),2),(rec.read(rec.HERE/'change.json')['counts'],x['counts'],len(x['counts']))] if (x:=json.loads(s)) else [])
        probe('links',py+['atlas/check.py',site,bundle/'site',inputs/'parity',out/'routes'],
            lambda s:[([],x['errors'],x['target_count']),(10,x['folds'],10),(manifest,x['manifest'],x['paths']),(29,x['types']['.zip'],29)] if (x:=rec.read(out/'routes/inventory.json')) else [],[out/'routes/inventory.json'])
        probe('privacy',py+[tests+'preflight.py',site],lambda s:[(len(rec.read(candidate/'objects/edition.json')['files'])-1,int(s.split()[0]),int(s.split()[0]))])
        probe('restore',py+[tests+'restore.py',candidate,old,bundle],lines(('Rejected ',12,12),('history states 5',1,5),('6 refusals',1,6),('Missing required pin rejected',1,1)))
        probe('worker',['node',tests+'worker.mjs',candidate/'stage/dist/server/index.js',candidate/'objects'],lambda s:[
            (len(rec.read(site/'explore/manifest.json')['files'])+1,int(re.search(r'(\d+) full Worker',s)[1]),len(rec.read(site/'explore/manifest.json')['files'])+1),
            (1,s.count('7 read-only operations'),7),(1,s.count('named downloads and all original HTML'),1)])
        probe('withhold',py+[tests+'withhold.py'],lines(('withheld ',10,10)))
        probe('regressions',py+[tests+'baseline.py',packet/'before'],lines(('v4 failures reproduced',1,3),('failure-modes',2,1)),scope='local')
    def actual():
        probe('storage',js('persistence',base,cap),lambda s:[(25,len(x),25),([], [r['name']for r in x if r['want']!=r['got']],len(x))] if (x:=rec.read(cap/'persistence.json')) else [],[cap/k for k in ('persistence.json','limit.png','recovery.png')],browser)
        for engine in ['chromium','firefox','webkit']:
            probe(engine,['env','ENGINE='+engine,*js('journey',base,cap,site)],lines(('panel 32 []',1,32),('blocked 0 errors []',1,1)),[cap/(engine+'-'+n) for n in ['home.png','compare.png','question.png','read.png','questions.json','gemma.json','loop.json']],browser)
        probe('reader',js('reader',base,cap,site),lines(('issues []',1,12),('layout tablet',1,1)),[cap/n for n in ['forked.json','phone.png','tablet.png','reader-print.pdf']],browser)
        probe('routes',js('routes',base,site),lines(('89 crosswalks in both directions',1,89),('26 Reader units',1,26),('Rejected seven invalid',1,7)),scope=browser)
        probe('continuity',js('continuity',v4,base,cap),lines(('Verified original citations 4 additions 2 fork and restore OK',1,6)),[cap/'cross-edition.png',cap/'earlier-marks.json'],browser)
        probe('rollback',js('rollback',old,site,cap),lambda s:[([manifest,card['previous'],manifest],d['transitions'],3),(2,d['retained'],2),(0,d['installations'],1)] if (d:=json.loads(s)) else [],[cap/'restored.png'],browser)
        probe('sources',js('sources',base,site,cap),lambda s:[(701,x['registered'],701),(1574,x['total'],1574),(6,len(x['unmapped']),6),(6,x['pages'],6),(3,x['bibtex'],3)] if (x:=json.loads(s)) else [],[cap/'shaw.png'],browser)
        probe('collections',js('collections',base,site),lines(('papers 68',1,68),('bibliographies 90',1,90),('courses 22',1,22),('appendices 14',1,14),('Network interruption and successful retry',1,1)),scope=browser)
    def addresses():
        for k,url,folder,count,headings in [('v4',overlay,temp,13562,4152),('current',base,site,13565,4154)]:
            target=out/(k+'-raw.json')
            probe(k,js('resolve',url,folder,target),lambda s:[(count,d['followed'],count),([],d['failures'],count),(headings,d['bookIds'],headings),(4252,d['counts']['Claim'],4252)] if (d:=rec.read(target)) else [],[target],browser)
        probe('file',py+[tests+'directory.py',site],lines(('13565 file lookups and continuations, errors 0',1,13565),('701 source records, 5 Shaw routes',1,701)))
        probe('tools',js('agents',site),lambda s:[(7,len(d['operations']),7),(9,len(d['errors']),9),(22,d['frontier'],22)] if (d:=json.loads(s)) else [],scope=shared)
        probe('arguments',py+[tests+'arguments.py',site],lines(('Checked 16 studies',1,16),('89 claims',1,89),('3 unresolved forecasts',1,3)))
    def ux():
        for engine in ['chromium','firefox','webkit']:
            file=cap/(engine+'-use.json')
            probe(engine+'-use',js('use',base,cap,engine),
                lambda s:[(112,len(d['results']),112),([],d['bad'],112),([],d['errors'],112),(22,len(d['interactions']),22),(6 if engine=='chromium' else 0,len(d['prints']),1)] if (d:=rec.read(file)) else [],
                [file]+([cap/('print-'+k+'.pdf') for k in ['first-lesson','paths','gemma','frontier','notebook','architecture']]+[cap/('view-'+str(i)+'.png')for i in (0,1,2,5,7,12)] if engine=='chromium' else []),browser)
    def panel():
        for mode,url,folder in [('old',v4,old),('new',base,site)]:
            f=out/(mode+'-panel.json')
            def numbers(s):
                d=rec.read(f);x=d['stats']
                if mode=='old':return [(149,len(d['rows']),149),(3,len(x),3)]
                return [(149,len(d['rows']),149),(3,len(x),3)]+[(True,c['counts']['answerable'][0]>=51 and c['counts']['limit'][0]>=18 and c['percentiles'][k]['bytes'][1]<=256000,90) for k,c in x.items()]
            probe(mode+'panel',js('discovery',url,folder,f,mode),numbers,[f],'developmental')
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda fn:fn(),[head,edition,actual,addresses,desk,ux]))
    panel()

import tempfile
with tempfile.TemporaryDirectory() as d:
    temp=Path(d)/'v4'
    if 'v4' in selected:subprocess.run([*py,tests+'overlay.py',old,temp],check=True)
    with serve(site) as base,serve(old) as v4,serve(temp) as overlay:main(base,v4,overlay)
print('Failures',failures)
if not failures and selected==set(ids):rec.summarize(out,rec.HERE/'tests/plan.json')
sys.exit(bool(failures))
