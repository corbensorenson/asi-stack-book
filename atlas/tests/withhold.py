from pathlib import Path
import sys,copy,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from receipts import *
with tempfile.TemporaryDirectory() as temp:
    p=Path(temp)
    write(p/'candidate.json',{k:k for k in ('book','adapter','worker','manifest','directory')})
    ids=['source','artifact']
    script='atlas/tests/input_contract.py'
    values={i:dict(expected=True,actual=True,n=1) for i in ids}
    data=execute(p,'control',['python3',script],ids,lambda text:values if 'directions verified' in text else {})
    log=p/'control.log';original=log.read_bytes()
    def refuse(name,**changes):
        try:validate(p,dict(data,**changes),ids)
        except (ValueError,FileNotFoundError):
            print('withheld',name);return
        raise AssertionError(name)
    log.write_text('FAILED 1 measurement\n');refuse('failing log')
    log.write_text('Previously all successful.\n');refuse('stale successful log')
    log.write_bytes(original)
    refuse('dropped row',observed={'source':values['source']})
    refuse('wrong release',identity={**data['identity'],'manifest':'other'})
    refuse('denominator',denominator=4)
    refuse('missing script',inputs={'absent.py':'abc'})
    fake=p/'fake.png';fake.write_text('successful')
    refuse('fake capture',artifacts={'fake.png':digest(fake)})
    refuse('unexecuted gate',scope='pending')
    refuse('wrong exit',exit=1)
    refuse('failed assertion',observed={**values,'source':dict(actual=0,expected=1,n=1)})
