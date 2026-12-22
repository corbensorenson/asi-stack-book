"""Make reviewed non-core claims addressable without changing their support."""
import sys
from pathlib import Path

REGISTRY = 'products/evidence-registry/'
PAGE = '/' + REGISTRY + 'claim-citations.html#'


def records(site):
    # Compare to the same reviewed events an offline reader can reconstruct.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
    try:
        import current_support as support
        from book_knowledge_graph import claim_citations
    finally:
        sys.path.pop(0)
    review = support.current_support()
    root = site / REGISTRY
    if support.load((root/'support-review.json').read_bytes()) != review:
        raise ValueError('Support review does not match accepted events')
    citations = support.load((root/'claim-citations.json').read_bytes())
    if citations != list(claim_citations(support.read_file)):
        raise ValueError('Citations differ from the seven selected decisions')
    selected = {}
    for row in citations:
        key = row['id']
        view = review.get(key)
        if (key in selected or row.get('review') != view or '/'+row['url'] != PAGE+key
            or (view and (row['state'], row['decision'], row['transition_id'], row['recorded_state']) !=
                (view['effective'], view['decision'], view['event'], view['recorded']))
            or (not view and row['decision'] != 'no_change')):
            raise ValueError('Inconsistent citation '+key)
        selected[key] = row
    page = (root/'claim-citations.html').read_text()
    for key in sorted(review.keys() | selected.keys()):
        view, citation = review.get(key), selected.get(key)
        anchor = 'review-'+key if view else key
        if page.count('id="'+anchor+'"') != 1:
            raise ValueError('Missing or ambiguous review '+key)
        item = dict(id=key, source=PAGE+anchor, claim=citation['proposition'] if citation else key,
                    state=view['effective'] if view else citation['state'],
                    decision=view['decision'] if view else citation['decision'],
                    limit=view['scope'] if view else '. '.join(citation['limits']),
                    event=view['event'] if view else citation['transition_id'],
                    original=view['original'] if view else citation['transition'],
                    next='Check the original decision and current limits before citing this claim.')
        if view:
            item.update(finding=view['reason'], recorded=view['recorded'],
                        recorded_scope=view['recorded_scope'], evidence=view['evidence'],
                        evidence_sha256=view['evidence_sha256'], original_sha256=view['sha256'],
                        review_sha256=view['review_sha256'], edition_date=view['edition'])
        if citation:
            item.update(citation='/'+citation['url'], result='/'+REGISTRY+'artifacts/'+citation['run'],
                        result_sha256=citation['run_sha256'])
        yield item


def install(out, save, book, put, directory):
    data = list(records(out.parent))
    indexed = {}
    existing = {i: (name, path, kind) for i, name, path, kind, *_ in directory}
    for item in data:
        key, event = item['id'], item['event']
        row = ['claim:'+key, item['decision']+' · '+key, item['source'],
               'Claim', item['limit'], 'inspect_claim']
        if row[0] in existing:
            name, path, kind = existing[row[0]]
            if kind != 'Claim' or not path.startswith('/'+REGISTRY+'knowledge-graph/'):
                raise ValueError('Conflicting claim identifier '+key)
            item.update(graph=path, title=name)
            put(name, row)
            put(path, row)
        indexed[row[0]] = row
        for alias in (key, 'claim:'+key, event, 'transition:'+event, item['original']):
            put(alias, row)
        for address in {item['source'], item.get('citation', item['source'])}:
            put(address, row)
            put('https://corbensorenson.github.io/asi-stack-book'+address,row)
    save(out/'reviews.json',dict(book=book,records=data))
    return indexed
