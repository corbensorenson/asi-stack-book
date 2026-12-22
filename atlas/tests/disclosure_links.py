"""Secondary links keep the original search result and never reveal a solution by default."""
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from disclosures import Disclosures


def unit():
    source="""<section id="offer"><details><summary>Price <em>both</em> &amp; compare</summary>10</details>
<section id="second"><details><summary>Check</summary>5</details></section>
<details id="control"><summary>Existing</summary></details>
<details><summary>Same</summary></details><details><summary>Same</summary></details></section>"""
    d=Disclosures(source)
    bound=d.bind(source)
    assert list(d.targets)==['offer','second']
    assert [t for t,_ in d.targets['offer']]==['Price both & compare']
    assert bound.count('id="note-')==4 and 'id="control"' in bound
    assert ' open' not in bound
    parent=Disclosures('<section id="parent">'+source+'</section>')
    assert parent.links('parent')==d.targets['offer']
    assert d.links('offer')==d.targets['offer']
    assert not d.links('unrelated')
    heading='<section id="trip"><h3 data-anchor-id="trip">Trip</h3>'
    single='<details><summary>Compare the routes</summary>3</details>'
    worked=heading+single+'</section>'
    assert Disclosures(worked).worked=={'trip'}
    linked=Disclosures(worked).bind(worked)
    assert '<h3 id="trip--worked" data-worked="" data-anchor-id="trip">' in linked
    assert Disclosures(linked).bind(linked)==linked and ' open' not in linked
    for blocked in (heading+single+single+'</section>', heading+worked.replace('trip','next')+'</section>',
                    worked.replace('Compare the routes','Full lifecycle reference'),
                    worked.replace('<h3 ','<h3 id="alternate" '), worked+'<p id="trip--worked"></p>'):
        assert 'trip' not in Disclosures(blocked).worked
    assert Disclosures(bound).bind(bound)==bound
    assert Disclosures('\n'+source).targets==d.targets


def check(site):
    found=0
    sections=set()
    pages={}
    for path in (site/'explore/landing').glob('*.json'):
        for row in json.loads(path.read_bytes())['rows']:
            if row[3] not in ('Passage','Essay') or len(row)<8:continue
            key,title,url,kind,owner,op,canonical,links=row[:8]
            assert canonical==key and len({label for label,anchor in links})==len(links)
            sections.add(url)
            page=url.split('#')[0][1:]
            if page not in pages:pages[page]=(site/page).read_text()
            for label,anchor in links:
                assert label
                if kind=='Essay':
                    assert pages[page].count('<details class="branches" id="'+anchor+'">')==1
                else:
                    assert anchor.startswith('note-')
                    assert pages[page].count('<details id="'+anchor+'">')==1,(page,anchor)
                found+=1
    assert found>=150 and len(sections)>=150
    print(found,'secondary disclosure links across',len(sections),'passages')


if __name__=='__main__':
    unit()
    if len(sys.argv)>1:check(Path(sys.argv[1]))
