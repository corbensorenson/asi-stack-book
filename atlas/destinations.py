"""Static entry points for the reader, the reference collection and the labs."""
from html import escape

import front

GRAPH = '/products/evidence-registry/knowledge-graph/'
GLOSSARY = '/appendices/B_glossary.html'
DICTIONARY = GRAPH+'dictionary.html'
SUBJECTS = '/terminology/subject-index.html'
CONCORDANCE = '/terminology/concordance.html'

# The first link is the action. The explanation distinguishes adjacent collections.
HUBS = {
    'read': ('Read the book', 'Start with the argument or go straight to a technical question.', [
        ('Reader edition', '/reader/', 'Follow 26 units from first principles to recursive improvement.'),
        ('Technical chapters', '/#quarto-sidebar', 'Browse all 89 chapters and the appendices in book order.'),
        ('Introduction', '/#quarto-content', 'Read the opening argument and choose a path through the evidence.'),
        ('Preface', '/preface.html', 'Learn what the book means by a governed system.'),
        ('Subject index', SUBJECTS, 'Jump to a named section across the book and courses.'),
    ]),
    'learn': ('Learn by experimenting', 'Make a prediction first. Change one thing and see what the result can establish.', [
        ('First lesson', '/reader/first-lesson.html', 'Investigate a booking rule and the shortcut that can imitate it.'),
        ('Train puzzle', '/explore/train/', 'Change a ticket and compare the decisions of two clerks.'),
        ('Training course', '/training/guide.html', 'Follow optimization from the first gradient step to post-training.'),
        ('Inference course', '/inference/guide.html', 'Compare serving costs, memory and verification under a shared budget.'),
        ('Guided investigations', '/explore/paths/', 'Choose an exercise for a newcomer, builder or researcher.'),
    ]),
    'reference': ('Reference', 'Find a definition, locate a passage or check how an idea connects to the evidence.', [
        ('AI dictionary', DICTIONARY, 'Filter 566 terms by name and follow the definitions back to the book.'),
        ('Glossary', GLOSSARY, 'Read the essential vocabulary and the architecture terms in Appendix B.'),
        ('Subject index', SUBJECTS, 'Search the 4,258 headings across 142 volumes.'),
        ('Concordance', CONCORDANCE, 'Compare 442 uses of terminology in context.'),
        ('Knowledge graph', GRAPH, 'Follow relationships between concepts, chapters, claims and sources.'),
        ('Move old links', '/explore/move/', 'Find a saved citation or convert bookmarks from the former book address.'),
        ('Works index', GRAPH+'works.html', 'Look up the source records behind the book.'),
    ]),
    'systems': ('Explore the systems', 'Choose a question about ideas, models or computation.', [
        ('Knowledge graph', GRAPH, 'Inspect 9,368 records and the 54,078 relationships between them.'),
        ('Reading map', '/explore/map/', 'Trace the connections between the 26 reader units.'),
        ('Architecture explorer', '/architecture/', 'Select two checkpoints and compare their designs.'),
        ('Model evolution', '/explore/evolution/', 'Follow the changes between model generations.'),
        ('Memory calculator', '/explore/gemma/', 'Compare two models at the same context length.'),
        ('All investigations', '/explore/', 'Browse the book’s comparisons, studies and open questions.'),
    ]),
    'research': ('Research', 'Trace a claim to an observation, then inspect the limits of the comparison.', [
        ('Papers', '/papers/', 'Read 68 manuscripts hosted with the book.'),
        ('Source library', '/explore/library/', 'Find the chapters that use a work and what each citation supports.'),
        ('Source notes', '/explore/notes/', 'Read the available summaries where the original cannot be supplied here.'),
        ('Evidence registry', '/products/evidence-registry/', 'Inspect the recorded studies, measurements and corrections.'),
        ('Experiments', '/explore/evidence/', 'Work through a comparison and review its baseline.'),
        ('Decisions', '/explore/decisions/', 'See how findings changed a decision.'),
        ('Research frontier', '/explore/frontier/', 'Find open questions and limits on current evidence.'),
    ]),
    'build': ('Build and test', 'Choose a mechanism, set a baseline and keep the evidence needed to check your work.', [
        ('Implementation guides', '/products/architecture-reference/', 'Move from a chapter to its smallest implementation and failure tests.'),
        ('Builder investigation', '/explore/paths/#builder', 'Compare two implementations on the same task.'),
        ('Interactive lab', '/explore/train/', 'Change an input to expose a shortcut.'),
        ('Download kits', '/explore/kits/', 'Inspect the files, commands and checksums before running a replay.'),
        ('Experiment templates', '/appendices/research-experiment-templates.html', 'Record the hypothesis and decision rule before testing.'),
        ('Notebook', '/explore/notebook/', 'Keep local predictions, model comparisons and results.'),
    ]),
}


def research_home(out):
    import json
    root = '/products/evidence-registry/'
    entries = json.loads((out.parent / root.strip('/') / 'research-studies.json').read_bytes())['comparisons']
    top = ['Overwrite', 'Values', 'Clock', 'Audit', 'History', 'Discovery', 'E2', 'E3']
    sections = []
    for key in top:
        found = [r for r in entries if r['study']==key]
        if not found: continue
        r = found[1] if key=='Overwrite' else found[0]
        sections.append(f"""<li><a href="#result-{entries.index(r)}">{escape(r['question'])}</a>
<span>{escape(r["decision"])} Next experiment — {escape(r["next_test"])}</span></li>""")
    records = []
    for i,r in enumerate(entries):
        row = {k:escape(v) for k,v in r.items()}
        records.append(f"""<details id="result-{i}"><summary>{row['study']} · {row['question']}</summary>
<p>{row['baseline']} {row['baseline_score']} versus {row['alternative']} {row['new_score']} ({row['unit']}, n = {row['sample_size']}). {row['decision']}</p>
<p>{row['limits']}</p><p>Try next — {row['next_test']}</p>
<p>Cite this result · Corben Sorenson, The ASI Stack, {row['study']}, {row['date']}. <a href="{row['link']}">Source record</a></p>
<p>Commit <code>{row['commit']}</code><br>File SHA-256 <code>{row['file_sha256']}</code></p></details>""")
    return f"""<section class="u-research"><h2>What changed this week?</h2>
<p>Week of 21 December 2026. A matched write control won. Asking Qwen for values reversed the order of two prompts. A period-aware vote beat a learned clock. <a href="#questions">Choose a next experiment</a>.</p>
<p><a href="{root}results.csv" download>Comparison CSV</a> · <a href="{root}research-studies.json">Agent records</a> · <a href="/explore/search/">Search studies, notes and papers</a></p>
<h2 id="questions">Open problems you can try</h2><ul>{''.join(sections)}</ul>
<h2>Results that changed our minds</h2><p><a href="/explore/decisions/">Withdrawn comparisons and repairs</a> · <a href="/chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.html#write-admission">Match write strength</a> · <a href="/chapters/durable-semantic-memory-and-knowledge-lattices.html#field-memory">Change the output format</a></p>
<h2>What failed?</h2><p>Always subtracting collapsed on long histories. Another reviewer family caught the same two defects. A menu of saved answers left an accuracy ceiling. <a href="/chapters/open-research-agenda-and-bibliography-plan.html#pick-a-failure">Try three scored problems</a>.</p>
<p>Reading this week · <a href="https://arxiv.org/abs/2102.11174">corrective writes</a> and <a href="https://arxiv.org/abs/2408.02442">format restrictions</a>.</p>
<h2>Comparisons and citations</h2><p>Check whether lower or higher is preferable. Repeated tests on one panel are dependent. Each row is a selected comparison. Open the record for other outcomes.</p>
{''.join(records)}</section><h2>Browse the collection</h2>"""


def install(out, book, ui):
    for slug, (title, intro, links) in HUBS.items():
        rows = ''.join(f'<li><a href="{url}">{escape(label)}</a><span>{escape(note)}</span></li>'
                       for label, url, note in links)
        example = ''
        if slug == 'reference':
            example = f"""<aside class="u-example"><h2>Follow one term</h2>
<p>Read the <a href="{DICTIONARY}#term-attention-head">definition of an attention head</a>.
Then <a href="{GRAPH}?node=concept%3Aattention-head">open its graph record</a> and choose a related passage.
Which claim in the passage would need an experiment to establish?</p></aside>"""
        name = f'explore/{slug}/index.html'
        body = f"""<div class="u-bound u-hub"><p class="u-kicker">The ASI Stack</p>
<h1>{title}</h1><p>{intro}</p>{research_home(out) if slug=='research' else ''}<ul>{rows}</ul>{example}</div>"""
        target = out.parent/name
        target.parent.mkdir(exist_ok=True)
        target.write_text(front.shell(title, name, body, book, ui))


def catalogue(src, out, save, book):
    """Combine literal lookup fields only. No panel data, scoring or guessed intent."""
    import json
    from urllib.parse import quote
    def read(p):
        return json.loads(p.read_bytes())
    rows = []
    def add(group, title, url, note='', key=''):
        if not url.startswith('/') or url.startswith('//') or not title:
            raise ValueError((title, url))
        rows.append([key, title, url, group, note])

    for item in read(src/DICTIONARY[1:].replace('.html','.json'))['terms']:
        add('Dictionary', item['term'], '/'+item['url'], item['definition'],
            ' '.join([item['id'], *item['aliases']]))
    for volume in read(src/'agent/sections.json')['volumes']:
        url = '/'+volume['path']
        kind = {'reader':'Reader', 'training':'Training', 'inference':'Inference',
                'chapters':'Chapter','appendices':'Appendix'}.get(url.split('/')[1], 'Book')
        add(kind, volume['title'], url, key=volume['id'])
        for section in volume['sections']:
            add(kind, section['heading'], url+'#'+section['anchor'], volume['title'],
                volume['id']+'#'+section['anchor'])
    for key, title, url, kind, *_ in read(out/'directory.json')['rows']:
        if kind in ('Paper','Study','Run'):
            add(kind, title, url, key=key)
    for i,item in enumerate(read(src/'products/evidence-registry/research-studies.json')['comparisons']):
        add('Study',item['study']+' · '+item['question'],f'/explore/research/#result-{i}',
            item['decision']+' '+item['limits']+' '+item['next_test'],item['study'])
    for item in read(out/'sources.json')['records']:
        add('Source', item['title'], item['path'], item['credit'], item['id'])
    for item in read(out/'downloads.json')['records']:
        add('Download', item['path'].split('/')[-1], '/explore/kits/#'+item['anchor'],
            item['purpose'], item['path'])
    graph = read(src/GRAPH[1:]/'search.json')
    for key, kind, title, *_ in graph['records']:
        add('Graph', title, GRAPH+'?node='+quote(key,safe=''), graph['kinds'][kind].replace('_',' '), key)
    for slug,(title, intro, links) in HUBS.items():
        add('Guide', title, '/explore/'+slug+'/', intro)
        for label, url, help_text in links:
            add('Guide', label, url, help_text)
    save(out/'collections.json',dict(book=book,rows=rows))


def notes(out, book, ui):
    """Extract just the reviewed theses. Working notes may include private locators."""
    import json
    import re
    import subprocess
    from library import note_url
    items = json.loads((out/'sources.json').read_bytes())['records']
    menu, sections = [], []
    for item in sorted(items, key=lambda r: r['title'].casefold()):
        if item['status'] != 'Registered reference':
            continue
        key = item['id']
        url = note_url(key, book)
        path = f'sources/source_notes/{key}.md'
        doc = subprocess.check_output(['git', 'show', book+':'+path], text=True)
        thesis = doc.split('\n## Thesis\n', 1)[1].split('\n##', 1)[0].strip()
        if not thesis or re.search(r'://|\]\(|/Users/|/home/|@[a-z]|\b[a-f0-9]{32,}\b', thesis):
            raise ValueError('Review excerpt for '+key)
        paragraphs = ''.join('<p>'+escape(line.replace('`',''))+'</p>' for line in thesis.split('\n\n'))
        title = escape(item['title'])
        menu.append(f'<li><a href="{url}">{title}</a></li>')
        sections.append(f'<section id="{key}"><h2>{title}</h2><p>{escape(item["credit"])} · Book summary</p>'
                        f'{paragraphs}<p><a href="{escape(item["path"])}">Check attribution and uses</a>'
                        ' · <a href="#main">All notes</a></p></section>')
    if len(menu) != 34:
        raise ValueError('Review registered reference coverage')
    body = f"""<article class="u-bound u-hub u-notes"><h1>Source notes</h1>
<p>These summaries give the book’s reading of each source. They cannot establish what the original says
or independently verify a result. Follow the attribution link to check the record before citing it.
For full manuscripts available here, see the <a href="/explore/library/#hosted">paper collection</a>.</p>
<ol>{''.join(menu)}</ol>{''.join(sections)}</article>"""
    (out/'notes').mkdir()
    (out/'notes/index.html').write_text(front.shell('Source notes', 'explore/notes/index.html', body, book, ui))
