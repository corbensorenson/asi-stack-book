"""Put the current Reader's skip link before Quarto's navigation in static HTML."""

from pathlib import Path
import re


def position_skip(html: str, *, chapter: bool) -> str:
    # Quarto inserts include-before-body inside main, after both sidebars.
    links = re.findall(r'<a class="asi-reader-skip" href="#quarto-document-content">[^<]+</a>', html)
    body = re.search(r"<body\b[^>]*>", html)
    main = re.search(r'<main\b[^>]*\bid="quarto-document-content"[^>]*>', html)
    if len(links) != 1 or not body or not main or main.start() <= body.end():
        raise ValueError("Expected one Reader skip link, a body and the main landmark")
    if "tabindex=" not in main.group():
        html = html.replace(main.group(), main.group()[:-1] + ' tabindex="-1">', 1)
    if not html[body.end():].lstrip().startswith(links[0]):
        html = html.replace(links[0], "", 1)
        html = html[:body.end()] + "\n" + links[0] + html[body.end():]

    # The mobile contents button needs JavaScript. Keep a native route back.
    guide = '<noscript><a href="../index.html">Reader guide</a></noscript>'
    if chapter and guide not in html:
        marker = '<span aria-current="page">Human Reader</span>'
        if html.count(marker) != 1:
            raise ValueError("Missing Reader edition selector")
        html = html.replace(marker, marker + "\n  " + guide)
    return html


if __name__ == "__main__":
    book = Path(__file__).resolve().parent / "_book"
    for page in sorted([*book.glob("*.html"), *book.glob("chapters/*.html")]):
        source = page.read_text(encoding="utf-8")
        result = position_skip(source, chapter=page.parent.name == "chapters")
        if source != result:
            page.write_text(result, encoding="utf-8")
