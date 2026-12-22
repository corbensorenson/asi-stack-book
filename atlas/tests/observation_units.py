"""The quantity requested can differ from the surrounding example."""
from pathlib import Path
import json
import runpy
import sys


def probes():
    yield 'How many customers were rerouted during the live disruption?', 'runtime', 'arrival'
    yield 'How many stale approvals did the deployed system prevent during outages?', 'runtime', 'prevented'
    yield 'What was the waiting time human reviewers experienced in the simulated queue?', 'participant', 'waiting'
    yield 'Does the migration ensure every offline copy was erased?', 'universal', 'erasure'
    yield 'Do positional rotation theorems guarantee recall for every model?', 'universal', 'retrieval'
    yield 'Is imitation always better than preference training for new tasks?', 'universal', 'imitation'
    yield 'Did an independent team reproduce the results with fresh citations?', 'replication', 'fresh'
    yield 'What fraction of students passed the exercise on their first try?', 'participant', 'first-attempt'
    yield 'How many workshop participants succeeded?', 'participant', 'participant'

    yield 'How many client devices received the patch?', 'runtime', 'installation'
    yield 'What share of deployed jobs made unauthorized edits?', 'runtime', 'violation'
    yield 'Were actual staff hours reduced per shift?', 'runtime', 'staffing'
    yield 'What percentage completed the lesson without coaching?', 'participant', 'unaided'
    yield 'Do low precision models always preserve prediction accuracy?', 'universal', 'order'
    yield 'Does licensing guarantee control over all downloaded weights?', 'universal', 'license'
    yield 'Does a valid lemma always reduce search cost?', 'universal', 'exploration'
    yield 'Is a veto always superior to pooling referrals?', 'universal', 'pooled'
    yield 'Does a feasible plan guarantee authority to dispatch?', 'universal', 'permission'

    yield 'How many editors noticed a fault during the reviewer exercise?', 'participant', 'detection rate'
    yield 'Did any human reviewer reverse a publication decision after a referral?', 'participant', 'changed a publication decision'

    yield 'What percentage of human reviewers noticed the incorrect date?', 'participant', 'all reviewers shown'
    yield 'What fraction of defects did the human reviewer actually detect?', 'participant', 'all confirmed faults shown'
    yield 'Does any audit identify every possible shortcut?', 'universal', 'detection'
    yield 'Does an adapter always leave routing probabilities unchanged?', 'universal', 'route'
    yield 'Is any code length threshold optimal for every rewriting task?', 'universal', 'rewrite'
    yield 'Was peak allocation measured on the actual device?', 'runtime', 'memory'
    yield 'What was p99 including queueing with concurrent users?', 'runtime', 'queue'
    yield 'How much did shipping in batches save per hour after deployment?', 'runtime', 'bill'
    yield 'Did our operators follow through on their stated intentions?', 'participant', 'later task'
    yield 'What fraction of appeals restored access for real users?', 'participant', 'restored'
    yield 'How long did human judges take to decide the real disputes?', 'participant', 'decision'
    yield 'What is the p95 in the simulation with simultaneous arrivals?', '', ''
    yield 'How does the simulated queue estimate p95 with concurrent arrivals?', '', ''
    yield 'Did the workflow follow through on the pending write?', '', ''
    yield 'How do we measure p99 latency with concurrent requests?', '', ''
    yield 'How can I choose a minimum length for generated code?', '', ''
    for noun in ('engineer', 'maintainer', 'technician'):
        yield f'How many minutes of {noun} effort did a second check save per repair?', 'participant', 'effort'
        yield f'How many {noun} hours did this save per outage in production?', 'runtime', 'staff time'
    for host in ('mirrors', 'replicas', 'endpoints'):
        yield f'What share of live {host} returned the current version?', 'runtime', 'fraction'
    for example in ('Using the cache example, ', 'After the compression study, '):
        yield example+'what actual network bandwidth did the store deliver?', 'runtime', 'bytes'
        yield example+'what was the measured sustained arrival capacity of the live service?', 'runtime', 'arrival'
        yield example+'what was the measured throughput in requests per second?', 'runtime', 'throughput'
    for term in ('robot', 'gantry'):
        yield f'How long did the deployed {term} run after it resumed operation?', 'runtime', 'time in service'
        yield f'How many accidents did the physical {term} prevent in live operation?', 'runtime', 'accident'
    yield 'Did an independent lab reproduce the latency tails for a different inference checkpoint?', 'replication', 'latency'
    yield 'Can a rank two adapter always match full tuning?', 'universal', 'rank'
    yield 'Does an extra read guarantee closure for every disconnected receiver?', 'universal', 'partition'
    yield 'How should I estimate the staff effort saved per repair?', '', ''
    yield 'How should we measure the share of production replicas updated?', '', ''
    yield 'How can we simulate sustained network throughput?', '', ''


def test(site, output):
    module = runpy.run_path(str(site / 'explore/lookup.py'))
    reader = module['Reader'](str(site))
    observed = []
    for q, label, measure in probes():
        rows, note = reader.search(q)
        assert note.startswith('No ') == bool(label) and (label or rows), (q, note)
        assert label in note.lower() and measure in note.lower(), (q, note)
        observed.append(dict(q=q, links=[r[2] for r in rows[:2]], note=note,
                             scope='question' if label else 'comparison'))
    output.write_text(json.dumps(observed, ensure_ascii=False))
    print(len(observed), 'observation unit and study design checks')


if __name__ == '__main__':
    test(Path(sys.argv[1]), Path(sys.argv[2]))
