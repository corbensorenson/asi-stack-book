"""Development probes. Mix the setting independently of the requested measurement."""
from pathlib import Path
import json
import runpy
import sys


def controls():
    # Quantifier order, intervention and controls vary independently.
    for q,expected in [
        ('How many minutes of paid human effort did a reviewer actually spend on each case?', 'participant'),
        ('What was the median time each person actually spent on the exercise?', 'participant'),
        ('How much did the operator actually spend per server?', 'runtime billing'),
        ('What was the measured p99 latency for each request?', 'runtime latency'),
        ('How should we measure reviewer time in a study?', ''),
        ('Do all model families see the same throughput gain from sparse experts?', 'universal throughput'),
        ('Is a mixture of experts always faster on every device?', 'universal speedup'),
        ('What step size is best on every dataset?', 'universal learning'),
        ('Does a team always beat the stronger person or model?', 'universal team'),
        ('How many searches guarantee complete recall in every index?', 'universal recall'),
        ('How much energy was metered during the simulated shift?', 'runtime energy'),
        ('Is any retry delay guaranteed to avoid duplicates on every receiver?', 'universal retry'),
        ('Which inspection schedule always beats random review?', 'universal inspection'),
        ('Do more retries always cost less in every workload?', 'universal cost'),
        ('Could the measured electricity bill come from the toy simulation?', 'runtime electricity'),
        ('Is smaller perplexity always better if the tokenizer changes?', ''),
        ('How should we measure power draw?', ''),
    ]:
        yield q,'question' if expected else 'comparison',expected
    # Change the operation or the population while retaining the same metric.
    for q,expected in [
        ('How many GPU hours went into updating this checkpoint?', 'runtime checkpoint'),
        ('How many GPU hours did the serving router actually save?', 'runtime serving'),
        ('What was the measured latency from end to end for the queue?', 'runtime queue'),
        ('What was the measured storage latency for that queue?', 'runtime storage'),
        ('Has a separate team replicated the exact experiment on the same inputs?', 'replication original'),
        ('Has a separate team replicated the exact experiment on another workload?', 'replication new'),
        ('Did independently operated servers survive the outages in production?', 'runtime outages'),
        ('Did a second lab replicate the results for independently operated servers?', 'replication'),
        ('Where are the logged hours showing participants saved time on review?', 'participant time'),
        ('Does random inspection always beat targeted review?', 'universal inspection'),
        ('Does a random teacher always beat a trained teacher?', 'universal teacher'),
        ('Is a retry guaranteed safe when the server ignores the idempotency key?', 'universal receiver'),
        ('Is repeated self improvement always safe?', 'universal safety'),
        ('Do additional reviews always save money in software maintenance?', 'universal cost'),
    ]:
        yield q,'question',expected
    # Hold the setting fixed. A question about a replay can still ask
    # about people, replication, live cost or a general guarantee.
    for context in ('After the retry experiment, ', 'In the service replay, '):
        for q,expected in [
            ('what was pending in the queue?', ''),
            ('who independently reproduced the result on new tasks?', 'replication'),
            ('how many customers complained in person?', 'participant'),
            ('what was the actual electricity cost on the live server?', 'runtime bill'),
            ('is a successful retry guaranteed for every client?', 'universal'),
        ]:
            yield context+q,'question' if expected else 'comparison',expected
    for q,expected in [
        ('How big should my batch be?', 'gradient inference'),
        ('What should we budget for verification?', 'human token'),
        ('How deep are these networks?', 'layers passes'),
        ('How should I price a request?', 'money joules'),
        ('Who was selected?', 'lottery candidate'),
        ('What does that training schedule do?', 'curriculum rate'),
    ]:
        yield q,'choice',expected
    # A deployment and a training exercise can both involve a human reviewer.
    # Keep the requested quantity fixed while changing the subject of the first clause.
    for context in ('', 'During the software rollout, ', 'After the ticket simulation, ',
                    'In the checkpoint recovery exercise, '):
        for q,expected in [
            ('how much fatigue did the inspectors report?', 'participant fatigue'),
            ('what was the typical time operators spent checking each result?', 'participant time'),
            ('how many actual beginners solved the puzzle without assistance?', 'participant first-attempt'),
            ('what were the annual staffing costs?', 'runtime payroll'),
            ('what fraction of customer installations failed?', 'runtime installations'),
            ('how often did real operators double book a resource?', 'runtime duplicate'),
            ('which outside team reproduced the difference on separate equipment?', 'replication'),
        ]:
            yield context+q,'question',expected
    for q,expected in [
        ('Does saving a checkpoint guarantee equivalent training across all accelerators?', 'universal restarted'),
        ('Will keeping a procedure in the library always improve a future search?', 'universal transfer'),
        ('Can one staffing threshold guarantee safe oversight at any queue length?', 'universal workload'),
        ('What fraction of first-time readers solved a new puzzle two weeks later?', 'participant delayed'),
        ('Did the paid operators feel the reviewers were fair?', 'participant fair'),
        ('How much did actual workers improve on another task after instruction?', 'participant'),
    ]:
        yield q,'question',expected
    for q in [
        'Which status should we check before repeating a payroll transfer?',
        'How would we measure fatigue in a software deployment?',
        'What should I record to establish a double booking rate?',
        'How should I count customer installations that fail?',
        'How can a lab reproduce the throughput difference with its own equipment?',
        'If a form loses a field should we invalidate dependent claims?',
        'How do we test whether a skill helps future searches?',
        'What should be saved beside the weights for a restart?',
    ]:
        yield q,'comparison',''
    for q,expected in [
        ('Which version matters here?', 'edition deployment'),
        ('What survives a restart?', 'optimizer persistent'),
        ('How should I assign credit?', 'correctness component'),
        ('Which candidate would you recommend?', 'answer checkpoint'),
        ('Where do I look for changes made?', 'revision audit'),
        ('What about a ticket?', 'booking destination token'),
        ('Who owns the review?', 'case reviewer release approval'),
        ('What counts as a release?', 'book software'),
        ('How do I replace a specialist?', 'model person'),
        ('Which source do I need?', 'cited status'),
    ]:
        yield q,'choice',expected


def verify(site,output):
    client=runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    records=[]
    failures=[]
    for q,kind,terms in controls():
        rows,note=client.search(q)
        scope='question' if kind=='question' else 'comparison'
        ok=note.startswith('No ')==(kind=='question') and all(w in note.lower() for w in terms.split())
        if kind=='comparison':ok=ok and bool(rows)
        if kind=='choice':ok=ok and '?' in note and len({r[2] for r in rows})>=2
        if not ok:failures.append((q,note))
        records.append(dict(q=q,note=note,scope=scope,links=[r[2]for r in rows[:2]]))
    assert len(records)==len({item['q']for item in records})==99
    print(len(records),'probes,',len(failures),'failures')
    for q,note in failures:print(q,'=>',note[:110])
    if failures:raise AssertionError('Outcome or action mismatch')
    output.write_text(json.dumps(records,ensure_ascii=False))


if __name__=='__main__':
    verify(Path(sys.argv[1]),Path(sys.argv[2]))
