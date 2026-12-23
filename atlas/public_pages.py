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


def prepare(src, root, revision):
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
    book.save(out/'citations/transfer.json', dict(book=revision, previous=old))
    index['transfer'] = old['book']
    book.save(out/'citation-index.json', index)
    page = out/'backup/index.html'
    doc = page.read_text()
    intro = ('<section><h2>Bring your reading here</h2>'
             '<p>In the previous reader, open Backup and export your private file. '
             'Choose it below and review the counts before merging. The file stays in your browser. '
             'Check the imported notes and passages before removing the original. '
             'Keep a copy outside this browser. Clearing site data erases local work.</p></section>')
    page.write_text(doc.replace('<h2>',intro+'<h2>',1))
    page = out/'agents/index.html'
    doc = page.read_text().replace('In the installed app,', 'With the local client,')
    doc = doc.replace('If sign-in expires use the normal reconnect action or the offline client. ', '')
    doc = doc.replace('The local JSON-RPC client and installed app offer', 'The local JSON-RPC client offers')
    doc = doc.replace('The connected edition may be older. ', '')
    doc = doc.replace('A connected Site can offer the same calls at <code>/mcp</code>. Authentication is separate from the book client.',
                      'All seven operations run on your machine. This static website has no server endpoint.')
    heading='<h1>Verify one answer</h1>'
    book.require(doc.count(heading)==1,'Check public agent entry')
    panel=(book.HERE/'operations.html').read_text()
    page.write_text(doc.replace(heading,heading+panel,1).replace('complete local Site tree','local book directory'))
    # The original front page is retained inside the reader. Restore public
    # discovery on the landing page and keep one canonical address per page.
    for path in [root/'index.html',root/'latest/index.html',*out.rglob('*/index.html'),out/'index.html']:
        name = path.relative_to(root).as_posix().removeprefix('latest/')
        doc = path.read_text()
        if name not in ('explore/notebook/index.html','explore/backup/index.html','explore/move/index.html'):
            doc = doc.replace('<meta name="robots" content="noindex,nofollow">','')
        if 'rel="canonical"' not in doc:
            url = book.PUBLIC+name.removesuffix('index.html')
            doc = doc.replace('</head>', f'<link rel="canonical" href="{url}"></head>',1)
        path.write_text(doc)


# Rebase navigation attributes only. Leave examples, frozen citations and
# original machine inputs unchanged. Static links work with scripts disabled.
LINK = re.compile(r"""(<[a-zA-Z][^<>]*?\s(?:href|src|poster|action|formaction)=["'])(/(?!/)|(?:\.\./)+(?=explore/))""",re.I)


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
        llms.write_text(llms.read_text().replace('# The ASI Stack\n', '# The ASI Stack\n\n[Seven local research operations]('+BASE+'explore/operations.json) · [Interactive examples]('+BASE+'explore/agents/#try-tools)\n',1).replace('](/explore/read_book.py)',']('+BASE+'explore/read_book.py)')
                        .replace('](/agent-index.json)',']('+BASE+'agent-index.json)'))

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
