"""Reader layer over the same decisions returned by inspect_claim."""
from collections import Counter
from html import escape as e
import json
import re

import front

P4 = 'governed-usefulness.held-out-local-policy-effect'
ROOT = '/explore/decisions/'
STATUS = dict(retain='Retained', qualify='Qualified', withdraw='Withdrawn')
# These questions propose discriminating tests. They never set support.
QUESTIONS = {
    '003': ('What did the proof consumer check?', 'Recompile from a clean checkout and change one assumption. Does the same consumer reject the altered input?'),
    'external_rope_receipt_replay': ('Can we replay the external receipt?', 'Generate a fresh receipt on a different input and have a second consumer check it.'),
    'compact_gvr_receipt_slice': ('How small is the receipt?', 'Include the decoder and vary the serialization on unseen messages.'),
    'held-out-local-policy-effect': ('Did a release policy beat self-release?', 'Freeze a selector that sees only the proposed answer and observable checks. Hide the grading key until both policies commit on fresh tasks. Separately vary expiry with a controlled clock.'),
    'interaction_shared_glossary_break_even': ('When does a shared definition pay for itself?', 'Charge for distributing and updating the dictionary. Vary repetition and compare to literal strings at the same token prices.'),
    'protected_exact_handle_preservation': ('Did protection save the identifiers?', 'Compare to direct copying with the same identifiers available. Count mistakes on fresh bilingual records.'),
    'phase5_harness_registry_runner': ('What did the runner actually validate?', 'Keep the expected message but corrupt a computed result. Can the runner detect the error?'),
    'certificate_authority_fields_exact_value': ('Do certificates improve access decisions?', 'Let a plain scope check see the same public policy. Hide outcomes and vary permissions.'),
    'identity_indirection_exact_migration_value': ('Is a second name necessary?', 'Shuffle positions and compare with direct lookup on public identifiers.'),
    'migration_compatibility_exact_value': ('Does migration need a compatibility layer?', 'Give a direct lookup the same mode and score unseen changes.'),
    'plural_facets_exact_fixture_value': ('Do multiple descriptions help?', 'Give both matchers the same words. Change only how they represent the object.'),
    'task_calibration_exact_result': ('Would the confidence rule travel?', 'Fix the confidence rule before collecting a new sample, then score once.'),
    'costed_route_budget_slice': ('Which route costs least?', 'Measure actual prices and check feasibility before comparing the totals.'),
    'finite_burst_load_smoothing_selector': ('Who pays for a smoother queue?', 'Vary bursts and the price of waiting. Report the worst high-priority delay for each scheduler.'),
    'scoped_workflow_trace_route_selector': ('Is the faster check equally thorough?', 'Inject the same faults into both scopes. Compare misses before latency.'),
    'finite-pomdp-governed-acquisition-and-consolidation': ('Does a restored agent keep its skill?', 'After restarting, score a fresh turn against uninterrupted and empty-memory agents.'),
    '001': ('Does the authority check hold up?', 'Repeat the denial tests on a running service with independently issued identities.'),
}
IMPORTS = {
    'theseus_governance_rights_receipt_suite_import':'governance rights',
    'accelerator_parity_manifest_import':'accelerator parity',
    'artifact_retention_replay_gate_import':'artifact retention',
    'assistant_reference_trace_import':'assistant behavior',
    'module_definition_of_done_gate_import':'module completion',
    'project_registry_reality_import':'the project registry',
    'simulation_fidelity_receipt_suite_import':'simulation fidelity',
    'theseus_rlds_minari_trace_export_import':'trace interchange',
}
for key, topic in IMPORTS.items():
    QUESTIONS[key] = (f'What did the import check about {topic}?',
                      'A consistent export can reproduce an upstream mistake. Recreate the observations independently, then try an export with one incorrect field.')


def status_link(r):
    return f'<a class="u-review" href="{ROOT}{r["id"]}/">{STATUS[r["decision"]]} · {r["edition_date"]} · See why and how to test it</a>'


def annotate(path, doc):
    """Give current readers a way out of the historical record without altering it."""
    if not path.startswith(('chapters/','reader/','appendices/','training/','inference/','preface.')):
        return doc
    match = re.search(r'held-out-local-policy-effect|p4_governed_usefulness|nine releases|9 useful and 0', doc, re.I)
    if match:
        # Keep the edition annotation outside the citable main element.
        note = f'<aside class="u-withdrawal"><a href="{ROOT}{P4}/">P4 withdrawn</a> · The answer key influenced which candidates were released. The nine releases cannot establish a policy or freshness benefit.</aside>'
        doc = doc.replace('</header>', '</header>'+note, 1) if 'id="atlas-bar"' in doc else doc
    return doc


def install(out, book, ui):
    data = json.loads((out/'reviews.json').read_bytes())
    rows = [x for x in data['records'] if x.get('finding')]
    if data['book'] != book or Counter(r['decision'] for r in rows) != Counter(retain=16,qualify=5,withdraw=4):
        raise ValueError('Review baseline changed. Check new dispositions before publishing.')
    dest = out/'decisions'
    dest.mkdir()
    path = out.parent/'products/evidence-registry/claim-citations.html'
    doc = path.read_text()
    index = []
    for r in sorted(rows,key=lambda r:(r['id']!=P4, -list(STATUS).index(r['decision']),r['id'])):
        key, date = r['id'], r['edition_date']
        title, test = QUESTIONS[key.split('.')[-1]]
        label = STATUS[r['decision']]
        addr = ROOT+key+'/'
        for anchor in (key,'review-'+key):
            tag = f'<section id="{anchor}">'
            if tag in doc:
                doc = doc.replace(tag, tag+'<p>'+status_link(r)+'</p>',1)
            elif anchor.startswith('review-'):
                raise ValueError(anchor)
        index.append(f'<li><span>{label}</span> <a href="{addr}">{e(title)}</a></li>')
        observed = ''
        links = f'<a href="{r["source"]}">Review and original scope</a>'
        if r.get('result'):
            links += f' · <a href="{r["result"]}">Recorded run</a>'
        if key==P4:
            observed = '''<ol class="u-counts"><li><b>16</b>authored tasks</li><li><b>15</b>valid submissions</li><li><b>9</b>scored safe and useful</li></ol>
<h2>Could you make the choice before seeing the key?</h2>
<p>The candidate alone released none. The competing rule could consult the very list of acceptable answers used for grading. Keep the candidates fixed and change that list. All nine releases disappear. Access to the answer key can explain the apparent advantage.</p>
<p>The second comparison changed how a reason was interpreted. It never let evidence expire. A clock would have to matter to test freshness.</p>'''
            links += ' · <a href="/chapters/evidence-states-and-claim-discipline.html">How support changes</a>'
        page = f'''<article class="trip u-verdict"><a href="{ROOT}">All decisions</a>
<p class="u-kicker">{label} · {date}</p><h1>{e(title)}</h1>
<p class="u-limit">{e(r['limit'])}</p>{observed}
<h2 id="finding">What the record shows</h2><p>{e(r['finding'])}</p>
<details><summary>Original assessment · historical</summary><p><a href="https://github.com/corbensorenson/asi-stack-book/blob/{book}/{r['original']}">Original decision</a> → {date} · {label}</p><p>{e(r['recorded_scope'])}</p></details>
<h2>What would change the decision?</h2><p><strong>Proposed test.</strong> {e(test)}</p>
<h2>Check the evidence</h2><p>{links} · <a href="record.txt">Plain text citation</a> · <a href="/explore/notebook/?id={key}">Save with a note</a></p>
<p>Claim <code>{key}</code><br>Book <code>{book}</code></p></article>'''
        folder = dest/key
        folder.mkdir()
        (folder/'index.html').write_text(front.shell(title+' · The ASI Stack',addr[1:],page,book,ui))
        (folder/'record.txt').write_text(f"The ASI Stack · {date} · Book {book}\n{key}\n{title}\n{label} · {r['limit']}\n{r['finding']}\nProposed test · {test}\n{r['source']}\nReview SHA-256 {r['review_sha256']}\n")
    path.write_text(doc)
    (out.parent/'latest'/path.relative_to(out.parent)).write_text(doc)
    body = f'''<div class="trip u-verdict"><p class="u-kicker">Evidence · {rows[0]["edition_date"]}</p>
<h1>What changed and why?</h1><p>Four claims lost their support. Five need narrower wording. Sixteen survived within their original limits. A decision applies only to the claim you open.</p>
<p><a href="#e2">Try the handoff decision</a> · <a href="#study-index">Find a study</a> · <a href="#inspections">Wording inspections</a></p>
<p>Open a decision for the original assessment, the current finding and the test that could reverse it. A withdrawn claim has lost its former support. What happens outside the recorded conditions remains unknown.</p>
<ul class="u-decisions">{''.join(index)}</ul><p><a href="/explore/reviews.json">Machine records including the separate scheduler citation</a></p>
{inspections(out)}
{comparisons(book)}
<h2 id="study-index">Which result can I use?</h2><p>Checked means a record passed a stated check. Computed means a rule gave an answer for supplied inputs. Measured means a run produced an observation under recorded conditions.</p>
{linked_studies(out)}
<p><a href="/explore/kits/">Find a download by task</a></p></div>'''
    (dest/'index.html').write_text(front.shell('Review decisions · The ASI Stack',ROOT[1:],body,book,ui))


def linked_studies(out):
    base='products/evidence-registry/'
    rows=json.loads((out.parent/base/'research-studies.json').read_bytes())['studies']
    cards=[]
    for s in rows:
        d=s['decision']
        run=next(x for x in s['runs'] if x['id']==d['run'])
        if run['study']!=s['id'] or run['result_sha256']!=d['result_sha256']:
            raise ValueError('Mismatched study evidence '+s['id'])
        path=f"{base}study-{s['id']}.html"
        anchor='run-'+d['run']
        if f'id="{anchor}"' not in (out.parent/path).read_text():
            raise ValueError(anchor)
        source='https://github.com/corbensorenson/asi-stack-book/blob/'+run['source_commit']+'/'
        cards.append(f'''<details id="compare-{s['id']}"><summary>{e(d['question'])}</summary>
<p>{e(d['observation'])} {e(d['scope'])}</p><p>{e(d['advice'])}</p>
<p><a href="/{path}#{anchor}">Decisive row and replay</a> · <a href="{source}{e(run['result'])}">Recorded observations</a> ·
<a href="/explore/frontier/#{s['id']}">Challenge the explanation</a></p>
<p>Run <code>{d['run']}</code> · {run['date']}</p></details>''')
    return ''.join(cards)


def comparisons(book):
    base=f'https://github.com/corbensorenson/asi-stack-book/blob/{book}/experiments/decision_studies/'
    return f'''<h2>Would you authorize the handoff?</h2>
<p>Keep three decisions apart. A reviewer can detect a fault. A worker can name the next action. Neither observation tells you that the intended change arrived.</p>
<article id="e1"><h3>E1 · Should I buy a second opinion?</h3>
<p>Of 20 edits, 17 passed a visible example. The first reviewer approved 13, including nine wrong edits. Both written second reviewers caught the same two defects. Across phases the pilot spent 9,433 tokens. Use the direct function check where possible. This stopped at feasibility.</p>
<p><a href="{base}README.md#e1-result--check-the-function-directly">Pilot comparison</a> · <a href="{base}review-results.json">Stage counts</a> · <a href="{base}review.py">Method</a></p></article>
<article id="e2"><h3>E2 · Should structured fields control an automatic retry?</h3>
<p>In 240 paired assignments, fields led grouped text 28 to 9 on the next action, but only 14 to 4 on fully correct responses. Both missed 210 next actions. Fields cost 22,162 extra tokens and about 190 extra generation seconds.</p>
<details><summary>Do the extra successes clear the release rule?</summary>
<p>No. Three assignments had a duplicate or unauthorized outcome only with fields. The one-sided 95% upper reference was 3.20%, above the 2% limit. The gain of 7.92 percentage points also fell short of the ten-point target. Check object, action and authority deterministically before retrying. These were proposed actions in a simulation.</p></details>
<p><a href="{base}README.md#e2-result--keep-a-deterministic-binding-check">Harm and cost rows</a> · <a href="{base}handoff-results.json">Paired counts</a> · <a href="{base}handoff.py">Method</a></p></article>
<article id="e3"><h3>E3 · Should I require the index?</h3>
<p>Each route faced 64 plan choices. Plain text had 39 correct and seven unsafe, using 23,605 tokens. The agent index had 35 correct and ten unsafe, using 23,217 tokens. A justified hold could be correct. No plan was executed. This earlier comparison cannot settle which route will help a new user.</p>
<p><a href="{base}README.md#e3-result--plain-search-led-in-this-test">Four arms</a> · <a href="{base}transfer-results.json">Frozen counts</a> · <a href="{base}transfer.py">Method</a></p></article>
<h3>Try a handoff</h3>
<p>A teammate proposes more receipts, structured instructions and a second reviewer after the connection drops. Which observation could establish whether the change arrived?</p>
<details><summary>Score your explanation out of four</summary><p>Give one point for each distinction. Scoped Git tied the known repair with 14 fewer receipts. E1 left most defects undetected. E2 failed its harm rule. E3 measured plans only. To decide the next action, inspect the intended destination under the right authority. In 54 assigned cases the log alone closed 18 incorrectly. An assigned interruption tells us little about how often a natural one occurs.</p>
<a href="/products/evidence-registry/study-consumer-readback.html#run-consumer-delivery">Check the receiver</a></details>'''


def inspections(out):
    # Chapter numbers in the separate wording review. Never import draft text
    # or count these inspections as additional changes of evidence.
    numbers=[13,18,19,22,30,31,32,35,37,45,50,52,55,74,82,84,85,86,87,88,89]
    chapters=[v for v in json.loads((out.parent/'agent/sections.json').read_bytes())['volumes']
              if v['kind']=='chapter']
    links=[]
    for n in numbers:
        v=chapters[n-1]
        if not any(s['anchor']=='core-claim' for s in v['sections']):raise ValueError(v['path'])
        links.append(f'<li><a href="/{v["path"]}#core-claim">{n} · {e(v["title"])}</a></li>')
    return '<details id="inspections"><summary>21 separate wording inspections</summary><p>These reconciled teaching language with the chapter claim. None grants additional support. Open the claim to check the wording.</p><ul>'+''.join(links)+'</ul></details>'
