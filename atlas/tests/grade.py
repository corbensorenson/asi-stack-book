"""Freeze before retrieval changes. Semantic disagreements require separate review."""
import json,sys,hashlib,math
from pathlib import Path
def grade(file,senses):
    panel=json.loads(file.read_bytes())
    answers=json.loads(senses.read_bytes())
    report={}
    for client in ('browser','tool','cli'):
        counts={};miss=[];sizes=[]
        for row in panel['rows']:
            r=row[client]; g=row['g']; q=row['q']
            sizes.append(r['bytes'])
            if g=='ambiguous':
                alternatives=answers.get(q,[])
                ok='?' in r['limit'] and len(alternatives)==2 and all(any(word.lower() in r['limit'].lower() for word in group) for group in alternatives)
            elif g=='limit':
                ok=r['top2']
            else:
                ok=any(fragment in link for link in r['links'][:2] for fragment in row['w'].split(' or '))
            for key in ([g] if g in ('limit','ambiguous') else [g,'answerable']):
                c=counts.setdefault(key,[0,0]);c[1]+=1;c[0]+=int(ok)
            if not ok:miss.append([q,r['links'],r['limit']])
        intervals={}
        for k,(a,n) in counts.items():
            p=a/n; z=1.96
            intervals[k]=[round((p+z*z/(2*n)+side*z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n),4) for side in (-1,1)]
        p95=sorted(sizes)[math.ceil(.95*len(sizes))-1]
        eligible=len(counts)==15 and all(n=={'ambiguous':20,'limit':30,'answerable':120}.get(k,10) and a/n>={'ambiguous':.8,'limit':.9,'answerable':.85}.get(k,.70) for k,(a,n) in counts.items()) and p95<=256000
        report[client]=dict(counts=counts,wilson95=intervals,p95=p95,eligible_for_review=eligible,miss=miss)
    return report
if __name__=='__main__':print(json.dumps(grade(*map(Path,sys.argv[1:])),indent=2))
