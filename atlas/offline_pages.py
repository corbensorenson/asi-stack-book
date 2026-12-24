"""A script-free reading copy plus the public tools' read-only inputs."""
from collections import Counter
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
NOTICES = ('LICENSE.md', 'NOTICE.md', 'licenses/CC-BY-4.0.txt', 'licenses/Apache-2.0.txt',
           'licensing/research-2026-12.csv')
# Public book projections, never a recursive archive of a checkout or deployment.
DATA = ('words-*.json', 'operations.json', 'lookup.py', 'research.cjs', 'calculator.json', 'downloads.json',
        'claims.json', 'frontier.json', 'reviews.json', 'evidence-*.json',
        'integrity/*.json', 'addresses/*.json', 'citations/*.json', 'records/*.json',
        'sources/*.json', 'guides/*.json')
GROUPS = {'reader':'Reader', 'training':'Training', 'inference':'Inference',
          'chapters':'Technical chapters', 'appendices':'Selected appendices'}
SCOPE = """The ASI Stack · Corben Sorenson
Open index.html in an ordinary browser after extracting the whole folder.
No internet, browser extensions, account or server needed. Use browser Find
within a volume. Canonical addresses are plain text for citation.

This compact edition contains the book's section exports, including both short
courses, four technical appendices and the local tools with their indexes.
Tables and formulas are plain text. For full layout, figures, other appendices,
papers, interactive labs and runnable experiment kits use the public edition.
Replay preparation returns instructions and checksums. The kits are separate.
No saved work, hosted service, third-party papers or model weights are bundled.

For an optional local search, open a terminal in this directory with Node 22+
and run
    node explore/research.cjs . < request.json
See explore/operations.json for inputs. In PowerShell use
    Get-Content -Raw request.json | node explore/research.cjs .
Search accepts questions, quoted phrases, exact identifiers and full titles. The output includes the book
revision. Inspect the cited section before relying on a discovery result.

This is a reading copy of the author's current work with reference metadata.
Existing rights remain with their respective owners. LICENSE.md and NOTICE.md
describe the historical and December grants. Check licensing/research-2026-12.csv
for source paths and individual portions. No blanket rights in this container are granted. See the included license texts for terms.
Compare the download SHA-256 with the public download page before opening.
SHA256SUMS covers every other file. From this folder on macOS run
    shasum -a 256 -c SHA256SUMS
On Linux use sha256sum -c SHA256SUMS. These detect changes, not authorship.
"""
HEADER = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>html{color-scheme:light dark}body{max-width:42em;margin:auto;padding:1.3rem;
font:1.15rem/1.58 Georgia,serif;overflow-wrap:anywhere}h1,h2{line-height:1.2}
nav,small,summary{font:1rem/1.6 system-ui}summary{cursor:pointer}article{border-top:1px solid;
margin-top:2rem}p{white-space:pre-wrap}a:focus{outline:3px solid}li{margin:.5em 0}
@media print{nav,details{display:none}}</style>"""


def page(title, body):
    return HEADER+'<title>'+escape(title)+'</title></head><body><main>'+body+'</main></body></html>'


def landing(out, revision, ui):
    import front
    entry = out/'offline/index.html'
    entry.parent.mkdir()
    body = f"""<article class="trip u-verdict"><p class="u-kicker">Take a copy</p>
<h1>Read without a connection</h1>
<p>Extract the ZIP and open <code>index.html</code>. Use your browser’s Find command inside any volume. No sign-in, server or software installation is needed to read.</p>
<p><a download href="/explore/offline/asi-stack.zip">Download the compact edition · @ZIP_SIZE@ MB</a></p>
<h2>What travels with you?</h2>
<p>Read the 26 units and their guide, 89 technical chapters, both courses and four selected appendices in plain text. Use the seven <a href="/explore/agents/#try-tools">research tools</a> locally with Node 22 or later. The README includes a sample request and verification instructions.</p>
<p>Use the online edition for illustrated pages, full math layout, other appendices, papers, interactive labs and separate experiment kits. To move your own notes, <a href="/explore/backup/">export a private backup</a>.</p>
<h2>Check your copy</h2><p>Compare the ZIP’s SHA-256 digest with the value below. On macOS run <code>shasum -a 256 asi-stack.zip</code>. On Windows run <code>Get-FileHash asi-stack.zip</code> in PowerShell.</p>
<p style="overflow-wrap:anywhere"><code>@ZIP_SHA@</code></p>
<p>Book revision <code>{revision}</code>. The download includes the author’s text, reference records, code and rights notices. <a href="/explore/about/">Existing rights and attribution terms apply.</a></p></article>"""
    entry.write_text(front.shell('Offline reading · The ASI Stack', 'explore/offline/', body, revision, ui))


def build(root, revision):
    out = root/'explore'
    archive = out/'offline/asi-stack.zip'
    catalog = json.loads((root/'agent/sections.json').read_bytes())
    groups = Counter(v['path'].split('/')[0] for v in catalog['volumes'])
    if groups != dict(reader=27, chapters=89, appendices=4, training=9, inference=13) or catalog['source_commit'] != revision:
        raise ValueError('Review changed offline scope')
    links = {key: [] for key in GROUPS}
    sums = {}
    with ZipFile(archive, 'x') as z:
        def add(name, data):
            if name.casefold() in sums or not re.fullmatch(r'[a-zA-Z0-9_./-]+', name) or any(
                    p in ('', '.', '..') for p in name.split('/')):
                raise ValueError(name)
            raw = data.encode() if isinstance(data, str) else data
            info = ZipInfo('ASI-Stack/'+name)
            info.external_attr = 0o100644 << 16
            z.writestr(info, raw, compress_type=ZIP_DEFLATED, compresslevel=6)
            sums[name.casefold()] = sha256(raw).hexdigest()+'  '+name+'\n'

        def copy(name):
            path = root/name
            if path.is_symlink() or root.resolve() not in path.resolve().parents:
                raise ValueError(name)
            data = path.read_bytes()
            add(name, data)
            return data

        for name in NOTICES:
            add(name, (HERE.parent/name).read_bytes())
        add('README.txt', SCOPE+'\nBook revision '+revision+'\n')
        for pattern in DATA:
            files = sorted(out.glob(pattern))
            if not files:
                raise ValueError(pattern)
            for f in files:
                copy(f.relative_to(root).as_posix())
        example = json.loads((out/'operations.json').read_bytes())['example']
        add('request.json', json.dumps(example, indent=2)+'\n')
        copy('agent/sections.json')
        for volume in catalog['volumes']:
            key = volume['id']
            title = escape(volume['title'])
            name = 'read/'+key+'.html'
            group = volume['path'].split('/')[0]
            links[group].append(f'<li><a href="{name}">{title}</a></li>')
            toc, body = [], []
            for section in volume['sections']:
                anchor = section['anchor']
                if section['file'] != f'agent/sections/{key}/{anchor}.json':
                    raise ValueError(section['file'])
                row = json.loads(copy(section['file']))
                if row['source_commit'] != revision or not row['text'].strip():
                    raise ValueError(anchor)
                heading = row['heading']
                text = row['text'].removeprefix(heading).strip()
                toc.append(f'<li><a href="#{escape(anchor)}">{escape(heading)}</a></li>')
                body.append(f'<article id="{escape(anchor)}"><h2>{escape(heading)}</h2>'
                            f'<p>{escape(text)}</p><small>{escape(row["url"])}</small> · <a href="#top">Top</a></article>')
            nav = '<nav id="top"><a href="../index.html">The ASI Stack · Contents</a> · Corben Sorenson</nav>'
            add(name, page(volume['title'], nav+f'<h1>{title}</h1><details open><summary>Sections</summary><ol>'+
                           ''.join(toc)+'</ol></details>'+''.join(body)+nav.replace(' id="top"', '')))
        index = '<h1>The ASI Stack</h1><p>Corben Sorenson · Offline reading</p><nav>'
        index += ' · '.join(f'<a href="#{k}">{label}</a>' for k,label in GROUPS.items())+'</nav>'
        index += '<p>Compact text. Use Find within a volume. For tools, rights and omissions see <a href="README.txt">README</a>.</p>'
        for key, label in GROUPS.items():
            index += f'<h2 id="{key}">{label}</h2><ul>'+''.join(links[key])+'</ul>'
        add('index.html', page('The ASI Stack', index+'<small>Book revision '+revision+'</small>'))
        add('SHA256SUMS', ''.join(sums[k] for k in sorted(sums)))
    page_path = archive.with_name('index.html')
    page_path.write_text(page_path.read_text().replace('@ZIP_SHA@',sha256(archive.read_bytes()).hexdigest())
                         .replace('@ZIP_SIZE@',f'{archive.stat().st_size/1e6:.1f}'))
