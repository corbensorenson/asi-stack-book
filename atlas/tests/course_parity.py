"""Compare the native math and links of the two short courses with verified Pages."""
import json
import re
from pathlib import Path
import sys
from urllib.parse import unquote, urljoin, urlsplit

MATH = re.compile(r'<math\b.*?</math>', re.S)
WRAPPED = re.compile(r'<span class="math (?:inline|display)">\s*<math\b.*?</math>\s*</span>', re.S)
LINK = re.compile(r'<a\b[^>]*?\bhref="([^"]+)"')


def check_page(before, after):
    equations = MATH.findall(before)
    if MATH.findall(after) != equations:
        raise ValueError("MathML changed")
    if '<span class="math ' in WRAPPED.sub('', after):
        raise ValueError("Missing native math in a wrapper")
    if '<main ' not in after or '</main>' not in after:
        raise ValueError("Missing course content")

    prefix = '/asi-stack-book' if 'name="book-root"' in after else ''
    def links(html):
        return {h.removeprefix(prefix) if prefix and h.startswith(prefix+'/') else h
                for h in LINK.findall(html.split('<main ',1)[1].split('</main>',1)[0])}

    # The Site moves the skip link ahead of the main content.
    citations=set(re.findall(r'<a\b[^>]*? data-reference="([^"]+)"',after.split('<main ',1)[1].split('</main>',1)[0]))
    if any(not (urlsplit(link).netloc or urlsplit(link).scheme) for link in citations):
        raise ValueError("Lost local link")
    if any(urlsplit(link).netloc or urlsplit(link).scheme for link in links(after)):
        raise ValueError("Active external course destination")
    if links(before) - links(after) - citations - {'#quarto-document-content'}:
        raise ValueError("Missing course links")
    if 'id="quarto-document-content"' not in after or 'href="#quarto-document-content"' not in after:
        raise ValueError("Missing skip destination or link")
    if before.count('class="asi-diagram-text"') != after.count('class="asi-diagram-text"'):
        raise ValueError("Missing accessible diagram")
    return len(equations), links(after)


def compare(pages, site):
    index = {r["href"] for r in json.loads((site / 'search.json').read_bytes())}
    home = {urljoin('/', href).removeprefix('/asi-stack-book') for href in LINK.findall((site / 'index.html').read_text())}
    for course, count in [('training', 9), ('inference', 13)]:
        lessons = sorted((pages / course).glob('*.html'))
        if len(lessons) != count or f'/{course}/guide.html' not in home:
            raise ValueError(f'Incomplete {course} or missing guide')
        total = resolved = 0
        for lesson in lessons:
            name = lesson.relative_to(pages).as_posix()
            if name not in index:
                raise ValueError(f'Unindexed {name}')
            n, links = check_page(lesson.read_text(), (site / name).read_text())
            if lesson.name != 'guide.html' and n == 0:
                raise ValueError(f'No equations in {name}')
            total += n
            for link in links:
                uri = urlsplit(urljoin('/' + name, link))
                if uri.netloc or uri.scheme:
                    continue
                target = site / unquote(uri.path).lstrip('/')
                if target.is_dir():
                    target /= 'index.html'
                if not target.is_file() or (uri.fragment and
                        f'id="{unquote(uri.fragment)}"' not in target.read_text()):
                    raise ValueError((name, link))
                resolved += 1
        print(course, count, 'pages,', total, 'native equations,', resolved, 'local destinations')


def controls():
    page = ('<a href="#quarto-document-content"></a><main id="quarto-document-content">'
            '<span class="math inline"><math><mn>1</mn></math></span>'
            '<a href="guide.html">Guide</a></main>')
    check_page(page, page)
    remote = page.replace('guide.html','https://example.org/')
    check_page(remote,remote.replace('href="https','data-reference="https'))
    try:
        check_page(remote,remote)
    except ValueError:
        pass
    else:
        raise ValueError('Active external course link')
    for original, altered in [(page, page.replace('1', '2')),
                              (page, page.replace('href="guide.html"', '')),
                              (page, page.replace('</main>', '<span class="math inline">x</span></main>'))]:
        try:
            check_page(original, altered)
        except ValueError:
            continue
        raise ValueError('Accepted damaged course')


if __name__ == '__main__':
    controls()
    compare(*map(Path, sys.argv[1:]))
