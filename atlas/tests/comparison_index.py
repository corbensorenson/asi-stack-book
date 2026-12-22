"""Architecture explanations should compete with summaries, not requested controls."""
from pathlib import Path
import runpy
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lexicon import comparison_words,DIGITS
from trails import article_body


def check(site):
    page='<article class="content">Qwen2 <style>x</style><script>z</script>35B</article><script>123GB</script>'
    assert article_body(page).split()==['Qwen2','35B']
    assert list(comparison_words('E4B 3n 35B Qwen2'))==['e4b','3n','35b','qwen','qwen2']
    for broken in ('<article>missing end', page+page):
        try:article_body(broken)
        except ValueError:continue
        raise AssertionError('Unbounded architecture content')
    reader=runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    d=reader.get('explore/seek.json')
    essay=d['architecture']
    found=set()
    entries={}
    for k in range(d['termBuckets']):
        postings=reader.get('explore/terms/%02x.json'%k)['comparison']
        for word,code in postings.items():
            assert word not in entries and len(code)%2==0
            entries[word]=[DIGITS.index(c) for c in code[::2]]
            assert len(entries[word])==len(set(entries[word]))
            found.update(entries[word])
    assert found==set(range(len(essay)+2))
    for word,anchor in [('e2b','which-gemma-4-would-you-qualify'),('35b','what-exactly-is-a-35b-model')]:
        assert any(essay[j][2][2].endswith('#'+anchor)for j in entries[word]if j<len(essay))
    print(len(entries),'terms across',len(essay),'architecture passages and two summaries')


if __name__=='__main__':
    check(Path(sys.argv[1]))
