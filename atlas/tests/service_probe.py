import sys,os,getpass,json,hashlib,subprocess,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import service as s
d=Path(sys.argv[1])
e=json.loads((d/'release/edition.json').read_bytes())
s.token=getpass.getpass('Private service credential: ')
out=[]
for path in ['index.html','explore/index.html','reader/first-lesson.html','architecture/index.html']:
 code,h,data=s.call('_edition/'+e['id']+'/'+path)
 out.append([path,code,h.get_content_type(),hashlib.sha256(data).hexdigest()==e['files'][path][4]])
print('Raw',out,flush=True)
checks=[]
def rpc(method,params=None):
 body={'jsonrpc':'2.0','id':1,'method':method,'params':params or {}}
 t=time.perf_counter()
 code,h,b=s.call('mcp',json.dumps(body).encode(),{'Content-Type':'application/json','Accept':'application/json, text/event-stream'})
 info=dict(method=method,operation=(params or {}).get('name'),status=code,bytes=len(b),seconds=time.perf_counter()-t)
 checks.append(info)
 if code!=200 or h.get_content_type()!='application/json':return {}
 r=json.loads(b).get('result',{});info['error']=bool(r.get('isError'));return r
print('MCP',len(rpc('tools/list').get('tools',[])),flush=True)
if checks[-1]['status']==200:
 for name,args in [('search',{'query':'Compare two Gemma 12B checkpoints'}),('passage',{'id':'unit-19#parameter-history-reader'}),('inspect_claim',{'id':'forecast-1'}),('trace_correction',{}),('compare_checkpoints',{'first':'google/gemma-3-12b-pt','second':'google/gemma-4-12B-it','tokens':8192,'retention':'bounded'}),('prepare_replay',{'id':'scifact-release-replay.zip'}),('validate_result',{'scenario':json.loads((d/'captures/chromium-loop.json').read_bytes())}),('trace_correction',{'revision':'old'})]:
  r=rpc('tools/call',{'name':name,'arguments':dict({'revision':e['book']},**args)})
  if r.get('content') and not r.get('isError'):
   record=json.loads(r['content'][0]['text']);checks[-1]['revision_ok']=record['revision']==e['book'];checks[-1]['source']=record['source']
(d/'checks/service-api.json').write_text(json.dumps(dict(raw=out,tools=checks),indent=2))
print('Checks',[(x['status'],x.get('error'))for x in checks])
