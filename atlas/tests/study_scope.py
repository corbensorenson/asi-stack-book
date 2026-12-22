"""Development controls for the difference between an observation and an inference.

Exercise every registered distinction, the passage it sends readers to and a
related request that should not trigger that notice. Export for measurement.cjs.
"""
import json
from pathlib import Path
import runpy
import sys


PAIRS = [
    ('Can a shared fee predict savings in production?',
     'How do I forecast the cost of a batch?', 'hindsight'),
    ('What share of blind router selections picked a passing candidate?',
     'What share of saved answers passed?', 'grades'),
    ('Does a fixed maximum hold after adding an extra draft?',
     'How is the maximum over the fixed menu calculated?', 'expanded menu'),
    ('Did the scorer measure whether the respondent understood the question?',
     'Where does the scorer check the reply?', 'observable choices'),
    ('Are replies identical at runtime if the build matches?',
     'How do we compare package files after a rebuild?', 'restart'),
    ('Does successful lookup ensure the current value?',
     'How can we check that a retrieved value is current?', 'revision'),
    ('Can we attribute a transfer effect to early training?',
     'How do I measure the loss after pretraining?', 'loaded'),
    ('Is target coverage the actual pass rate?',
     'What is the permitted integer range?', 'reachable'),
    ('What fraction of unseen programs are synthesized without retrieval?',
     'What does a library of programs contain?', 'disabled'),
    ('Is the next skill cheaper in expectation, and what is the marginal cost?',
     'Which skills did the searcher recover?', 'exhaust'),
    ('Does a sham update reliably yield novel solutions?',
     'What happened in one placebo comparison?', 'independent draws'),
    ('Are deleted lemmas required in every proof?',
     'Why replay a proof after a library change?', 'policy'),
    ('How long did the workflow spend on optimizer updates?',
     'What is the role of an optimizer in training?', 'elapsed'),
    ('How much faster was the prover across new tasks after removing a lemma?',
     'How does a prover search for a lemma?', 'families'),
    ('How does chat energy on a B200 compare with generation in reasoning mode?',
     'How does a token count affect GPU energy?', 'task mix'),
    ('Did each stream match the maximum rate when concurrent users shared the B390?',
     'What did the combined throughput test on the B390 report?', 'individual stream'),
    ('Did the skill formation study measure transfer after the Trio quiz?',
     'How do I design an unaided Python quiz?', '4.15 fewer'),
    ('What headroom does CoMixKV guarantee on the device?',
     'What is mixed precision?', '74.43 GiB'),
    ('Was the BridgeKV serving speedup measured for the larger pair?',
     'Which decoder chooses the words?', 'simulated'),
    ('Does a majority always win when we rescale preference intensity?',
     'How do the blocs vote on the motion?', 'weighted ranking'),
    ('Did users of neural assistance retain their skill after withdrawal?',
     'How does neural sensing differ from stimulation?', 'authored checkpoints'),
]


def verify(site, output):
    reader = runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    studies = reader.get('explore/senses/studies.json')['entries']
    records = []
    for (question, control, test), (row, reason) in zip(PAIRS, studies, strict=True):
        assert test in reason and reason.startswith('No '), reason
        assert reader.open(row)['excerpt'] and row[2].endswith('#'+row[0].split('#')[1])
        for q in (question, control):
            rows, note = reader.search(q)
            if q == question:
                assert rows == [row] and note.startswith(reason), (q, note)
            else:
                assert not any(note.startswith(text) for _, text in studies), (q, note)
            records.append(dict(q=q, note=note, links=[r[2] for r in rows[:2]],
                                scope='question' if note.startswith('No ') or '?' in note else 'comparison'))
    output.write_text(json.dumps(records, ensure_ascii=False))
    print(len(PAIRS), 'paired study boundaries and passage bindings verified')


if __name__ == '__main__':
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
