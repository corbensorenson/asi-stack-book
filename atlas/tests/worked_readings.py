"""Exercise each generated alternate entry point and check the original address."""
import json,runpy,sys
from pathlib import Path

def check(site):
    mod=runpy.run_path(str(site/'explore/lookup.py'))
    reader=mod['Reader'](str(site))
    d=reader.get('explore/seek.json')
    profiles=mod['worked_readings']
    load=lambda p:json.loads(p.read_bytes())
    rows=[row for f in sorted((site/'explore/landing').glob('*.json'))for row in load(f)['rows']]
    docs={}
    found={}
    for row in rows+d['quick']+d['activitiesIndex']:
        alternate=profiles([row],'how does this work',d)[0]
        if alternate==row:continue
        assert row[3] in ('Activity','Passage')
        assert row[:2]==alternate[:2] and alternate[3:]==row[3:] and alternate[2]==row[2]+'--worked'
        name,slug=row[2][1:].split('#')
        if name not in docs:docs[name]=(site/name).read_text()
        assert docs[name].count('id="'+slug+'--worked" data-worked=""')==1,row
        assert docs[name].count('id="'+slug+'"')>=1
        for action in ['retry after timeout','resend','submit this again','send the request again']:
            assert profiles([row],action,d)==[alternate],(row[0],action)
        for practice in ['retry exercise for beginners','send it again without help','how do i try this','can i practice','where can i find this',
                         'what is the exercise for this','give me a hint','could i do this without help',
                         'show me the question with no spoilers','how can i download the example']:
            assert profiles([row],practice,d)==[row],(row[0],practice)
        if row[2] in found:continue
        found[row[2]]=row[0]
        source=reader.query(row[0])
        assert source['matches'][0]['url']==row[2],row[0]
        if row[3]=='Passage':
            assert reader.open(row)==reader.open(alternate),row[0]
    assert len(found)>100
    print(len(found),'worked headings',len(docs),'pages with canonical lookup and practice controls')
    return found

if __name__=='__main__':
    found=check(Path(sys.argv[1]))
    if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(found))
