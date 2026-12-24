"""Assemble the free reader from a complete, validated public Quarto tree.

No private installation, historical reader packs or live services are inputs.
The browser, offline reader and local tools share one logical directory.
"""
from pathlib import Path
import argparse
import re
import sys
from urllib.parse import urlsplit

import assemble as book
import offline_pages

ROOT = Path(__file__).resolve().parents[1]
BASE = urlsplit(book.PUBLIC).path
PREFIX = BASE.rstrip('/')
sys.path.insert(0, str(ROOT / 'scripts'))
from build_tested_site_bundle import build_manifest


def policy():
    return dict(mode='pages', canonical=book.PUBLIC, base=BASE, index=True,
                robots='Sitemap: '+book.PUBLIC+'sitemap.xml\n')


def prepare(src, root, revision, originals):
    out = root/'explore'
    release = book.read(out/'release.json')
    book.save(out/'release.json', dict(release, access='public'))
    offline_pages.landing(out,revision,release['frontend'])
    for path in (root/'index.html', root/'latest/index.html', out/'about/index.html', out/'agents/index.html'):
        doc = path.read_text()
        link = '<p><a href="/explore/offline/">Download for offline reading</a></p>'
        if path.parent.name in ('agents','about'):
            doc = doc.replace('</h1>', '</h1>'+link, 1)
        else:
            doc = doc.replace('</footer>',link+'</footer>',1)
        path.write_text(doc)
    # Bind the old reading record fingerprints to the same integrity tree as
    # current citations. No saved data or previous manuscripts are bundled.
    index = book.read(out/'citation-index.json')
    old = book.read(book.HERE/'transfer-v33.json')
    book.require(len(old['rows']) == 4258, 'Incomplete transfer fingerprints')
    index['transfer'] = old['book']
    index['transfers'] = []
    # Load fingerprints on demand, one source edition at a time. Keep them
    # inside the citation integrity tree, separate from contemporary evidence.
    for path in sorted((book.HERE/'transfers').glob('*.json')):
        edition = book.read(path)
        book.require(set(edition)=={'book','format','releases','hashes'} and
                     re.fullmatch('[a-f0-9]{40}',path.stem) and edition['book']==path.stem and
                     edition['format'] in ('location','display','passage') and
                     edition['hashes']==sorted(set(edition['hashes'])) and
                     edition['releases'] and edition['hashes'] and
                     all(re.fullmatch('[a-f0-9]{64}',s) for s in edition['releases']+edition['hashes']),
                     'Invalid transfer table '+path.name)
        index['transfers'].append(path.stem)
        book.save(out/('citations/transfer-'+path.name),dict(book=revision, previous=edition))
    book.save(out/'citations/transfer.json', dict(book=revision, previous=old))
    book.save(out/'citation-index.json', index)
    page = out/'backup/index.html'
    doc = page.read_text()
    intro = ('<p>Choose a saved JSON file from this or an earlier edition. '
             'The browser checks it locally. Keep the original and review any rejected items. '
             'An older bookmark may identify only a heading. Verify the passage before quoting it.</p>')
    heading = '<h2>Restore from a file</h2>'
    book.require(doc.count(heading)==1, 'Check backup instructions')
    page.write_text(doc.replace(heading, heading+intro))
    page = out/'agents/index.html'
    doc = page.read_text().replace('In the installed app,', 'With the local client,')
    doc = doc.replace('If sign-in expires use the normal reconnect action or the offline client. ', '')
    doc = doc.replace('The local JSON-RPC client and installed app offer', 'The local JSON-RPC client offers')
    doc = doc.replace('The connected edition may be older. ', '')
    doc = doc.replace('A connected Site can offer the same calls at <code>/mcp</code>. Authentication is separate from the book client.',
                      'All seven operations run on your machine. This static website has no server endpoint.')
    doc = doc.replace('Use the command below offline or call <code>inspect_claim</code> with the same ID and revision through an authenticated connection.',
                      'Choose <code>inspect_claim</code> above or repeat the request in the compact edition.')
    # The older Python reader needs the full product tree. Never direct
    # someone with the compact ZIP to files excluded from that edition.
    start = doc.index('<p><a href="/explore/read_book.py" download>')
    end = doc.index('<h2>Check a claim before citing it</h2>', start)
    doc = doc[:start] + doc[end:]
    start = doc.index('<h2>Resume an investigation</h2>')
    end = doc.index('<p>Search here accepts', start)
    doc = doc[:start] + ('''<h2>Resume an investigation</h2>
<p>Keep a <a href="/explore/backup/">private backup</a> of your notebook. To check a citation offline, use the passage operation with its original revision and ID. Compare the returned excerpt with your saved text. Keep the original if they disagree.</p>
<details><summary>Working with a full publication build?</summary>
<p>Two additional Python tools need the complete tested site directory, including its manifest and evidence products. They are separate from the compact download. Use <a href="/explore/read_book.py" download>read_book.py</a> for the publication index and <a href="/explore/open_packet.py" download>open_packet.py</a> for an exported public context packet. Check the manifest digest independently before opening a packet. Never send your private backup.</p></details>''') + doc[end:]
    doc = doc.replace('The book client searches the canonical publication. The file client adds this edition’s directory. ', '')
    doc = doc.replace('Use the <a download href="/explore/lookup.py">standard-library client</a> from this edition.',
                      'The compact download includes a <a download href="/explore/lookup.py">Python client</a>. From its extracted folder, use Python 3.11 or later.')
    doc = doc.replace(' or supply an HTTP root in place of the directory.', '.')
    doc = doc.replace('in this edition run <code>python3', 'in the extracted compact edition run <code>python3')
    heading='<h1>Verify one answer</h1>'
    book.require(doc.count(heading)==1,'Check public agent entry')
    panel=(book.HERE/'operations.html').read_text()
    page.write_text(doc.replace(heading,heading+panel,1).replace('complete local Site tree','local book directory'))
    # Index the final HTML, including the agent forms and offline download.
    import island
    island.install(out, originals, revision, release['frontend'], public=True)
    # The original front page is retained inside the reader. Restore public
    # discovery on the landing page and keep one canonical address per page.
    for path in [root/'index.html',root/'latest/index.html',*out.rglob('*.html')]:
        name = path.relative_to(root).as_posix().removeprefix('latest/')
        doc = path.read_text()
        if name not in ('explore/notebook/index.html','explore/backup/index.html','explore/move/index.html'):
            doc = doc.replace('<meta name="robots" content="noindex,nofollow">','')
        if 'rel="canonical"' not in doc:
            url = book.PUBLIC+name.removesuffix('index.html')
            doc = doc.replace('</head>', f'<link rel="canonical" href="{url}"></head>',1)
        path.write_text(doc)
    complete_sitemap(root)


def complete_sitemap(root):
    """Expose the final reader and product pages alongside the Quarto books."""
    from xml.etree import ElementTree as ET
    from html import escape

    path = root/'sitemap.xml'
    listed = {loc.text for loc in ET.parse(path).iterfind('.//{*}loc')}
    urls = set()
    for page in root.rglob('*.html'):
        if page.relative_to(root).parts[0]=='latest':
            continue
        head = page.read_text().split('</head>',1)[0]
        if 'noindex' in head or 'http-equiv="refresh"' in head:
            continue
        link = re.search(r'<link rel="canonical" href="([^"]+)"', head)
        if link and link[1].startswith(book.PUBLIC):
            urls.add(link[1])
    # Keep Quarto's timestamps and separate volume feeds. The front page
    # advertises the directory URL, so avoid adding a second home entry.
    urls.discard(book.PUBLIC)
    extra = ''.join(f'  <url><loc>{escape(url)}</loc></url>\n' for url in sorted(urls-listed))
    original = path.read_text()
    book.require(original.count('</urlset>')==1, 'Review sitemap format')
    for prefix in (root,root/'latest'):
        (prefix/'sitemap.xml').write_text(original.replace('</urlset>', extra+'</urlset>'))


# Rebase navigation attributes only. Leave examples, frozen citations and
# original machine inputs unchanged. Static links work with scripts disabled.
# A root-level page can use a bare explore/ path. Its identical latest/
# copy must also load the shared reader assets from the project root.
LINK = re.compile(r"""(<[a-zA-Z][^<>]*?\s(?:href|src|poster|action|formaction)=["'])(/(?!/)|(?:\.\.?/)*(?=explore/))""",re.I)


def mount(root):
    for path in root.rglob('*.html'):
        doc = path.read_text()
        doc = LINK.sub(lambda m:m[1]+BASE,doc)
        marker = '<meta name="book-revision"'
        doc = doc.replace(marker, f'<meta name="book-root" content="{PREFIX}">'+marker,1)
        path.write_text(doc)


def delivery(src, root, revision):
    for prefix in ('','latest'):
        index = root/prefix/'agent-index.json'
        info = book.read(index)
        info['delivery']['operations'] = dict(
            directory='explore/operations.json', browser='explore/agents/#try-tools',
            client='explore/research.cjs', command='node explore/research.cjs . < request.json',
            transport='local-stdin', path_base=book.PUBLIC)
        book.save(index,info)
        llms = root/prefix/'llms.txt'
        # Keep the original book guidance and use the public project prefix
        # for both the root and the latest/ alias.
        original = (src/'llms.txt').read_text()
        header = '# The ASI Stack\n'
        book.require(original.startswith(header), 'Check the public agent introduction')
        intro = (f'\n[Seven local research operations]({BASE}explore/operations.json) · '
                 f'[Interactive examples]({BASE}explore/agents/#try-tools)\n\n'
                 f'Use the [publication reader]({BASE}explore/read_book.py) with '
                 f'`--base {book.PUBLIC}` or run it from the root of a full publication build. '
                 f'Check the [delivery fields]({BASE}agent-index.json) and preserve the cited revision.\n')
        llms.write_text(header+intro+original[len(header):])

    import subprocess, json
    client=root/'explore/research.cjs'
    req=dict(jsonrpc='2.0',id=1,method='tools/list')
    result=json.loads(subprocess.check_output(['node',str(client),str(root)],input=book.encode(req)))
    tools=result['result']['tools']
    book.require(len(tools)==7,'Unexpected tool inventory')
    book.save(root/'explore/operations.json',dict(
        book=revision, base=book.PUBLIC, transport='local-stdin', tools=tools,
        client='explore/research.cjs',sha256=book.sha(client.read_bytes()),
        command='node explore/research.cjs . < request.json',
        example=dict(jsonrpc='2.0',id=1,method='tools/call',params=dict(
            name='search',arguments=dict(query='asi-is-a-stack-not-a-model#core-claim')))))

    offline_pages.build(root,revision)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--allow-local',action='store_true')
    args = parser.parse_args()
    src, dest = args.source.absolute(),args.output.absolute()
    book.require(not dest.exists() and src not in dest.parents,'Use a new directory outside the input')
    manifest = build_manifest(src,allow_local=args.allow_local)
    book.BOOK = manifest['source_commit']
    book.require(book.read(src/'agent-index.json')['source_commit']==book.BOOK,'Mixed inputs')
    book.build(src,dest,manifest,reading=True,pages_site=True)


if __name__ == '__main__':
    main()
