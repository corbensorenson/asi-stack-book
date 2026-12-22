"""Behavioral contrasts for search, separate from withheld question testing."""
from pathlib import Path
import runpy
import sys


def check(root):
    client=runpy.run_path(str(root/'explore/lookup.py'))['Reader'](str(root))
    rules=client.get('explore/seek.json')['intents']
    assert not set(rules['senseForms']).intersection(rules['clarify'])
    for word in ('agent memory','latency','thresholds'):
        direct=client.get('explore/senses/%d.json'%rules['clarify'][word])['entries'][word][0]
        for text in ['Could you help me understand the '+word+'?', 'What if we change the '+word+' again?']:
            assert client.search(text)[1]==direct,(word,text)
    for key in set(rules['senseForms'].values())|{r[0] for r in rules['ambiguity']['pairs']+rules['ambiguity']['phrases']}:
        assert key in rules['clarify'],key
    focus=runpy.run_path(str(root/'explore/lookup.py'))['question_subject']
    for query,want in [('Could you help me? Which branches?', 'which branches'),
                       ('Which branches? We have separate approval.', 'which branches we have separate approval'),
                       ('Which branches? Not this one.', 'which branches not this one')]:
        assert focus(query,rules,query.lower().replace('?','').strip('.'))==want,query
    for text,first,second in [
        ('Would it be safe to interrupt the run?', 'search','physical'),
        ('Could we keep the branches open a little longer?', 'alternative plan','context'),
        ('Is this fresh information?', 'status observation','inventory'),
        ('Does the formal proof disagree with what actually happened?', 'statement','implementation'),
        ('Will we run out of capacity?', 'compute','reviewers'),
        ('What happens if I have to roll it back?', 'optimizer','external effects'),
        ('How can I tell whether the two samples are independent?', 'evidence','training'),
    ]:
        rows,note=client.search(text)
        assert '?' in note and first in note and second in note,(text,note)
        assert len({r[2]for r in rows})>=2,text
    for text,kind,metric in [
        ('Did the participants prefer the shorter lesson?', 'participant','satisfaction'),
        ('Did readers improve on the notice exercise a month later?', 'participant','delayed'),
        ('How quickly did workers notice an error?', 'participant','timings'),
        ('Did users notice a change in quality?', 'participant','noticed'),
        ('Which volunteer said why they preferred the cheaper tool?', 'participant','interviews'),
        ('How much battery did it consume on my computer?', 'runtime','energy'),
        ('What did the accelerometer record after the emergency stop?', 'runtime','position trace'),
        ('If the three reviewers consult one ledger can they detect every lie?', 'universal','blind spot'),
        ('Has an outside team replicated the training experiment?', 'independent replication','training'),
    ]:
        _,note=client.search(text)
        assert note.startswith('No '+kind) and metric in note,(text,note)
    for text in [
        'How would you measure the battery life on a phone?',
        'How could two operators measure stopping distance with a sensor?',
        'Do checkpoint files also store momentum?',
        'How do I estimate energy from a power trace?',
        'Do I need to keep the optimizer moments when I reload the checkpoint?',
    ]:
        rows,note=client.search(text)
        assert rows and not note.startswith('No ') and '?' not in note,(text,note)
    rows,note=client.search('Can someone else reproduce it from the instructions?')
    assert 'method' in note and rows[0][2].endswith('#a-fresh-checkout-test'),(rows,note)
    print('Checked seven competing meanings, nine evidence limits, five specific requests and a reproduction route.')


if __name__=='__main__':
    check(Path(sys.argv[1]))
