"""Check a downloaded ticket locally with Python 3.12. No third-party imports."""
import json
from pathlib import Path
import sys

TEMPLATE = None  # The generator binds this copy to the original section.


def decide(day, number):
    if day not in ('Thursday', 'Friday') or type(number) is not int or not 1 <= number <= 999 or number in (17,42):
        raise ValueError('Expected a distinct train label and a supported day')
    notices = [[17,'Wednesday','B','Running'],
               [42,day,'B','Running' if day=='Thursday' else 'Canceled'],
               [17,day,'C','Canceled' if day=='Thursday' else 'Running']]
    def run(rows):
        today = [r for r in rows if r[1]==day]
        def action(r):
            return 'Rebook' if r[3]=='Canceled' else 'Keep'
        return [action(next(r for r in today if r[0]==17)),action(min(today,key=lambda r:r[0]))]
    changed = [[number if t==42 else t,d,p,s] for t,d,p,s in notices]
    return dict(booking=[17,day,'B'], flexible=True, notices=notices, changed=changed,
                before=run(notices), after=run(changed))


def verify(packet):
    if not TEMPLATE or packet['prediction'] not in ('same','different'):
        raise ValueError('Invalid prediction or missing edition')
    case = decide(packet['day'], packet['label'])
    expected = dict(TEMPLATE, day=packet['day'], label=packet['label'], prediction=packet['prediction'], **case)
    if json.dumps(packet, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError('Mismatch in the edition, source, inputs or result')
    return case['after']


if __name__ == '__main__':
    path=Path(sys.argv[1])
    if path.stat().st_size>32768:
        raise ValueError('Oversized result')
    print('Verified decisions:', *verify(json.loads(path.read_bytes())))
