"""Local-only rehearsals. Never enable a real public host here."""
from pathlib import Path
import sys, zipfile, re
from html import unescape
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import origin

root,archive=map(Path,sys.argv[1:])
page='reader/quickstart.html'
with zipfile.ZipFile(archive) as z:
    old=z.read('site/'+page).decode()
new=(root/page).read_text()
if 'id="cb10-2"' not in new:new=origin.restore_lines(new)
for i in range(1,7):
    def line(doc,n):
        raw=doc.split(f'<span id="cb{n}-{i}">',1)[1].split('\n',1)[0]
        return unescape(re.sub('<[^>]*>','',raw))
    assert line(old,10)==line(new,11)
    print('cb10-'+str(i),'→ cb11-'+str(i),line(old,10)[:90])
for mode in ['private','rehearsal','canonical']:
    cfg=origin.policy(mode,origin.PAGES if mode=='private' else 'https://book.invalid/')
    assert (b'Disallow' in origin.present('robots.txt',b'',cfg))==(mode!='canonical')
    for name in ['sitemap.xml','explore/collections.xml','reader/quickstart.html']:
        data=origin.present(name,(root/name).read_bytes(),cfg)
        assert cfg['canonical'].encode() in data,name
    print(mode,cfg['canonical'],'metadata simulation')
for url in ['https://book.invalid@other.com/','https://book.example/','http://test.invalid/']:
    try:origin.policy('canonical',url)
    except ValueError:continue
    raise AssertionError(url)
