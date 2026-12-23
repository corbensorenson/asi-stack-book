"""Separate live navigation from frozen citation and recovery bytes."""
from urllib.parse import urlsplit
import re

PAGES = 'https://corbensorenson.github.io/asi-stack-book/'
SITEMAPS = ('sitemap.xml', 'reader/sitemap.xml', 'papers/sitemap.xml', 'explore/collections.xml')


def policy(mode='private', origin=PAGES):
    url=urlsplit(origin)
    if mode not in {'private','rehearsal','canonical'} or url.scheme!='https' or url.username or url.password or url.query or url.fragment or not url.hostname:
        raise ValueError('Unapproved origin mode')
    if mode=='private':
        if origin!=PAGES:raise ValueError('Keep historical canonical until approval')
    elif not url.hostname.endswith('.invalid') or url.path!='/':
        raise ValueError('Only offline placeholder origins are enabled')
    return dict(mode=mode,canonical=origin,base='/',index=mode=='canonical',
                robots=('Sitemap: '+origin+'sitemap.xml\n') if mode=='canonical' else 'User-agent: *\nDisallow: /\n')


def present(name, data, config):
    """Project only delivery fields. Explicit release copies keep original identity."""
    if name=='robots.txt':return config['robots'].encode()
    if name.endswith('.xml'):
        return data.replace(PAGES.encode(),config['canonical'].encode())
    if name.endswith('.html'):
        doc=data.decode()
        if name.startswith(('latest/','explore/archive/')) or not config['index']:
            if 'name="robots"' not in doc:
                doc=doc.replace('</head>','<meta name="robots" content="noindex,nofollow"></head>',1)
        if not name.startswith('explore/archive/'):
            doc=re.sub(r'(<(?:link rel="canonical" href|meta property="og:url" content)=")'+re.escape(PAGES),
                       lambda m:m[1]+config['canonical'],doc)
        return doc.encode()
    return data


def restore_lines(doc):
    # The old cb10-1 now identifies the trial summary, not the older filter.
    heading='<div class="sourceCode" id="cb10">'
    if doc.count(heading)!=1:raise ValueError('Review quickstart line ownership')
    doc=doc.replace(heading,'<p>Looking for the earlier filter for blocked or compensated changes? <a href="#cb11-1">Read the six-line command</a>.</p>'+heading)
    for i,phrase in enumerate(('select(','trial_id','unauthorized_effects','residuals','2026-08-13-local.json'),2):
        row=f'<span id="cb11-{i}">'
        if doc.count(row)!=1 or phrase not in doc.split(row)[1].split('\n')[0] or f'id="cb10-{i}"' in doc:
            raise ValueError('Check quickstart line '+str(i))
        doc=doc.replace(row,row+f'<span class="old-line" id="cb10-{i}"></span>')
    return doc


def preview_metadata(name, data, config, listed):
    """Offline only. Model the proposed sitemap set without enabling a real host."""
    if config != policy(config['mode'], config['canonical']) or config['mode'] == 'private':
        raise ValueError('Require an offline projection')
    if name.startswith(('versions/', 'explore/archive/')):
        return data
    if name in ('reader/robots.txt', 'papers/robots.txt'):
        if not config['index']:
            return config['robots'].encode()
        return ('Sitemap: '+config['canonical']+name.replace('robots.txt', 'sitemap.xml')+'\n').encode()
    if name == 'robots.txt' and config['index']:
        return ''.join('Sitemap: '+config['canonical']+item+'\n' for item in SITEMAPS).encode()
    result = present(name, data, config)
    if not name.endswith('.html'):
        return result
    doc = result.decode()
    active = name in listed and not name.startswith('latest/')
    if not active or not config['index']:
        # Some generated documents use the HTML implicit head.
        if 'name="robots"' not in doc:
            doc = doc.replace('</title>', '</title><meta name="robots" content="noindex,nofollow">', 1)
        if 'noindex' not in doc:
            raise ValueError('Missing exclusion for '+name)
    if not active:
        return doc.encode()
    if 'http-equiv="refresh"' in doc.lower() or name == '404.html':
        raise ValueError('A redirect or error page entered the sitemap')
    wanted = '<link rel="canonical" href="'+config['canonical']+name+'">'
    if name == 'index.html' and 'rel="canonical"' not in doc:
        doc = doc.replace('</head>', wanted+'</head>', 1)
    if doc.count('rel="canonical"') != 1 or wanted not in doc:
        raise ValueError('Unexpected canonical destination for '+name)
    # Remove only the known private directive on deliberately listed documents.
    if config['index']:
        doc = doc.replace('<meta name="robots" content="noindex,nofollow">', '')
        if 'name="robots"' in doc.lower():
            raise ValueError('Review explicit crawler instructions for '+name)
    return doc.encode()
