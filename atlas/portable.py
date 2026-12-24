"""Rebase transport for the Site without changing frozen records or the original skill."""
from hashlib import sha256

SITE = './'
SOURCE = 'products/evidence-registry/read_book.py'
PIN = '148b5d47a0fa83986140360e34c6cbf422cc50af592b50b0c0ecc15267c8cdae'
CLIENT = 'explore/read_book.py'

HELP = """<p><a href="/explore/read_book.py" download>Download the publication reader</a> (Python 3.11+).
It reads a local copy by default. To use a server, pass its accessible root URL to <code>--base</code>.
From the root of a full publication build, try
<code>python3 -ISB explore/read_book.py --scifact-example</code>.
The <a href="/explore/agents/">browser tools</a> work without a local build.
Use <code>delivery_links</code> to open a citation on the selected copy.
The original skill below retains its historical addresses.</p>"""

# Inserted into the pinned standalone program. Preserve original packet fields, including URLs.
SUPPORT = r'''
from pathlib import Path
from urllib.parse import urlsplit

SITE = %r

def address(base, citation):
    path = citation.removeprefix(BOOK)
    if (path == citation or path.startswith(("/", "\\")) or urlsplit(path).scheme
            or ".." in path.split("/") or "\\" in path or "%%" in urlsplit(path).path.lower().replace("%%20","")):
        raise ValueError("Invalid book path")
    return urljoin(base, path)


def case_url(base, key):
    if not re.fullmatch("[0-9a-f]{64}", key):
        raise ValueError("Invalid evidence digest")
    return urljoin(base, "explore/cases/"+key+".json")


def links(base, value):
    if isinstance(value, dict):
        for child in value.values():
            yield from links(base, child)
    elif isinstance(value, list):
        for child in value:
            yield from links(base, child)
    elif isinstance(value, str) and value.startswith(BOOK):
        yield value, address(base, value)


''' % SITE


def build(src):
    raw = (src/SOURCE).read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError('Review reader client changes')
    text = raw.decode()
    changes = [
        ('def read_inputs(references):', SUPPORT+'def read_inputs(references, base):'),
        ('fetch(ref["url"], ref["sha256"])', 'fetch(case_url(base, ref["sha256"]), ref["sha256"])'),
        ('def replay_example(index, node):', 'def replay_example(index, node, base):'),
        ('read_inputs(node["case_sources"])', 'read_inputs(node["case_sources"], base)'),
        ('default=BOOK, help="Book root, with trailing slash"', 'default=SITE, help="Book directory or root URL"'),
        ('args = parser.parse_args()', '''args = parser.parse_args()
    if not urlsplit(args.base).scheme:
        args.base = Path(args.base).resolve().as_uri()
    args.base = args.base.rstrip("/") + "/"'''),
        ('read_inputs(packet["node"]["case_sources"])', 'read_inputs(packet["node"]["case_sources"], args.base)'),
        ('replay_example(index, packet["node"])', 'replay_example(index, packet["node"], args.base)'),
        ('    except (OSError, KeyError, ValueError) as exc:', '''        answer["delivery_links"] = dict(links(args.base, answer))
    except (OSError, KeyError, ValueError) as exc:''')
    ]
    for old, new in changes:
        if text.count(old) != 1:
            raise ValueError('Check transport edit '+old)
        text = text.replace(old, new)
    compile(text, CLIENT, 'exec')
    return text.encode()


def install(src, out, book):
    """Make all cited case inputs available by digest, including offline."""
    import json
    import re
    import subprocess
    store = out/'cases'
    store.mkdir()
    seen = set()
    for shard in (src/'products/evidence-registry/knowledge-graph/nodes').glob('*.json'):
        for packet in json.loads(shard.read_bytes())['records'].values():
            for ref in packet['node'].get('case_sources', []):
                key = ref['sha256']
                match = re.fullmatch(r'https://raw\.githubusercontent\.com/corbensorenson/asi-stack-book/'
                                     r'[0-9a-f]{40}/(experiments/[a-zA-Z0-9_./-]+\.json)', ref['url'])
                if not match or '..' in match[1]:
                    raise ValueError('Unexpected evidence address')
                if key in seen:
                    continue
                data = subprocess.check_output(['git','show',book+':'+match[1]])
                if sha256(data).hexdigest() != key:
                    raise ValueError('Case input mismatch')
                (store/(key+'.json')).write_bytes(data)
                seen.add(key)
    if len(seen) != 32:
        raise ValueError('Review case coverage')
    (out/'read_book.py').write_bytes(build(src))
    page = out/'agents/index.html'
    page.write_text(page.read_text().replace('<p>Start with the <a href="/agent-index.json">', HELP+'<p>Start with the <a href="/agent-index.json">'))


def discovery(src):
    import json
    index = json.loads((src/'agent-index.json').read_bytes())
    index['delivery'] = dict(base=SITE, client=CLIENT, sha256=sha256(build(src)).hexdigest(),
                             search='explore/collections.json', cases='explore/cases/{sha256}.json',
                             usage='Resolve from the selected book root. book_url identifies historical citations.')
    intro = ('Use the [Site reader](/explore/read_book.py) and [delivery fields](/agent-index.json) '
             'on this host. Resolve book citations here by replacing the book_url prefix with this root. '
             'Preserve the cited revision. Use --base ./ from an authorized offline copy.\n\n')
    return {'agent-index.json': json.dumps(index, ensure_ascii=False, separators=(',',':')).encode(),
            'llms.txt': (src/'llms.txt').read_bytes().replace(b'# The ASI Stack\n\n', b'# The ASI Stack\n\n'+intro.encode(),1)}
