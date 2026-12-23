"""Separate live navigation from frozen citation and recovery bytes."""
from urllib.parse import urlsplit
import re

PAGES = 'https://corbensorenson.github.io/asi-stack-book/'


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
