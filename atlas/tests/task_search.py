"""Action contrast regressions. Development checks only."""
from pathlib import Path
import runpy
import sys


def check(site):
    module=runpy.run_path(str(site/'explore/lookup.py'))
    client=module['Reader'](str(site))
    choose=module['task_choice']
    slot=module['task_slot']
    assert choose([3,4]) is None
    assert choose([3,3,5,5]) is None
    assert choose([3,4,5,6,7,8]) is None
    assert choose([3,4,5,6,7,8,7])==(2,4)
    first=['topic','Rail','/rail','Passage']
    second=['tool','Try','/run','Activity']
    source=['example','Read','/learn#rule','Passage']
    assert slot([first,second],source,7,False)==2
    assert slot([first,source],source,4,False) is None
    assert slot([first,['section','Text','/other#rule','Passage']],source,5,False)==2
    assert slot([first,['guide','Text','/guide/#reading-4','Guide']],source,4,False)==2
    for query,anchor in [
        ('My graph has two prerequisites. Should permission and evidence use separate edge types?', 'dependencies-have-types'),
        ('An unverified prerequisite is pending. How can my planner represent its status besides impossible?', 'unknown-is-a-planning-state'),
        ('Why should concurrent writers isolate changes in a shared context instead of overwriting each other’s edits?', 'branches-need-context-isolation'),
        ('Can a lookup table predict an unseen departure if the railway directions are familiar?', 'unseen-journeys'),
        ('Why might a high scoring crop of a platform photo make the traveller miss a train?', 'crop-choice'),
        ('Should a source downgrade propagate to every downstream claim and known consumer?', 'downgrades-must-reach-every-known-consumer'),
        ('We can replay it. How would we design a replication study?', 'reproducibility-and-replication'),
    ]:
        rows,note=client.search(query)
        # A solution request can open the worked heading on the same section.
        # Require the canonical record, the declared alternate and its real DOM marker.
        def reaches(row):
            path,_,fragment=row[2].partition('#')
            if fragment==anchor:return True
            if fragment!=anchor+'--worked' or len(row)<=8 or row[8] is not True:return False
            if row[0].partition('#')[2]!=anchor:return False
            html=(site/path.lstrip('/')).read_text()
            return html.count('id="'+fragment+'" data-worked=""')==1 and 'id="'+anchor+'"' in html
        assert any(reaches(r) for r in rows[:2]),(query,note,rows[:2])
        assert len({r[2] for r in rows})==len(rows)
    for text in [
        'Our lab knows how to repeat the run. Did anyone independently verify this result?',
        'I can explain how to run the training loop. Has a different group replicated the result on its own data?',
    ]:
        assert client.search(text)[1].startswith('No independent replication')
    print('Task contrasts, protected routes, ambiguity, and independent observation boundaries passed.')


if __name__=='__main__':
    check(Path(sys.argv[1]))
