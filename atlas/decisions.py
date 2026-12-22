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
<h2>What the record shows</h2><p>{e(r['finding'])}</p>
<details><summary>Original assessment · historical</summary><p>{e(r['recorded_scope'])}</p></details>
<h2>What would change the decision?</h2><p><strong>Proposed test.</strong> {e(test)}</p>
<h2>Check the evidence</h2><p>{links} · <a href="record.txt">Plain text citation</a></p>
<p>Claim <code>{key}</code><br>Book <code>{book}</code></p></article>'''
        folder = dest/key
        folder.mkdir()
        (folder/'index.html').write_text(front.shell(title+' · The ASI Stack',addr[1:],page,book,ui))
        (folder/'record.txt').write_text(f"The ASI Stack · {date} · Book {book}\n{key}\n{title}\n{label} · {r['limit']}\n{r['finding']}\nProposed test · {test}\n{r['source']}\nReview SHA-256 {r['review_sha256']}\n")
    path.write_text(doc)
    (out.parent/'latest'/path.relative_to(out.parent)).write_text(doc)
    body = f'''<div class="trip u-verdict"><p class="u-kicker">Evidence · {rows[0]["edition_date"]}</p>
<h1>What changed and why?</h1><p>Four claims lost their support. Five need narrower wording. Sixteen survived within their original limits. A decision applies only to the claim you open.</p>
<ul class="u-decisions">{''.join(index)}</ul><p><a href="/explore/reviews.json">Machine records including the separate scheduler citation</a></p></div>'''
    (dest/'index.html').write_text(front.shell('Review decisions · The ASI Stack',ROOT[1:],body,book,ui))
