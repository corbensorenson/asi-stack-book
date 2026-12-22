"""Metamorphic checks for a separate audience, request, or outcome."""
from pathlib import Path
import json
import runpy
import sys


def cases(site):
    client=runpy.run_path(str(site/'explore/lookup.py'))
    reader=client['Reader'](str(site))
    rules=reader.get('explore/seek.json')['intents']['referral']
    extract=client['reading_request']
    for core in (
        'Which Gemma blocks can see the entire conversation?',
        'Did the real dispatchers get the cancellation right under the time limit?',
        'Which replay?',
        'Where can I change the memory budget for a model?',
        'chapter:there-is-no-such-record',
    ):
        rows,note=reader.search(core)
        for form in (
            'We will describe it to our team. {}',
            'Could you please help us with the following request? {}',
            '{} I want to show this to my colleagues.',
            '{} This is for the reading group.',
        ):
            query=form.format(core)
            # A bare ID has no period or question mark delimiting a suffix.
            if core.startswith('chapter:') and form.startswith('{}'):continue
            assert extract(query,rules)==core,query
            assert reader.search(query)==(rows,note),query
            yield dict(q=query,scope='question',links=[r[2]for r in rows[:2]],note=note)
    for query in (
        'This is for my students who missed the deadline. What happened?',
        'Which chart shows memory? Did my class finish faster?',
        'I have to show this to my team without using a GPU. Which chart helps?',
        'Could you help me with this measurement? How quickly did the operators respond?',
        'We will teach this to our class, but only if it helped. Did it?',
        'What changed? This is for my class of 2026.',
        'Will it work? This is for my students. Show the observed effect.',
    ):
        assert extract(query,rules)==query,query
        rows,note=reader.search(query)
        yield dict(q=query,scope='question',links=[r[2]for r in rows[:2]],note=note)


if __name__=='__main__':
    results=list(cases(Path(sys.argv[1])))
    if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(results))
    print(len(results),'audience and context checks')
