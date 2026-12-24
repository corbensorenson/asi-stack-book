"""Make the reading edition independent of remote resources and recover old URLs."""
from hashlib import sha256
from html import unescape
import json
import re
import front

# This also protects a plain static restore. Prefix the first resource, even for
# historical fragments with an implied HTML head. The Worker repeats this policy.
POLICY = ("default-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; "
          "form-action 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
          "img-src 'self' data: blob:; font-src 'self' data:; media-src 'self' data: blob:; "
          "frame-src 'self'; worker-src 'self' blob:")
META = ('<meta http-equiv="Content-Security-Policy" content="'+POLICY+'">'
        '<meta http-equiv="x-dns-prefetch-control" content="off">')
EXTERNAL = re.compile(r"""(<(?:a|area)\b[^<>]*?\s)href(\s*=\s*["']\s*(?:https?:|//|mailto:|ftp:))""", re.I)
HEAD = re.compile(r'(<head(?:\s[^>]*)?>|<!doctype html>)', re.I)


def isolate(root):
    for path in root.rglob('*.html'):
        doc = path.read_text()
        # Keep fragment ids and link text. Expose the original address as data.
        doc = EXTERNAL.sub(r'\1data-reference\2', doc)
        pos = re.search(r'<head(?:\s[^>]*)?>', doc, re.I) or HEAD.search(doc)
        offset = pos.end() if pos else 0
        path.write_text(doc[:offset]+META+doc[offset:])


def install(out, originals, book, ui, *, public=False):
    # Load one edition map before accepting input. Looking up a bookmark never
    # transmits its path, parameters or fragment to any server.
    files = {}
    paths=set(originals)
    if public:
        paths.update(f.relative_to(out.parent).as_posix() for f in out.rglob('*.html'))
        paths.add('explore/move/index.html')
    for name in sorted(paths):
        anchors = []
        if name=='explore/move/index.html':
            anchors=['old-links','convert','old-file','move-status','move-actions','export-links','export-list','moved']
        elif name.endswith('.html'):
            doc = (out.parent/name).read_text()
            anchors = sorted({unescape(x[1]) for x in re.findall(
                r"""\s(?:id|name)=(["'])(.*?)\1""", doc, re.I)})
        files[name] = anchors
    body = json.dumps(dict(book=book, files=files), ensure_ascii=False, separators=(',',':')).encode()
    (out/'moves.json').write_bytes(body)
    page = f"""<article class="u-bound u-hub u-move" data-index="{sha256(body).hexdigest()}">
<p class="u-kicker">Reference · Saved addresses</p>
<h1>Move old links</h1>
<p>Find the same page, section or download here. The book checks your addresses in this tab.
Your original bookmarks stay where they are.</p>
<noscript><p>Enable JavaScript for bulk conversion. For a single link, replace the old host
with this one and keep the entire path, query and fragment.</p></noscript>
<label for="old-links">Paste GitHub Pages addresses, one per line</label>
<textarea id="old-links" rows="4" spellcheck="false" autocomplete="off" autocapitalize="none" maxlength="1000000"
placeholder="https://corbensorenson.github.io/asi-stack-book/appendices/B_glossary.html"></textarea>
<button type="button" class="u-primary" id="convert" disabled>Find links</button>
<h2>From a browser export</h2>
<p>Choose an HTML bookmarks export (up to 10 MB). Import the new file through your browser’s bookmark manager.
It contains only recognized book addresses in one folder. Other sites, folder names and duplicates are skipped.</p>
<label for="old-file">Bookmarks file</label>
<input type="file" id="old-file" accept=".htm,.html" disabled>
<p id="move-status" role="status">Checking the book directory…</p>
<div id="move-actions" hidden><button type="button" id="export-links">Save bookmarks</button>
<button type="button" id="export-list">Save address list</button></div>
<ol id="moved"></ol>
<p>Check any unrecognized fragment before relying on it. A matching location cannot verify the wording of an old quotation.
Keep the original citation and its revision. For saved notes or numbered reading links, use
<a href="/explore/backup/">backup and recovery</a>.</p>
</article><script defer src="/explore/move.js"></script>"""
    if public:
        page = page.replace('Paste GitHub Pages addresses', 'Paste book addresses from GitHub Pages or the former ChatGPT reader')
        page = page.replace('replace the old host\nwith this one', 'replace the old reader origin and its trailing slash with https://corbensorenson.github.io/asi-stack-book/')
    (out/'move').mkdir()
    (out/'move/index.html').write_text(front.shell('Move old links','explore/move/index.html',page,book,ui))
