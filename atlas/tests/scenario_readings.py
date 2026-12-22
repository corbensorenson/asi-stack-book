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
    if len(sys.argv)>1:verify(Path(sys.argv[1])/'explore/lookup.py')
    print('Role coverage, minimum strength and ties checked.')
