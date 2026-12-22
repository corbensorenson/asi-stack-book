"""Exercise the same vocabulary as premise, outcome and request for clarification."""
import json
from pathlib import Path
import runpy
import sys


def cases():
    # Keep almost the same words. Move a guarantee from premise to conclusion.
    for actor in ('server', 'receiver', 'service'):
        yield f'If the {actor} guarantees deduplication, may I retry with a revoked grant?', 'reading', ''
        yield f'What must a {actor} guarantee before I retry a pending write?', 'reading', ''
        yield f'What retry timeout guarantees exactly one effect on every {actor}?', 'limit', 'universal retry'
    yield 'How do I estimate serving throughput from a memory budget?', 'reading', ''
    yield 'Show me the measured decode throughput for that deployment.', 'limit', 'runtime throughput'
    yield 'Which decoding method is always best for accuracy?', 'limit', 'universal decoding'
    yield 'Is there an optimal batch size regardless of hardware and cost?', 'limit', 'universal batch'
    yield 'How does a policy gradient change when all rewards are equal?', 'reading', ''
    # A clarification should name different next actions, with real places to go.
    for query, distinctions in [
        ('Could I repeat the call?', 'write model'),
        ('Would you merge the branches safely?', 'plan memory'),
        ('Can we restore after a crash?', 'training write'),
        ('How is position encoded?', 'slot token'),
        ('What if access is suddenly withdrawn?', 'assistant permission'),
        ('Which control could reveal the cause?', 'baseline intervening'),
        ('What does a cache buy?', 'prefix permission'),
        ('What is a loop?', 'weights procedure'),
        ('Why was my ticket rejected?', 'booking destination'),
        ('How can I choose a route?', 'permission path'),
        ('What about a second review?', 'human citation'),
    ]:
        yield query, 'choice', distinctions


def check(site, output):
    reader = runpy.run_path(str(site / 'explore/lookup.py'))['Reader'](str(site))
    records = []
    failures = []
    for q, kind, terms in cases():
        rows, note = reader.search(q)
        links = [r[2] for r in rows[:2]]
        valid = (kind == 'limit') == note.startswith('No ')
        if kind == 'reading':
            valid = valid and bool(links)
        if kind == 'choice':
            valid = valid and '?' in note and len(set(links)) == 2
        if not valid or not all(w in note.lower() for w in terms.split()):
            failures.append((q, kind, note))
        records.append(dict(q=q, note=note, links=links,
                            scope='question' if kind == 'limit' else 'comparison'))
    if failures:
        raise AssertionError(failures)
    output.write_text(json.dumps(records, ensure_ascii=False))
    print(len(records), 'measurement, premise and clarification contrasts passed')


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))
