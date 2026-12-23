"""Read The ASI Stack from a private release pack using only Python 3.11+."""
import argparse
import gzip
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit
import zipfile

HERE = Path(__file__).resolve().parent
# A packaged reader is pinned to one directory. Never load code from a book.
DIRECTORY = None


def digest(data):
    return sha256(data).hexdigest()


def verify(store, approved):
    data = (store/'edition.json').read_bytes()
    if not approved or digest(data) != approved:
        raise ValueError('Wrong release directory')
    index = json.loads(data)
    blocks = index['blocks']
    for key in blocks:
        if len(key) != 64 or set(key)-set('0123456789abcdef') or digest((store/key).read_bytes()) != key:
            raise ValueError('Incomplete or changed release')
    return index


def package(release, pin, target):
    receipt = (release/'candidate.json').read_bytes()
    if digest(receipt) != pin:
        raise ValueError('Wrong descriptor')
    candidate = json.loads(receipt)
    store = release/'objects'
    index = verify(store, candidate['directory'])
    if index['id'] != candidate['manifest'] or index['book'] != candidate['book']:
        raise ValueError('Release mismatch')
    launcher = Path(__file__).read_text().replace('DIRECTORY = None\n',
        'DIRECTORY = '+repr(candidate['directory'])+'\n',1)
    if DIRECTORY is not None:
        raise ValueError('Build from the source repository')
    with zipfile.ZipFile(target,'x') as z:
        def add(name, contents):
            z.writestr(zipfile.ZipInfo('ASI-Stack/'+name),contents)
        add('read.py', launcher.encode())
        add('READ-ME.txt', (f'The ASI Stack · private copy of {index["book"]}\n\n'
            'Extract the entire folder. Run python3 -ISB read.py in this directory.\n'
            'Open the printed local address in a browser. Stop with Control-C.\n'
            'Requires Python 3.11 or newer. No package installation or network account.\n'
            'The files stay on this computer. Only use on a trusted machine.\n'
            'Use Backup to transfer saved work between browser origins.\n'
            'Other programs on this machine can read the book while the server runs.\n'
            'Keep this copy private. Original licenses and notices still apply.\n').encode())
        for name in ['edition.json',*index['blocks']]:
            add('objects/'+name,(store/name).read_bytes())


class Reader(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass  # Never log queries, paths or addresses.

    def do_GET(self):
        host = '127.0.0.1:'+str(self.server.server_port)
        if self.headers.get('Host') != host or self.headers.get('Sec-Fetch-Site') == 'cross-site':
            return self.send_error(403)
        url = urlsplit(self.path)
        if url.scheme or url.netloc or not url.path.startswith('/'):
            return self.send_error(400)
        key = unquote(url.path[1:]).removeprefix('asi-stack-book/').removeprefix('latest/')
        if not key or key.endswith('/'):
            key += 'index.html'
        items = self.server.index['files']
        if key not in items:
            if key+'/index.html' in items:
                self.send_response(308)
                self.send_header('Location','http://'+host+url.path+'/'+('?' + url.query if url.query else ''))
                self.end_headers()
                return
            key += '.html'
        if key not in items:
            return self.send_error(404)
        block, start, size, mime, expected = items[key]
        try:
            with (self.server.store/self.server.index['blocks'][block]).open('rb') as f:
                f.seek(start)
                body = gzip.decompress(f.read(size))
            if digest(body) != expected:
                raise ValueError
        except (ValueError,OSError,EOFError):
            return self.send_error(503)
        self.send_response(200)
        self.send_header('Content-Type',mime+('; charset=utf-8' if mime.startswith('text/') else ''))
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','private, no-cache')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('X-Frame-Options','SAMEORIGIN')
        self.send_header('X-Book-Revision',self.server.index['book'])
        if key.endswith(('.py','.zip')):
            self.send_header('Content-Disposition','attachment')
        self.end_headers()
        if self.command == 'GET':
            self.wfile.write(body)

    do_HEAD = do_GET


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8764)
    parser.add_argument('--check',action='store_true')
    if DIRECTORY is None:
        parser.add_argument('--pack',nargs=3,metavar=('RELEASE','DESCRIPTOR_SHA256','OUTPUT_ZIP'),required=True)
    args = parser.parse_args()
    if DIRECTORY is None:
        source, approved, output = args.pack
        package(Path(source),approved,output)
    else:
        index = verify(HERE/'objects',DIRECTORY)
        print('Verified',index['book'],flush=True)
        if not args.check:
            with ThreadingHTTPServer(('127.0.0.1',args.port),Reader) as server:
                server.index, server.store = index, HERE/'objects'
                print(f'Open http://127.0.0.1:{server.server_port}/ in this browser. Control-C stops the reader.',flush=True)
                try:
                    server.serve_forever()
                except KeyboardInterrupt:
                    pass
