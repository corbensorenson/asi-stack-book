"""One entry and navigation for the tested Quarto book and the local experiments."""
from html import escape
from pathlib import Path
import re

WEB = Path(__file__).with_name("web")
LINKS = (
    ("Read", "/explore/read/", ("explore/read/", "reader/", "chapters/", "appendices/", "preface.")),
    ("Learn", "/explore/learn/", ("training/", "inference/", "explore/learn/", "explore/paths/", "reader/first-lesson", "explore/train/")),
    ("Reference", "/explore/reference/", ("explore/reference/", "appendices/B_glossary", "terminology/", "products/evidence-registry/knowledge-graph/dictionary", "products/evidence-registry/knowledge-graph/works")),
    ("Explore", "/explore/systems/", ("explore/", "architecture/", "products/evidence-registry/knowledge-graph/")),
    ("Research", "/explore/research/", ("explore/research/", "explore/notes/", "papers/", "products/", "explore/library/", "explore/evidence/", "explore/frontier/", "explore/decisions/")),
    ("Build", "/explore/build/", ("explore/build/", "explore/kits/", "products/architecture-reference/", "experiments/")),
    ("Agents", "/explore/agents/", ("explore/agents/",)),
)
TRAIN = "/explore/train/"
GIT = "/products/evidence-registry/study-scoped-git.html#run-git-retrospective"
CORRECTION = "/products/evidence-registry/claim-citations.html#governed-usefulness.held-out-local-policy-effect"
REFLEX = "/chapters/reflexive-model-world-systems.html#visibility-test"
ICONS = {
    "search": '<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>',
    "saved": '<path d="M5 3h14v18l-7-5-7 5Z"/>',
    "menu": '<path d="M2 6h20M2 12h20M2 18h20"/>',
    "train": '<rect x="5" y="2" width="14" height="16" rx="4"/><path d="M5 11h14M8 18l-3 4m11-4 3 4M9 14h.1m5.9 0h.1M9 5h6"/>',
    "book": '<path d="M12 6C9 4 5 4 2 4v15c4-1 7 0 10 1 3-1 6-2 10-1V4c-3 0-7 0-10 2v14"/>',
}


def icon(key):
    return f'<svg aria-hidden="true" width="21" height="21" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">{ICONS[key]}</svg>'


def masthead(path, target="main"):
    active = max(((len(prefix), title) for title, url, prefixes in LINKS for prefix in prefixes
                  if path.startswith(prefix)), default=(0, ""))[1]
    def link(title, url):
        state = ' aria-current="location"' if active == title else ''
        return f'<a{state} href="{url}">{title}</a>'
    actions = ''.join(link(title, url) for title, url, _ in LINKS)
    return f'''<a href="#{target}" class="u-skip">Skip to content</a>
<header id="atlas-bar" class="u-bar"><div class="u-bound">
<a href="/" class="u-brand"><img src="/explore/stack.svg" width="31" height="31" alt="">The ASI Stack</a>
<nav class="u-nav" aria-label="Main">{actions}</nav>
<div class="u-actions"><a href="/explore/search/" class="u-search" aria-label="Search the book">{icon("search")}<span>Search</span></a>
<a href="/explore/notebook/" title="Saved items" aria-label="Saved items">{icon("saved")}</a></div>
<details class="u-menu"><summary aria-label="Menu">{icon("menu")}</summary>
<div class="u-drawer">{actions}<a href="/#contents">Book contents</a>
<a href="/products/evidence-registry/knowledge-graph/dictionary.html">AI dictionary</a>
<a href="/products/evidence-registry/knowledge-graph/">Knowledge graph</a>
<a href="/appendices/B_glossary.html">Glossary</a><a href="/architecture/">Compare models</a>
<a href="/explore/map/">Reading map</a><a href="/explore/library/">Sources</a><a href="/papers/">Papers</a>
<a href="/explore/evidence/">Evidence</a><a href="/explore/kits/">Downloads</a><a href="/explore/move/">Move old links</a><a href="/explore/about/">About and corrections</a></div></details>
</div></header>'''


def shell(title, path, body, book, ui):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title>
<meta name="book-revision" content="{book}"><meta name="atlas-build" content="{ui}">
<meta name="robots" content="noindex,nofollow"><meta name="description" content="A book and hands-on lab for building, testing and understanding AI systems.">
<link rel="icon" href="/explore/stack.svg"><link rel="stylesheet" href="/explore/menu.css">
<link rel="stylesheet" href="/explore/front.css"><script defer src="/explore/book.js"></script></head>
<body class="u-cover">{masthead(path)}<main id="main">{body}</main>
<footer class="u-bound u-end"><span>The ASI Stack · Corben Sorenson</span>
<a href="/#contents">Contents</a><a href="/explore/agents/">For agents</a>
<a href="/explore/about/">About and corrections</a><a href="/explore/release.json">Book revision {book[:9]}</a></footer></body></html>'''


def contents(original):
    """Keep the actual sections and rooted deep links without booting Quarto on first paint."""
    article = original.split('<section id="the-asi-stack"', 1)[1].split('</main>', 1)[0]
    article = '<section id="the-asi-stack"' + article.replace('<img ', '<img loading="lazy" ')
    sidebar = original.split('<div class="sidebar-menu-container">', 1)[1].split('</nav>', 1)[0]
    sidebar = sidebar[:sidebar.rindex('</ul>')+5]
    sidebar = re.sub(r'<a class="sidebar-item-toggle[^>]*>.*?</a>', '', sidebar, flags=re.S)
    sidebar = re.sub(r'<a [^>]*data-bs-toggle="collapse"[^>]*>(.*?)</a>', r'<strong>\1</strong>', sidebar, flags=re.S)
    sidebar = sidebar.replace('./index.html', '#the-asi-stack')
    sidebar = re.sub(r' (?:class|data-bs-target|data-bs-toggle|aria-expanded|role)="[^"]*"', '', sidebar)
    toc = original.split('<nav id="TOC"', 1)[1].split('</nav>', 1)[0].split('>', 1)[1]
    return f'''<section id="contents" class="u-bound u-contents">
<h2>Book contents</h2><p class="u-subtitle">A Governed Systems Architecture for Advanced AI, with ASI as the Stress Case</p><p>Read the <a href="/reader/">26-unit Human Reader</a> for a continuous explanation, or use the technical chapters for mechanisms, experiments and sources.</p>
<details id="quarto-sidebar"><summary>Technical book · 89 chapters and appendices</summary>
<nav aria-label="Technical chapters">{sidebar}</nav></details>
<details id="quarto-content"><summary>Introduction, reading paths and evidence standards</summary>
<div id="quarto-margin-sidebar"><nav id="TOC" aria-label="Introduction">{toc}</nav></div>
<article id="quarto-document-content"><h2 id="title-block-header">The ASI Stack</h2>{article}</article></details></section>'''


def home(original, diagram, book, ui):
    layers = (('Reasoning',13),('Planning',12),('Memory',14),('Perception',10),('Compute',24))
    for label,n in layers:
        diagram = diagram.replace(f'href="#map/{n}"',f'href="/explore/map/#unit-{n:02}"')
    text = ' '.join(f'<a href="/explore/map/#unit-{n:02}">{label}</a>' for label,n in layers)
    body = f'''<section class="u-hero"><div class="u-bound u-split">
<div class="u-copy"><p class="u-kicker">A book &amp; hands-on lab</p>
<h1>How do you know an AI learned <em>the right rule?</em></h1>
<p class="u-lead">Build, study and test AI systems, from today’s models to hypothetical artificial superintelligence (ASI).</p>
<div class="u-cta"><a class="u-primary" href="{TRAIN}">{icon("train")}Try the train puzzle</a>
<a href="/reader/">{icon("book")}Read the book</a></div>
<p class="u-start">New here? Try the puzzle or <a href="#quarto-content">read the introduction</a>.</p>
</div><figure class="u-stack">{diagram}<figcaption>Choose a layer to explore its role in the system.<span class="u-layer-links">{text}</span></figcaption></figure>
</div></section>
<div class="u-bound">
<nav class="u-tools" aria-label="Reference shortcuts">
<a href="/explore/reference/">Reference</a><a href="/appendices/B_glossary.html">Glossary</a>
<a href="/products/evidence-registry/knowledge-graph/dictionary.html">AI dictionary</a>
<a href="/products/evidence-registry/knowledge-graph/">Knowledge graph</a>
<a href="/terminology/subject-index.html">Subject index</a>
<a href="/terminology/concordance.html">Concordance</a></nav>
<div class="u-resume" hidden><a>Continue reading</a><button type="button">Dismiss</button></div>
<div class="u-result"><div><p class="u-kicker">A result worth questioning</p>
<h2><a href="{GIT}">When plain Git tied our method</a></h2>
<p>On a known repair, Git with restricted permissions made the same decisions with 14 fewer receipts. What did the extra checks buy?</p></div>
<a class="u-rowlink" href="{GIT}">Inspect the comparison</a></div>
<section class="u-journeys"><h2>Choose a question</h2>
<a href="/training/guide.html"><span>Learn training</span>How does a model acquire a new skill?</a>
<a href="/inference/guide.html#ticket-bridge"><span>Learn inference</span>Why can a valid ticket still send you to the wrong stop?</a>
<a href="/architecture/"><span>For model developers</span>How does a model’s design change its memory cost?</a>
<a href="{REFLEX}"><span>For researchers</span>What if the system changes the evidence used to judge it?</a>
<a href="/explore/agents/"><span>For agents</span>How can I retrieve and verify one passage?</a></section>
<p class="u-revision"><strong>Correction</strong> Nine selected releases cannot tell us whether a policy worked.
<a href="{CORRECTION}">Read the withdrawal</a></p>
</div>{contents(original)}'''
    doc = shell('The ASI Stack', 'index.html', body, book, ui)
    # The old Quarto-only script and layout IDs are also public fragment names.
    # Direct them to their corresponding search, display or contents controls.
    def ids(s):
        return set(re.findall(r"""\sid=["']([^"']+)["']""", s))
    for name in sorted(ids(original)-ids(doc)):
        if not name.startswith(('quarto-', 'asi-')):
            raise ValueError('Unmapped home anchor '+name)
        if 'search' in name:
            doc = doc.replace('>Search</', f'><span id="{name}">Search</span></', 1)
        else:
            doc = doc.replace('>Book contents</', f'><span id="{name}">Book contents</span></', 1)
    if ids(original)-ids(doc):
        raise ValueError(ids(original)-ids(doc))
    return doc


def about(out,book,ui):
    repo='https://github.com/corbensorenson/asi-stack-book'
    import hashlib, json
    from pathlib import Path
    figures=json.loads(Path(__file__).with_name('component-notices.json').read_bytes())['figures_v2_3_0']
    credits=[]
    for path,digest in figures.items():
        f=out.parent/path
        if f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==digest:
            label=f.stem.replace('-',' ').replace('asi ','ASI ').replace('ai ','AI ')
            credits.append(f'<li><a href="/{path}">{label[0].upper()+label[1:]}</a></li>')
    figure_note=''
    if credits:
        figure_note=f'''<details><summary>Which figures can I reuse under CC BY 4.0?</summary>
<p>These files match the <a href="{repo}/blob/v2.3.0/licensing/final_release_rights_routing.json">version 2.3.0 rights record</a>. Credit them as follows.</p>
<p>“The ASI Stack: A Governed Systems Architecture for Advanced AI, with ASI as the Stress Case,” Corben Sorenson, <a href="{repo}/tree/v2.3.0">version 2.3.0</a>, licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</p>
<ul>{''.join(credits)}</ul></details>'''
    folder=out/'about'
    folder.mkdir()
    body=f'''<article class="trip u-verdict"><p class="u-kicker">About the book</p>
<h1>How to check, reuse or correct a passage</h1>
<p>Corben Sorenson writes The ASI Stack. The <a href="{repo}/tree/{book}">book source</a> and
<a href="/explore/release.json">edition record</a> identify this reading copy. Book <code>{book}</code>.</p>
<h2>Where does a result come from?</h2>
<p>Start with the <a href="/explore/decisions/">current assessment</a>. Compare the original question, cases, alternatives and decision rule. A passing file check establishes only that the expected file arrived.</p>
<p><a href="/appendices/B_glossary.html">Look up a term</a> · <a href="/appendices/J_release_editions.html">Understand editions</a> · <a href="/chapters/open-research-agenda-and-bibliography-plan.html">Find an open question</a> · <a href="/products/evidence-registry/">Inspect a case</a></p>
<h2>Attribution and reuse</h2>
<p>Credit the author, book, section and revision. Check the <a href="{repo}/blob/{book}/LICENSE.md">license for the exact release and file</a>. A grant for a tagged file does not automatically cover a revised text or download. Other authors retain their rights. Check the original licenses before redistributing papers, figures, model data or code.</p>
<p>The <a href="/explore/library/">library</a> records each contribution and points to the original. The interface uses Inter by the Inter Project Authors and IBM Plex Mono by IBM. <a href="/explore/fonts/licenses.txt">Read the font and icon licenses</a> or <a href="/explore/software-notices.txt">check the software credits and license terms</a> for the reader, search tools and diagrams.</p>
{figure_note}
<h2>Accessibility</h2>
<p>Use Skip to content, the heading links and the text choices below the diagram. Read the model table for exact values. Scroll wide tables using the arrow keys. On a small screen, some equations in the training guide may be hard to navigate with a keyboard. Original TeX is available in the MathML annotation. Assistive technology coverage remains under review.</p>
<h2>What stays private?</h2>
<p>ChatGPT Sites records visits and page views automatically. The <a href="https://learn.chatgpt.com/docs/sites/managing-a-site">hosting guide</a> explains which traffic counts site owners can see. The book’s search runs in your browser. Loading a chapter or an index still makes requests to the host. Avoid putting personal information in searches or shared URLs.</p>
<p>Notes and bookmarks stay in this browser profile until you export them. A private backup can include predictions, answers and reading history. Keep it off public issue trackers and agent connections. The <a href="/explore/notebook/">notebook</a> shows what a public export contains. An authenticated tool sends its arguments to the service. Leave personal details out.</p>
<h2 id="contact">Report a correction or access problem</h2>
<p>Copy the section address, revision and a short description of the expected and observed behavior. Remove private material. <a href="{repo}/issues/new">Open a public issue on GitHub</a> only when the report is safe to publish. For sensitive reports, use the repository’s <a href="{repo}/security">security contact options</a>.</p></article>'''
    (folder/'index.html').write_text(shell('About this edition · The ASI Stack','explore/about/',body,book,ui))
