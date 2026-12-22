"""Development controls for the three roles used in a targeted second reading."""
from pathlib import Path
import runpy
import sys


def verify(source):
    choose=runpy.run_path(str(source))['task_choice']
    # Three distinct terms are insufficient, even if each role is covered.
    assert choose([0,1,2], True) is None
    # Several terms in one role cannot stand in for the missing distinction.
    assert choose([0,0,0,1], True) is None
    assert choose([0,0,0,1]) == (0,4)
    assert choose([0,0,1,2], True) == (0,4)
    # Strength in a particular role or a lower internal ID cannot break a tie.
    tie=[0,0,1,2,3,4,4,5]
    assert choose(tie, True) is None
    for tags in (tie, tie[::-1]):
        assert choose(tags+[5], True) == (1,5)
        assert choose(tags+[0], True) == (0,5)


if __name__=='__main__':
    verify(Path(__file__).parents[1]/'lookup.py')
    if len(sys.argv)>1:
        site=Path(sys.argv[1])
        lookup=site/'explore/lookup.py'
        verify(lookup)
        reader=runpy.run_path(str(lookup))['Reader'](str(site))
        for question,anchor in [
            ('Compare the actual carry state of a recurrent replacement','theseus-recurrent-replacement'),
            ('Does a decimal adder carry state across columns or revisit a block at each step?', 'where-does-the-carry-live'),
            ('Which first batch checks reveal a failed restart after the weights loaded?', 'recover-next-update'),
            ('Can a checkpoint missing sampler and optimizer state support serving but invalidate a training comparison?', 'two-honest-ways-to-continue-after-the-same-failure')
        ]:
            first=reader.search(question)[0][:2]
            def destination(row):
                path,sep,n=row[2].partition('#reading-')
                if sep:
                    slug=path.rstrip('/').split('/')[-1]
                    return reader.get('explore/guides/'+slug+'.json')['sources'][int(n)-1]['url']
                return row[2]
            links=[destination(row).removesuffix('--worked') for row in first]
            assert any(u.endswith('#'+anchor) for u in links),(question,links)
    print('Role coverage, minimum strength and ties checked.')
