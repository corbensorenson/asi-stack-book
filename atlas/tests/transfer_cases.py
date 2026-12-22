"""Neighboring lessons need different destinations. A design exercise is not an observation."""
import json
import runpy
import sys
from pathlib import Path


def test(site, out):
    reader = runpy.run_path(str(site / 'explore/lookup.py'))['Reader'](str(site))
    results = []

    def ask(query):
        rows, note = reader.search(query)
        links = [r[2] for r in rows[:2]]
        results.append(dict(q=query, links=links, note=note,
                            scope='question' if '?' in note or note.startswith('No ') else 'comparison'))
        return links, note

    for query, anchor in [
        ('Where does the station vocabulary encode an output ticket number?', 'ticket-ids'),
        ('Can different detour variants of my journey leak across a split?', 'journey-split'),
        ('What part of the platform photo should I crop to maximize the reward?', 'crop-choice'),
        ('What is the validation delay after the ticket printer starts?', 'two-clocks'),
        ('Do you know the length of the complete itinerary for this eastbound sequence?', 'itinerary-replay'),
        ('How do constrained ticket decoders handle a wrong but valid destination?', 'journey-capstone'),
    ]:
        links, note = ask(query)
        assert any('#' + anchor in link for link in links), (query, links)
        assert not note.startswith('No '), note

    for query, expected in [
        ('Whose signature do we need for this?', ('owner', 'independent reviewer')),
        ('Should I keep rehearsing once deployed?', ('human skills', 'learner')),
        ('How many paying customers got refunded?', ('No runtime', 'refund')),
        ('Which share of external copies was deleted?', ('No runtime', 'downloaded')),
        ('What is the measured peak RAM on the host?', ('No runtime', 'host RAM')),
        ('How quickly did operators take over?', ('No participant', 'elapsed time')),
        ('Does a lower memory requirement automatically let two models run in parallel?',
         ('No universal', 'workspace')),
        ('Is masking invalid tokens guaranteed to improve every output?', ('No universal', 'legal token')),
        ('Does a reproduced score always show a better policy?', ('No universal', 'grades')),
    ]:
        _, note = ask(query)
        assert all(term in note for term in expected), (query, note)

    for query in ('How do I design a customer refund survey?', 'How do I measure peak host memory?'):
        assert not ask(query)[1].startswith('No '), query
    out.write_text(json.dumps(results, ensure_ascii=False))
    print(len(results), 'course and outcome checks')


if __name__ == '__main__':
    test(Path(sys.argv[1]), Path(sys.argv[2]))
