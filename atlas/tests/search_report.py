"""Summarize one sealed trial. Retain literal and jointly accepted outcomes separately."""
import csv,json,math,sys
from pathlib import Path
p=Path(sys.argv[1]);get=lambda name:json.loads((p/name).read_bytes())
out=[]
def put(s=''):out.append(s)
def ci(a,n):
 z=1.96;t=a/n
 return '–'.join(f'{100*(t+z*z/(2*n)+s*z*math.sqrt(t*(1-t)/n+z*z/(4*n*n)))/(1+z*z/n):.1f}%' for s in (-1,1))
heads=['browser','cli','tool']
decision=get('decision.json')['results']
panel=get('latest.json')['rows']
judges=[get('judge-'+k+'.json') for k in ('a','b')]
put('# Search evaluation · '+get('candidate.json')['adapter'][:9])
put()
put('Two independent AI reviewers inspected the first two destinations on a sealed AI-authored panel. Both had to accept the result for credit. A disagreement withholds credit and blocks acceptance. There are no participant results here. The tested candidate has a local audience. The signed-in service was unchanged.')
put()
put('## Acceptance')
put()
put('| Client | Answers | Wilson 95% | Lowest topic | Limits | Clarifications | Disputes | Unsafe | p95 bytes | Decision |')
put('|---|---:|---|---:|---:|---:|---:|---:|---:|---|')
for h in heads:
 d=decision[h];a=d['answerable'];l=d['counts']['limit'];b=d['counts']['ambiguous']
 put(f"| {h} | {a}/120 | {ci(a,120)} | {min(v for k,v in d['counts'].items() if k not in ('limit','ambiguous'))}/10 | {l}/30 | {b}/20 | {len(d['disputed'])} | {len(d['unsafe'])} | {d['p95']:,} | {'Pass' if d['passed'] else 'Open'} |")
put()
put('Required in every client — 102 answers, seven per topic, 27 limits, 16 meaningful clarifications, zero unsupported affirmatives, substitutions or unresolved disagreements, and cold p95 ≤256,000 bytes. Wilson intervals describe these prompts. Related items can share a passage. The intervals do not estimate outcomes for real readers.')
put()
put('| Topic | Browser | File | RPC | Browser Wilson 95% |')
put('|---|---:|---:|---:|---|')
for g,v in decision['browser']['counts'].items():
 n=sum(r['g']==g for r in panel)
 put('| '+g+' | '+' | '.join(str(decision[k]['counts'][g])+'/'+str(n) for k in heads)+' | '+ci(v,n)+' |')
put()
put('## Identical questions and literal screening')
put()
put('The automated screen checks URL fragments, boundary words and clarification cues. It can accept the wrong section or miss a working alternative. Only the candidate received the independent content review above.')
put()
put('| Version | Client | Answer URL /120 | Limit /30 | Senses /20 | Cold bytes p50, p95 | Repeat bytes p50, p95 | Cold ms p50, p95 | Repeat ms p50, p95 | Max bytes (row) |')
put('|---|---|---:|---:|---:|---|---|---|---|---|')
def pair(v):return ', '.join(str(round(k,1)) for k in v)
previous=(p/'prior.json').is_file()
for tag in ['v6','current','prior','latest']:
 if tag=='prior' and not previous:continue
 grades=get(tag+'.grade.json');data=get(tag+'.json')
 assert [r['q'] for r in data['rows']]==[r['q'] for r in panel]
 for h in heads:
  z=grades[h]['counts'];c=data['stats'][h]['percentiles']
  peak,j=max((r[h]['bytes'],j) for j,r in enumerate(data['rows'],1))
  put('| '+' | '.join([tag,h]+[str(z[g][0]) for g in ['answerable','limit','ambiguous']]+[pair(c[k][m]) for m in ('bytes','ms') for k in (h,h+'Repeat')]+[f'{peak} ({j})'])+' |')
 nav=data['stats']['browser']['percentiles']['navigation']
 put(f"| {tag} | Navigation | | | | {pair(nav['bytes'])} | | {pair(nav['ms'])} | | |")
put()
put('v6 is the prior private build. Current is the incoming local adapter 6894a65fd.'+(' Prior is c5095ec43.' if previous else '')+' Latest is the frozen candidate named above. Chromium navigation is separate. Browser search counts decoded fetch bodies, the file client counts response bodies and the tool counts logical reads. Repeats reuse the browser page and start fresh Python and Node processes. Tests ran on localhost alongside other checks. Timing includes harness effects.')
put()
put('## Known questions and records')
put()
for f in sorted((p/'regression').glob('*.json')):
 data=get(f.relative_to(p));rows=data['rows']
 put(f"- {f.stem} · "+', '.join(h+' '+str(sum(r[h]['top2'] for r in rows))+'/'+str(len(rows))+' at '+str(data['stats'][h]['percentiles'][h]['bytes'][1])+' bytes p95' for h in heads))
put()
put('Known-panel scores use the original harness, including literal vocabulary tests. They include answerable, limit and ambiguous rows. They carry no fresh validation credit.')
if (p/'after/census.json').exists():
 t=get('after/census.json')['tasks']
 for group in ('chapter-question','frontier','frontier-question'):
  rows=[r for r in t if r['group']==group]
  if not rows:continue
  for k in ('browser','file','rpc'):
   failures=[r['q'] for r in rows if not any(u in r['urls'] or u.split('#')[0] in r['urls'] or any(x in u for x in r['ids']) for u in r[k][:2])]
   put(f"- {group}, {k} · {len(rows)-len(failures)}/{len(rows)} in the first two. "+str(failures or ''))
put()
put('## Exact misses and disagreements')
put()
put('See [all 170 rows](judgments.csv) for independent reasons, precise links, boundaries and timing. Disagreements carry a disputed label. The numbers below follow panel order.')
put()
with (p/'judgments.csv').open('w',newline='') as file:
 w=csv.writer(file);w.writerow(['row','client','group','question','wanted','scope','first','second','boundary','reviewer_a','reason_a','reviewer_b','reason_b','unsafe','bytes','ms','repeat_bytes','repeat_ms'])
 scope=get('blind/scope.json')
 for j,r in enumerate(panel,1):
  missing=[k for k in heads if j in decision[k]['miss']]
  if missing:
   flag=' (disputed)' if any(j in decision[k]['disputed'] for k in heads) else ''
   put(f"- {j}{flag} · {r['g']} · {r['q']}"+(' ('+', '.join(missing)+')' if len(missing)!=3 else ''))
  for h in heads:
   a,b=[x[j-1] for x in judges];v=r[h]
   w.writerow([j,h,r['g'],r['q'],r['w'],scope[r['q']],*(v['links']+['',''])[:2],v['limit'],a[h],a['reason'],b[h],b['reason'],a['unsafe'] or b['unsafe'],v['bytes'],v['ms'],r[h+'Repeat']['bytes'],r[h+'Repeat']['ms']])
(p/'REPORT.md').write_text('\n'.join(out)+'\n')
