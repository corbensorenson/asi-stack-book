"""Separate conversational framing from a substantive extra condition."""
from pathlib import Path
import json
import runpy
import sys


def test(site, output):
    module = runpy.run_path(str(site / 'explore/lookup.py'))
    reader = module['Reader'](str(site))
    intent = reader.get('explore/seek.json')['intents']
    observed = []

    def record(q):
        rows, note = reader.search(q)
        observed.append(dict(q=q, links=[r[2] for r in rows[:2]], note=note,
                             scope='question' if note.startswith('No ') or '?' in note else 'comparison'))
        return note

    # A valid question mark can still hide the loss of a formerly offered sense.
    for name in ('development', 'review', 'fresh', 'questions'):
        path = Path(__file__).with_name(name+'.psv')
        for line in path.read_text().splitlines()[1:]:
            group, q, wanted = line.split('|')
            if group == 'ambiguous':
                note = record(q)
                assert '?' in note and wanted in note.lower(), (q, wanted, note)
    for term in intent['clarify']:
        canonical = intent['senseForms'].get(term, term)
        for frame in ('What do people mean by {} here?', 'Could someone explain {} to us?',
                      'I am confused about the term {}.'):
            key = module['meaning_subject'](frame.format(term).lower().strip('?.'), intent)
            assert key == canonical, (term, key, canonical)
    for text in ('what does measured throughput mean on this server', 'explain memory and budget',
                 'explain the cost of 8192 tokens', 'what does the latency plot show',
                 'can you explain why the release failed', 'unknown term in this book'):
        assert not module['meaning_subject'](text, intent), text
    for term, words in {
        'replay': ('run', 'training examples'), 'recovery': ('service', 'checkpoint'),
        'release': ('software', 'verdict'), 'revise': ('belief', 'plan'),
        'routing': ('tokens', 'request'), 'cost': ('training', 'serving', 'compute', 'wrong', 'retries')
    }.items():
        for frame in ('Could someone explain {} to us?', 'What do people mean by {} here?',
                      'I am confused about the term {}.'):
            note = record(frame.format(term))
            assert '?' in note and all(w in note.lower() for w in words), (term, note)
    for q, pair in [
        ('What if an answer doesn’t match a label?', ('training', 'maze')),
        ('Which timestamps do I record?', ('acceptance', 'recorded')),
        ('Why have the ranks flipped?', ('tokenizers', 'context')),
        ('What should I reserve?', ('device', 'review')),
        ('What is the target?', ('reference', 'training')),
        ('How many heads are there?', ('query', 'value')),
        ('Our branch diverged. What now?', ('git', 'alternative plan', 'join')),
        ('Which reference should I compare against?', ('policy', 'answer')),
        ('Is permission necessary?', ('train', 'redistribute')),
        ('What if my quota runs out?', ('tokens', 'retries')),
        ('Should we exclude certain tokens?', ('training loss', 'decoder')),
        ('Can I repeat those samples?', ('training', 'holdout')),
        ('How many queries remain?', ('retrieve', 'retries')),
        ('What might a checker overlook?', ('machine judge', 'verifiers')),
        ('Which order matters here?', ('notices', 'revocation')),
        ('How can we test what it remembers?', ('records', 'weights')),
        ('Which correction?', ('downstream', 'release notes', 'cached answers')),
        ('Can we retain skills?', ('model skills', 'human retention')),
        ('What if we switch it off?', ('interrupt', 'service')),
        ('Should I buy an extra round?', ('human review', 'shared block')),
        ('How many will fit here?', ('tokens', 'reviewers')),
        ('What percent did they cover?', ('requests', 'passages')),
        ('Explain approval.', ('permission', 'endorsement', 'publish')),
        ('What about selection?', ('specialist', 'rewrite')),
        ('Explain the grant.', ('write', 'source'))
    ]:
        note = record(q)
        assert '?' in note and all(t in note.lower() for t in pair), (q, note)
    for q, anchor in [
        ('Does the Qwen2 output table count twice if the word embeddings are tied?', 'from-a-matrix'),
        ('How is the 35B Qwen parameter total affected by MTP?', 'what-exactly'),
        ('Compare KV sharing for Gemma 4 E2B and E4B.', 'which-gemma'),
        ('How does DeepSeek V2 compress the cache for all those heads?', 'four-questions'),
        ('Do signatures still help after weights are copied if the server filter is gone?', 'what-control-survives-release'),
        ('Can I vary the width of the learner while keeping the teacher unchanged?', 'recipe-cross--worked'),
        ('How could we test Mamba state for exact recall?', 'can-we-remove')
    ]:
        record(q)
        assert any('#'+anchor in s for s in observed[-1]['links']), observed[-1]
    for q, details in [
        ('What was the monthly cloud cost across all customers?', ('total spend', 'invoices')),
        ('How many customers actually received insurance reimbursements?', ('claimants', 'payments')),
        ('Do formal proofs always match real world conditions?', ('representation', 'time of use')),
        ('How many trainees completed it within ten minutes unaided?', ('unaided', 'deadline', 'completion')),
        ('Is exact recall reliable at unlimited context lengths?', ('exact recall', 'lengths'))
    ]:
        note = record(q)
        assert note.startswith('No ') and all(t in note.lower() for t in details), (q, note)
    output.write_text(json.dumps(observed, ensure_ascii=False))
    print(len(intent['clarify']), 'glossary terms in three frames, six exclusions,',
          len(observed), 'client probes')


if __name__ == '__main__':
    test(Path(sys.argv[1]), Path(sys.argv[2]))
