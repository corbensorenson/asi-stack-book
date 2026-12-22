"""Search visible results and review decisions without promoting their claims."""
from collections import Counter, defaultdict
import math
from addresses import shard
from lexicon import GROUPS, LANDINGS, Quickstart, source_terms, triple


class Results(Quickstart):
    # A closed disclosure can contain the withdrawn wording of a claim.
    excluded = (*Quickstart.excluded, 'details')


def sections(site):
    root = site / 'products/evidence-registry'
    for path in [root / 'claim-citations.html', *sorted(root.glob('study-*.html'))]:
        page = path.read_text()
        for anchor, parts in Results(page).blocks.items():
            ident = 'registry:' + path.stem + '#' + anchor
            if page.count('id="' + anchor + '"') != 1 or len(ident) > 320:
                raise ValueError('Ambiguous evidence section ' + ident)
            url = '/' + path.relative_to(site).as_posix() + '#' + anchor
            subject = path.stem.removeprefix('study-').replace('-', ' ')
            title = subject.capitalize() + ' · ' + parts[0]
            scope = 'Local study. Check the result, comparator and limits together.'
            if path.stem == 'claim-citations':
                status = parts[1] if anchor.startswith('review-') else 'Citation'
                title = status + ' · ' + parts[0]
                scope = 'Check the current decision before citing the original claim.'
            yield [ident, title, url, 'Evidence passage', scope, 'passage'], parts


def postings(site, chunks):
    # Append after all existing slots. The source URL, never a graph alias,
    # identifies the visible section. The same title may occur in many studies.
    documents = {}
    frequency = Counter()
    start = sum(map(len, chunks.values()))
    # Resolve an exact lexical tie in favor of the run or the present
    # review decision over a general summary or its original citation.
    ordered = sorted(sections(site), key=lambda item: not item[0][2].split('#')[1].startswith(('run-', 'review-')))
    for k, (row, parts) in enumerate(ordered, start):
        chunks[k % LANDINGS].append(row)
        words = source_terms(' '.join(parts))
        counts = Counter(words)
        counts.update(set(source_terms(row[0][9:] + ' ' + parts[0])))
        frequency.update(counts.keys())
        documents[k] = counts, len(words)
    groups = defaultdict(dict)
    for k, (counts, size) in documents.items():
        for word, n in counts.items():
            inverse = math.log1p(len(documents) / frequency[word])
            weight = round(2 * inverse * 2.25 * n / (n + 1.25 * (.45 + .55 * size / 150)))
            bucket = groups[shard(word, GROUPS)]
            bucket[word] = bucket.get(word, '') + triple(32 * k + min(31, weight))
    return groups
