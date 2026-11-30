"""Read pages and search titles in the frozen public book snapshot."""

import argparse
import fcntl
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit

HERE = Path(__file__).resolve().parent
BOOK = "https://corbensorenson.github.io/asi-stack-book/"
TOOL = "products/evidence-registry/release-trace.py"


class Page(HTMLParser):
    def __init__(self, fragment, url):
        super().__init__()
        self.fragment = fragment
        self.url = url
        self.stack = []
        self.output = []
        self.href = None
        self.found = False

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag in {"meta", "link", "hr", "br", "img", "input", "source", "wbr", "area", "embed", "param", "col"}:
            return
        prefix = self.stack[-1][1] if self.stack else False
        capture = fields.get("id") == self.fragment if self.fragment else tag == "main"
        self.found |= capture
        active = (prefix or capture) and tag not in {"script", "style", "svg", "template"}
        self.stack.append((tag, active))
        if active and tag == "a" and fields.get("href"):
            self.href = urljoin(self.url, fields["href"])
        if active and tag in {"div", "p", "h1", "h2", "h3", "h4", "li", "tr", "section", "details"}:
            self.output.append("\n")
        if active and tag in {"th", "td"}:
            self.output.append(" | " if self.output[-1:] != ["\n"] else "")

    def handle_endtag(self, tag):
        if tag == "a" and self.href:
            self.output.append(" <" + self.href + ">")
            self.href = None
        for index in range(len(self.stack)-1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        if self.stack and self.stack[-1][1]:
            self.output.append(data)


def read_source(args, parser, shared, catalog, external):
    if args.search:
        words = set(re.findall(r"[a-z0-9]+", " ".join(args.search).lower()))
        ranked = sorted(((len(words & set(re.findall(r"[a-z0-9]+", title.lower()))), url, title)
                         for url, title in catalog.items()), reverse=True)
        output = "".join(f"{title} <{BOOK}{url}>\n" for score, url, title in ranked[:12] if score).encode()
        path = "--search " + " ".join(args.search)
        byte_count = len(output)
        raw_sha = hashlib.sha256(output).hexdigest()
    else:
        url = urlsplit(urljoin(BOOK, TOOL if args.url == "release-trace.py" else args.url))
        base = urlsplit(BOOK)
        if args.url in external:
            path = external[args.url]
        elif (url.scheme, url.netloc) == (base.scheme, base.netloc) and url.path.startswith(base.path):
            path = url.path.removeprefix(base.path) or "index.html"
            if path.endswith("/"):
                path += "index.html"
            if path not in catalog:
                parser.error("this route has no retained source in this reader")
        else:
            parser.error("choose a book URL")
        source = (shared / path).resolve()
        if not source.is_relative_to(shared):
            parser.error("source must be within the retained snapshot")
        body = source.read_bytes()
        byte_count = len(body)
        raw_sha = hashlib.sha256(body).hexdigest()
        output = body
        if path.endswith(".html"):
            page = Page(unquote(url.fragment), BOOK + path)
            page.feed(body.decode())
            if not page.found:
                parser.error("missing section")
            chunks = [" ".join(line.split()) for line in "".join(page.output).splitlines()]
            output = "\n".join(chunk for chunk in chunks if chunk).encode()
        if url.fragment:
            path += "#" + url.fragment
    receipt = dict(path=path, bytes=byte_count, sha256=raw_sha, delivered_bytes=len(output),
                   delivered_sha256=hashlib.sha256(output).hexdigest())
    return output, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", default="index.html")
    parser.add_argument("destination", nargs="?", type=Path)
    parser.add_argument("--search", nargs="+")
    args = parser.parse_args()
    shared = Path((HERE / ".snapshot").read_text().strip()).resolve()
    catalog = json.loads((HERE / "catalog.json").read_text())
    external_file = HERE / "external.json"
    external = json.loads(external_file.read_text()) if external_file.is_file() else {}
    with (HERE / "opens.jsonl").open("a+") as journal:
        fcntl.flock(journal.fileno(), fcntl.LOCK_EX)
        journal.seek(0)
        if sum(1 for _ in journal) >= 8:
            parser.error("source limit reached")
        output, receipt = read_source(args, parser, shared, catalog, external)
        if args.destination:
            if not args.destination.resolve().is_relative_to(HERE):
                parser.error("destination must be within this workspace")
            with args.destination.open("xb") as stream:
                stream.write(output)
        journal.write(json.dumps(receipt) + "\n")
    if not args.destination:
        sys.stdout.buffer.write(output + b"\n")


if __name__ == "__main__":
    main()
