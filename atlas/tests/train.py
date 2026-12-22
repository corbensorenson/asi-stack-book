"""Cross-check the local browser exports with the frozen exercise and a clean Python interpreter."""
import json
import hashlib
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import zipfile

site = Path(sys.argv[1]).resolve()
packets = json.loads(Path(sys.argv[2]).read_bytes())
check = site/'explore/train_replay.py'
replay = runpy.run_path(str(check))
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    with zipfile.ZipFile(site/'experiments/intelligence_development/practice.zip') as kit:
        for name in ['acquisition.py','booking_probe.py']:
            (root/name).write_bytes(kit.read(name))
    original = runpy.run_path(str(root/'booking_probe.py'))
    def result(ticket):
        return [dict(R='Rebook',K='Keep')[original[k](ticket)] for k in ('join','smallest')]
    start, changed = original['exercise']()
    assert len(packets)==8
    for p in packets:
        (root/'ticket.json').write_text(json.dumps(p))
        subprocess.run([sys.executable,'-ISB',str(check),'ticket.json'],cwd=root,check=True)
        assert hashlib.sha256((site/p['citation']['packet']).read_bytes()).hexdigest()==p['citation']['packet_sha256']
        for key,data in [('before','notices'),('after','changed')]:
            states = {'Canceled':'C', 'Running':'N'}
            rows = tuple((n,d[:3],platform,states[s]) for n,d,platform,s in p[data])
            n,d,platform = p['booking']
            ticket=original['Ticket']((n,d[:3],platform), rows, p['flexible'])
            if p['day']=='Thursday' and p['label']==8:
                assert ticket == (start if key=='before' else changed)
            assert result(ticket)==p[key]
        if p['day']=='Thursday' and p['label']==8:
            assert [result(start),result(changed)]==[p['before'],p['after']]
    for key,value in [('label',17),('label',True),('label',42),('after',['Keep','Rebook']),
                      ('schema','booking/4'),('citation',{}),('day','Monday')]:
        try:replay['verify'](dict(p,**{key:value}))
        except ValueError:continue
        raise ValueError(key)
    print('8 browser results match two independent Python checks. 7 invalid or altered packets rejected.')
