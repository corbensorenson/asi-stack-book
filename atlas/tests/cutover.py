"""Offline cutover rehearsal. Does not publish, edit either site or follow URLs."""
import csv
import hashlib
import html
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote

PAGES = 'https://corbensorenson.github.io/asi-stack-book/'
SITE = 'https://the-asi-stack.corben-workmail.chatgpt.site/'


def move(path):
    """Visible human handoff. Preserve the client-only fragment and encoded query."""
    target = SITE + quote(path, safe='/')
    return f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="robots" content="noindex"><meta name="referrer" content="no-referrer">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>The ASI Stack has moved</title>
<main><h1>The ASI Stack has moved</h1>
<p><a id="book" href="{html.escape(target)}">Continue to this page in the new edition</a></p>
<p>If scripts are off, copy the part of your address starting with ? or # to the new link.</p></main>
<script>
const link=document.getElementById('book'), target=new URL(link.href);
target.search=location.search;
target.hash=location.hash;
link.href=target.href;
location.replace(target.href);
</script></html>'''


def rehearse(bundle, candidate, out):
    source = json.loads((bundle/'tested-site-bundle.json').read_bytes())
    release = json.loads((candidate/'candidate.json').read_bytes())
    site = candidate/'site'
    assert release['book'] == source['source_commit']
    assert release['book_pin'] == hashlib.sha256((bundle/'tested-site-bundle.json').read_bytes()).hexdigest()
    manifest = json.loads((site/'explore/manifest.json').read_bytes())
    assert manifest['release']['search'] == 'literal-and-identifiers'
    assert manifest['release']['canonical'] == PAGES
    assert manifest['release']['access'] == 'owner-only'
    assert b'Disallow: /' in (site/'robots.txt').read_bytes()
    assert hashlib.sha256((site/'explore/manifest.json').read_bytes()).hexdigest() == release['manifest']
    out.mkdir(exist_ok=False)
    counts = {'human':0, 'keep_bytes':0}
    with (out/'bridge.csv').open('w') as f:
        writer = csv.writer(f)
        writer.writerow(['path','action','source_sha256','tested_payload_sha256','new_edition_sha256'])
        for row in source['site']['files']:
            key = row['path']
            assert not Path(key).is_absolute() and '..' not in Path(key).parts and '\\' not in key
            original = (bundle/'site'/key).read_bytes()
            assert hashlib.sha256(original).hexdigest() == row['sha256']
            new = hashlib.sha256((site/key).read_bytes()).hexdigest()
            assert manifest['files'][key][0] == new
            if key.endswith('.html') and not key.removeprefix('latest/').startswith('versions/'):
                action = 'human'
                payload = move(key).encode()
                assert SITE.encode() in payload and b'location.hash' in payload
                if key in ('index.html','reader/first-lesson.html','architecture/index.html',
                           'latest/reader/quickstart.html','chapters/asi-is-a-stack-not-a-model.html'):
                    file = out/'samples'/key
                    file.parent.mkdir(exist_ok=True, parents=True)
                    file.write_bytes(payload)
            else:
                # Keep byte-serving paths on Pages, including non-browser clients.
                action = 'keep_bytes'
                payload = original
            counts[action] += 1
            writer.writerow([key,action,row['sha256'],hashlib.sha256(payload).hexdigest(),new])
    print(counts)
    projected = 0
    for key in ('sitemap.xml','explore/collections.xml','reader/sitemap.xml','papers/sitemap.xml'):
        if not (site/key).is_file():continue
        data = (site/key).read_text().replace(PAGES, SITE)
        for loc in re.findall(r'<loc>(.*?)</loc>',data):
            assert loc.startswith(SITE),loc
            path = loc.removeprefix(SITE).split('#')[0]
            if not path or path.endswith('/'):path += 'index.html'
            assert (site/path).is_file(),path
            projected += 1
    print('Projected sitemap destinations',projected)
    assert projected


if __name__ == '__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    rehearse(*map(Path,sys.argv[1:]))
