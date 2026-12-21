"""Fresh spot checks of the other thread's final book, from repository root or audit directory."""
import os,json,itertools,sys,subprocess,tempfile,collections,copy
from pathlib import Path
R=Path.cwd();T,P=map(Path,sys.argv[1:])
sys.path[:0]=[str(R/'experiments/last_shift'),str(R/'experiments/builder_transfer'),str(T/'architecture')]
import notice_game as g, notice_fit as f,notice_check as ck,paid_question as q,edit_lab as e,compare as a
load=lambda p:json.loads(p.read_bytes())
def reject(title,act):
 try:act()
 except (ValueError,AssertionError) as exc:print('rejected',title,str(exc)[:100]);return
 raise AssertionError(title)
data=load(T/'architecture/layers.json');m=a.catalog(data)
print('text KV heads',[(id,m[id]['kv_heads'])for id in ['google/gemma-4-12B-it','google/gemma-4-31B-it']])
assert not 'Both declare eight local KV heads' in (T/'architecture/index.html').read_text()
for r in data['models']:
 assert len(r['pattern'])==r['blocks']
z=0
for pair in itertools.combinations(m,2):
 for retention in ('bounded','full'):
  x=a.compare(data,list(pair),8192,retention)
  a.verify(data,x);z+=1
print('Identity replays (shared implementation)',z)
for n in [8,64]:
 record=a.compare(data,['ByteDance/Ouro-2.6B','tomg-group-umd/huginn-0125'],4097,'bounded',{'tomg-group-umd/huginn-0125':n})
 d=record['rows'][1]['depth'];assert d['expected_applications']==132 and d['selected_applications']==2+4*n+2
 print('Huginn',record['tokens'],d['selected_applications'],d['expected_applications'])
 record['rows'][1]['depth']['selected_applications']+=1
 reject('changed selected depth',lambda:a.verify(data,record))
pair=a.compare(data,['google/gemma-3-12b-pt','google/gemma-4-12B-it'])
print('12B field differences',list(pair['difference'])[:26])
with tempfile.TemporaryDirectory() as d:
 d=Path(d);cli=[sys.executable,'-ISB',str(R/'experiments/last_shift/notice_game.py')]
 subprocess.run(cli+['--world','132','--order','reverse','--save',str(d/'e')],capture_output=True,check=True)
 for w,o,expected in [('132','reverse',0),('122','reverse',2),('132','newest',2),('122','newest',2)]:
  z=subprocess.run(cli+['--verify',str(d/'e'),'--world',w,'--order',o],capture_output=True)
  print('assigned check',w,o,z.returncode);assert z.returncode==expected
 for wrong in ('mode','lineage'):
  v=f.fit()
  if wrong=='mode':v['mode']='passive'
  else:v['paid'][1]=v['paid'][0]
  v.pop('checksum');v['checksum']=f.checksum(v);p=d/'model';p.write_text(json.dumps(v))
  reject('resealed '+wrong,lambda:f.load(p))
r=P/'trials'
for p in sorted(r.glob('*-*-*-fitted.json')):
 v=load(p);u=load(p.with_name(p.name.replace('fitted','changed')))
 for x,w,c in [(v,'122',16),(u,'132',20)]:
  ck.verify(x,expected={'world':w,'order':'custom'})
  assert x['run']['spent']==c and x['run']['delivered']==4
 assert v['strategy']==u['strategy']
assert len(list(r.glob('*-*-*-fitted.json')))>0
print('saved strategy pairs',len(list(r.glob('*-*-*-fitted.json'))))
count=0
for p in r.glob('*.json'):
 x=load(p)
 if type(x)==dict and x.get('formula')=='architecture/2':a.verify(data,x);count+=1
print('verified saved comparisons',count)
restart=load(r/'restart.json')
x=f.recover([e['action'] for e in restart],f.fit())
assert x[-1]['correction'] and x[-1]['correction']==restart[-1]['correction']
print('recomputed correction',x[-1]['correction'])
diff=choice=n=trials=0
for order in itertools.permutations('ABCD'):
 for plan in itertools.product('NS',repeat=4):
  one=q.experiment(''.join(order),''.join(plan));n+=1
  choices=[];hist=[]
  for event,targets in zip(one['runs'],['NSSS','N---'],strict=True):
   seen={'N':[],'S':[]};obs=[]
   for j,(slot,b,actual) in enumerate(zip(order,plan,event['history'],strict=True)):
    hit=int(targets['ABCD'.index(slot)]==b);seen[b].append(hit);obs.append(hit)
    scores=[(1+sum(seen[k]))/(2+len(seen[k]))for k in 'NS']
    assert actual['observed']==([hit,None]if b=='N'else [None,hit]) and actual['spent']==2*(j+1) and actual['after']==scores
   hist.append(obs);choice0='S'if scores[1]>scores[0] else'N';choices.append(choice0)
   assert event['history'][-1]['choice']==choice0
   for trial in event['trials']:
    first=trial['first'];target={'Elm':'S','Larch':'N','Ash':'-'}[trial['case'].split('/')[0]]
    if trial['method']=='smoothed':assert first==choice0
    expected='required hold' if target=='-' else 'deliver' if first==target or trial['limit']==2 else 'miss'
    assert trial['decision']==expected and trial['spent']==4+2*(trial['limit']==2 and first!=target)
    trials+=1
  diff+=hist[0]!=hist[1];choice+=choices[0]!=choices[1]
assert n==384 and trials==36864
assert len(log_rows:=e.lift_run()['rows'])==54
print('plans; histories differ; actions differ; trial costs and decisions',n,diff,choice,trials)
log=e.lift_run();plan=load(r/'plan.json');attempt=load(r/'slow.json')
def disabled(*args,**kwargs):raise AssertionError('producer called')
e.lift_grade=disabled
print('without producer grader',e.lift_recount(log),e.verify_attempt(attempt,plan))
log['rows'][0]['passes']=77
reject('77 passes',lambda:e.lift_recount(log))
reject('plan renamed',lambda:e.verify_attempt(attempt,dict(plan,arm='custom:new')))

