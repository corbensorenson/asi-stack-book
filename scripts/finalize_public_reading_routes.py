#!/usr/bin/env python3
"""Bind generated reading routes to the rendered site and tested source revision."""

from __future__ import annotations

import argparse
import agent_reading
import research_dictionary
from hashlib import sha256
from html import escape, unescape
import json
from pathlib import Path
import posixpath
import re
import subprocess
from urllib.parse import quote, urlsplit, urlunsplit

from implementation_readings import EXERCISES
from html.parser import HTMLParser
from projection_files import ProjectionFiles
from validate_chapter_consolidation_sequence import RETIRED_CHAPTER_STUBS
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/corbensorenson/asi-stack-book"
LOG = "docs/project_improvements.md"
ROADMAP = "docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md"
SOURCE_APP = "appendices/H_external_sources.html"
CLAIM_APP = "appendices/C_claim_evidence_matrix.html"
GRAPH = "products/evidence-registry/knowledge-graph"
CATALOG = "evidence-catalog.json"
SEARCH_INDEXES = ("search.json", "reader/search.json", "papers/search.json")
QUARTO_SEARCH_SCRIPT = "site_libs/quarto-search/quarto-search.js"
SEARCH_ADAPTER_ASSETS = ("assets/research-evidence-search.js", "assets/quarto-evidence-search.js")
ADAPTER_END = "/* End ASI Stack evidence-search adapter. */\n"
EVIDENCE_LABELS = {
    "study": "Research study",
    "study_run": "Study run",
    "local_experiment": "Local model experiment",
    "transition": "Bounded claim",
    "evidence_passage": "Evidence passage",
    "evidence_case": "Paired case",
    "proof_target": "Proof target",
}

# These are section identities hidden by the technical Condensed projection.
RESEARCH_SECTIONS = {
    "chapter-status", "drafting-guardrail", "codex-test-plan", "external-literature-queue",
    "source-crosswalk", "claim-labels", "why-codex-tests-matter", "formalization-hooks",
    "claim-source-mapping-status",
}

def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def log_projection(site: Path, commit: str, tracked: set[str], *,
                   source: str = LOG, changed: frozenset[str] = frozenset()) -> str:
    text = (ROOT / source).read_text(encoding="utf-8")

    def rewrite(match: re.Match[str]) -> str:
        link = urlsplit(match["url"])
        if link.scheme or link.netloc or not link.path or link.path.startswith("/"):
            return match[0]
        path = posixpath.normpath(posixpath.join("docs", link.path))
        if path == ".." or path.startswith("../"):
            raise ValueError(f"Reference outside repository in {source}: {match['url']}")
        rendered = path
        if path.startswith("editions/reader_manuscript/current/"):
            rendered = "reader/" + path.removeprefix("editions/reader_manuscript/current/")
        if rendered.endswith(".qmd"):
            rendered = rendered.removesuffix(".qmd") + ".html"
        if (site / rendered).is_dir():
            rendered = rendered.rstrip("/") + "/index.html"
        # Both Markdown pages are produced by this pass. A fresh render
        # must resolve their cross-links exactly as the later check does.
        if rendered in {LOG, ROADMAP} or (site / rendered).is_file():
            target = posixpath.relpath(rendered, "docs")
        elif source == ROADMAP and (path in changed or path not in tracked) and (ROOT / path).is_file():
            # The base commit cannot supply a new local file or a new section
            # of an edited file. Give the checkout location until committed.
            fragment = f"#{link.fragment}" if link.fragment else ""
            return f"{match['label']} (working copy `{path}{fragment}`)"
        elif path in tracked:
            target = f"{REPO}/blob/{commit}/{quote(path)}"
        elif any(name.startswith(path.rstrip("/") + "/") for name in tracked):
            target = f"{REPO}/tree/{commit}/{quote(path)}"
        else:
            raise ValueError(f"Unresolved link in {source}: {match['url']}")
        return match["prefix"] + urlunsplit((*urlsplit(target)[:3], link.query, link.fragment)) + ")"

    if source == ROADMAP:
        return re.sub(r"(?P<prefix>\[(?P<label>[^\[\]]+)\]\()(?P<url>[^\s)]+)\)", rewrite, text)
    text = re.sub(r"(?P<prefix>\]\()(?P<url>[^\s)]+)\)", rewrite, text)
    return f"[Read this audit on GitHub]({REPO}/blob/{commit}/{LOG}).\n\n{text}"


def evidence_entries(site: Path, commit: str) -> list[dict]:
    directory = site / GRAPH
    manifest = load(directory / "manifest.json")
    raw = (directory / CATALOG).read_bytes()
    catalog = json.loads(raw)
    if (manifest.get("evidence_catalog") != CATALOG or manifest["source_commit"] != commit
            or catalog["source_commit"] != commit or catalog["snapshot_id"] != manifest["snapshot_id"]
            or manifest["files"][CATALOG]["sha256"] != sha256(raw).hexdigest()):
        raise ValueError("Evidence search catalog differs from the site's graph snapshot or source revision")
    pages = {}
    entries = []
    for record in catalog["records"]:
        title = record.get("citation_title", record["title"])
        category = EVIDENCE_LABELS[record["kind"]]
        body = " ".join(record[key] for key in ("question", "summary", "limit", "disposition") if record.get(key))
        aliases = [record["id"], record["id"].split(":", 1)[1],
                   *record.get("aliases", []), *record.get("unmeasured", [])]
        for position, destination in enumerate([{"url": record["url"]}, *record.get("locators", [])]):
            uri = urlsplit(destination["url"])
            if uri.scheme or uri.netloc or uri.path.startswith("/") or ".." in Path(uri.path).parts:
                raise ValueError(f'Invalid research search destination: {destination["url"]}')
            if uri.path not in pages:
                pages[uri.path] = (site / uri.path).read_text(encoding="utf-8")
            if uri.fragment and f'id="{uri.fragment}"' not in pages[uri.path]:
                raise ValueError(f'Research search anchor missing: {destination["url"]}')
            if record.get("measurement") == "Case identifier":
                # The full graph packet retains outcomes, source, scope and citation.
                # Search only needs the exact identity and its landing page.
                compact = {key: record[key] for key in ("id","title","aliases","measurement","url")}
                entries.append({"objectID": "asi-evidence:" + record["id"], "href": destination["url"],
                                "title": title, "section": category, "text": record["question"], "crumbs": [],
                                "evidence_id":record["id"], "evidence_kind":category, "asi_scope":"evidence",
                                "evidence_primary":True, "evidence":compact})
                continue
            entries.append({"objectID": f'asi-evidence:{record["id"]}:{destination["url"]}',
                            "href": destination["url"], "title": title,
                            "section": destination.get("label", category),
                            "text": " ".join((body, *aliases)), "crumbs": [],
                            "evidence_id": record["id"], "evidence_kind": category, "asi_scope": "evidence",
                            "evidence_primary": position == 0, "evidence": record})
    return entries


def scientific_identifiers(site):
    """Index each scored claim and every returned paper, including unfeatured cases."""
    registry = "products/evidence-registry"
    release = [json.loads(line) for line in (ROOT / "experiments/scifact_citation_check/reserved.jsonl").read_text().splitlines()]
    fresh = load(ROOT / "experiments/scifact_retrieval_followup/cases.json")["cases"]
    selection = load(ROOT / "experiments/scifact_three_papers/observations.json")["cases"]
    entries = []
    for study, run, records in (("scientific-citation", "scifact-release", release),
                                ("citation-retrieval", "fresh-citation-retrieval", fresh),
                                ("citation-retrieval", "three-paper-selection", selection)):
        path = f"{registry}/study-{study}.html"
        html = (site / path).read_text()
        for row in records:
            claim = str(row["id"])
            candidates = row.get("candidates") or row.get("arms", {}).values() or [row]
            papers = sorted({str(a["doc"]) for a in candidates})
            for suffix in (("",) if study == "citation-retrieval" else ("-triage","-publication")):
                anchor = f"run-{run}--case-{claim}{suffix}"
                if f'id="{anchor}"' not in html:
                    raise ValueError(f"Scientific identifier destination missing: {anchor}")
                entries.append({"objectID":"asi-evidence:identifier:"+anchor, "href":path+"#"+anchor,
                                "identifier_keys":["claim:"+claim, *["paper:"+paper for paper in papers]],
                                "title":f"SciFact claim {claim}" + suffix.replace("-", " · "),
                                "section":"Paired study case", "text":"Returned paper IDs: " + ", ".join(papers),
                                "asi_scope":"evidence","crumbs":[]})
    return entries


# Quarto exposes these fields to Mermaid, which builds the SVG in the browser.
# Keep the same reading available from a saved page even if the SVG never loads.
CHART_SOURCE = re.compile(
    r'(?:<details class="asi-diagram-text">.*?</details>\s*)?'
    r'<div(?: data-diagram-source)?>\s*'
    r'(?P<chart><pre class="mermaid mermaid-js">(?P<body>.*?)</pre>)\s*</div>',
    re.S,
)


def diagram_readings(text: str) -> str:
    """Provide one keyboard-accessible reading per chart without duplicating agent text."""
    def render(match: re.Match) -> str:
        def field(name: str) -> str:
            rows = re.findall(r"^[ \t]*" + name + r":[ \t]*(.*)$", match["body"], re.M)
            if len(rows) != 1 or not rows[0].strip():
                raise ValueError(f"Expected a single Mermaid {name} in the rendered diagram")
            return escape(unescape(rows[0].strip()), quote=False)

        return (
            '<details class="asi-diagram-text">'
            f'<summary>Diagram in words · {field("accTitle")}</summary>'
            f'<p>{field("accDescr")}</p></details>\n'
            f'<div data-diagram-source>\n{match["chart"]}\n</div>'
        )

    result, count = CHART_SOURCE.subn(render, text)
    if count != text.count('<pre class="mermaid mermaid-js">') or count != result.count('class="asi-diagram-text"'):
        raise ValueError("Unexpected Quarto diagram markup or stale text reading")
    return result


def edition_link(text: str, route: dict, pairs: list[dict]) -> str:
    """Bind the static destination and any narrower passage links to this page."""
    text = re.sub(r'\n<!-- edition-link -->.*?<!-- /edition-link -->', '', text, flags=re.S)
    header = re.search(r'<header id="title-block-header"[^>]*>.*?</header>', text, re.S)
    if not header:
        raise ValueError("Missing chapter title for " + route["chapter_id"])
    passages = {}
    for row in pairs:
        path, anchor = agent_reading.section_target(row["technical"])
        if path != route["technical_path"]:
            continue
        if not anchor or anchor in passages or not row["reader"].startswith("reader/"):
            raise ValueError("Invalid alternate reading for " + path)
        agent_reading.section_target(row["reader"])
        passages[anchor] = row["reader"]
    link = (
        '\n<!-- edition-link --><nav id="edition-link" aria-label="Other edition"'
        f' data-chapter="{escape(route["chapter_id"])}"'
        f' data-passages="{escape(json.dumps(passages, separators=(",", ":")))}">'
        f'<a href="../reader/{escape(route["reader_path"])}">Read the corresponding Reader unit</a>. '
        'This page shows the full technical chapter. Open Chapter status for evidence limits.'
        '</nav><!-- /edition-link -->'
    )
    return text[:header.end()] + link + text[header.end():]


def chapter_exercise(text: str, chapter: dict) -> str:
    """Keep a stable route to the corresponding practical exercise in Appendix K."""
    text = re.sub(r'\n<!-- implementation-exercise -->.*?<!-- /implementation-exercise -->', '', text, flags=re.S)
    owner = chapter["id"]
    if owner not in EXERCISES:
        return text
    headings = list(re.finditer(r'<h2\b[^>]*data-anchor-id="minimum-viable-implementation"[^>]*>.*?</h2>', text, re.S))
    if len(headings) != 1:
        raise ValueError(f"{owner}: expected one minimum implementation heading")
    offset = headings[0].end()
    label = "Try the local check" if EXERCISES[owner].unit_id else "Work through the example"
    url = f"../appendices/K_implementation_horizons.html#check-{owner}"
    link = (
        '\n<!-- implementation-exercise --><p id="implementation-exercise">'
        f'<a href="{escape(url)}">{label}</a> and see what remains to test.'
        '</p><!-- /implementation-exercise -->'
    )
    return text[:offset] + link + text[offset:]


def chapter_readings(text: str, chapter: dict, inventory: dict) -> str:
    """Place the selected readings beside the chapter's full assignment table."""
    text = re.sub(r'\n<!-- chapter-readings -->.*?<!-- /chapter-readings -->', '', text, flags=re.S)
    links = []
    for row in chapter.get("claim_source_mappings", []):
        review = row.get("passage_correction") or row.get("external_reading") or row.get("author_reading")
        if not review:
            continue
        sid = row["source_id"]
        source = inventory[sid]
        label = source.get("citation_label") or source["title"]
        page = "G_corben_source_corpus" if review["basis"] == "author_note" else "H_external_sources"
        href = f"../appendices/{page}.html#reading-{sid}"
        links.append((label.casefold(), f'<li><a href="{escape(href)}">{escape(label)}</a></li>'))
    if not links:
        return text
    headings = list(re.finditer(r'<h2\b[^>]*data-anchor-id="source-crosswalk"[^>]*>.*?</h2>', text, re.S))
    if len(headings) != 1:
        raise ValueError(f'{chapter["id"]}: expected one source crosswalk heading')
    rows = "\n".join(link for _, link in sorted(links))
    block = (
        '\n<!-- chapter-readings -->\n<details id="chapter-readings">\n'
        f'<summary>Check the evidence for this chapter ({len(links)})</summary>\n'
        '<p>Follow a source to the passage, its limits and the claims that use it. '
        'The table below lists the chapter’s sources.</p>\n'
        f'<ul>\n{rows}\n</ul>\n</details>\n<!-- /chapter-readings -->'
    )
    offset = headings[0].end()
    return text[:offset] + block + text[offset:]


def defer_reader_overlays(site, files, sources):
    asset = (ROOT / "assets/reader-overlays.html").read_text(encoding="utf-8")
    payload = json.loads(asset.split(">", 1)[1].rsplit("</script>", 1)[0])
    operations = defaultdict(list)
    for operation in payload["operations"]:
        operations[operation["target_file"]].append(operation)
    pattern = re.compile(r'<script type="application/json" id="asi-reader-overlays"[^>]*>.*?</script>', re.S)
    for source in sources:
        page = site / Path(source).with_suffix(".html")
        text = files.text(page)
        selected = operations.get(source, [])
        data = dict(payload, operation_count=len(selected), operations=selected)
        attributes = ""
        if selected:
            encoded = agent_reading.serialize(data)
            digest = sha256(encoded.encode()).hexdigest()[:16]
            path = f"assets/condensed/{Path(source).stem}-{digest}.js"
            files.write(site / path, "window.asiReaderOverlayPayload = " + encoded.strip() + ";\n")
            relative = posixpath.relpath(path, Path(source).parent.as_posix())
            attributes = f' data-src="{relative}"'
            data = dict(data, operation_count=0, operations=[])
        inline = agent_reading.serialize(data).replace("</script", "<\\/script")
        tag = f'<script type="application/json" id="asi-reader-overlays"{attributes}>{inline}</script>'
        updated, count = pattern.subn(lambda _: tag, text)
        if count != 1:
            raise ValueError(f"Expected one reader overlay include in {page}")
        files.write(page, updated)


def write_case_lookup(site, directory, rows, files):
    """Place exact case names and identifiers in deterministic lookup shards."""
    shards = [defaultdict(list) for _ in range(32)]
    for row in rows:
        keys = set(row.get("identifier_keys", ())) - {key for key in row.get("identifier_keys", ()) if key.startswith("term:")}
        evidence = row.get("evidence", {})
        if evidence.get("kind") == "evidence_case" or row.get("evidence_kind") == "Paired case":
            for key in (evidence.get("id"), row.get("evidence_id"), *evidence.get("aliases", ())):
                if key:
                    keys.add(key.lower())
                    keys.add(key.lower().split(":", 1)[-1])
        if not keys:
            continue
        entry = {key: row[key] for key in ("href", "title", "section", "text", "crumbs",
                                          "evidence_id", "evidence_kind") if key in row}
        for key in keys:
            if key.isascii():
                bucket = 0
                for char in key:
                    bucket = (31 * bucket + ord(char)) % len(shards)
                shards[bucket][key].append(entry)
    for index, shard in enumerate(shards):
        files.write(site / directory / "case-lookup" / f"{index:02d}.json",
                    json.dumps(shard, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n")


def index_projection(site: Path, index: str, entries: list[dict], *, source=None) -> str:
    rows = []
    research_rows = set()
    originals = load(site / index) if source is None else list(source)
    # Quarto replaces rows by URL. A partial render can leave the previous
    # projected URL alongside fresh rows at the original section URL.
    fresh = {
        (item["objectID"], item["href"])
        for item in originals
        if "asi_scope" not in item and not item["objectID"].startswith("asi-evidence:")
    }
    for original in originals:
        if original["objectID"].startswith("asi-evidence:"):
            continue
        row = original.copy()
        target = urlsplit(row["href"])
        row["asi_scope"] = "history" if target.path == "appendices/F_changelog.html" else "reading"
        if target.path.startswith("chapters/") and target.fragment in RESEARCH_SECTIONS:
            if target.query == "view=ai" and original.get("asi_scope") == "reading":
                unprojected = target._replace(query="").geturl()
                if (row["objectID"], unprojected) in fresh:
                    continue
            if not target.query:
                row["href"] = urlunsplit(("", "", target.path, "view=ai", target.fragment))
            # Keep distinct fresh excerpts even when they share a destination.
            key = json.dumps(row, sort_keys=True, ensure_ascii=False)
            if key in research_rows:
                continue
            research_rows.add(key)
        rows.append(row)

    directory = posixpath.dirname(index) or "."
    local_alternates = {}
    if directory != ".":
        for row in entries:
            if "evidence_id" in row and urlsplit(row["href"]).path.startswith(directory + "/"):
                local_alternates.setdefault(row["evidence_id"], row["objectID"])
    local = []
    for row in entries:
        target = urlsplit(row["href"])
        href = urlunsplit(("", "", posixpath.relpath(target.path, directory), target.query, target.fragment))
        preferred = local_alternates.get(row.get("evidence_id"))
        local.append({**row, "href": href, **({"evidence_primary": row["objectID"] == preferred} if preferred else {})})
    return json.dumps(local + rows, ensure_ascii=False, separators=(",", ":")) + "\n"


def quarto_search_links(text: str, adapter: str) -> str:
    # The pinned Quarto template only recognizes ?q=. A result already carrying
    # a reading-mode query has &q=, so the template appends a second search term.
    old = """if (item.text && item.href && !item.href.includes('?q=')) {
                const [main, hash] = item.href.split('#')
                const hashAppend = hash ? '#' + hash : ''
                item.href = main + '?q=' + encodeURIComponent(state.query) + hashAppend
              }"""
    fixed = """if (item.text && item.href && !new URL(item.href, document.baseURI).searchParams.has(kQueryArg)) {
                const [main, hash] = item.href.split('#')
                const hashAppend = hash ? '#' + hash : ''
                item.href = main + (main.includes('?') ? '&' : '?') + 'q=' + encodeURIComponent(state.query) + hashAppend
              }"""
    text = text.split(ADAPTER_END, 1)[-1]

    def render(before: str, after: str) -> None:
        nonlocal text
        if text.count(before) == 1:
            text = text.replace(before, after)
        elif text.count(after) != 1:
            raise ValueError("The pinned Quarto search integration points have changed")

    render(old, fixed)
    render('            const baseHref = hrefParts[0];',
           '            const baseHref = item.evidenceId || hrefParts[0];')
    render('  window.history.replaceState({}, "", replacementUrl);\n}',
           '  window.history.replaceState({}, "", replacementUrl);\n'
           '  // Preserve the copied search URL after Quarto has resolved the page links.\n'
           '  window.addEventListener("load", () => {\n'
           '    const sharedUrl = new URL(window.location);\n'
           '    sharedUrl.searchParams.set(kQueryArg, kQuery);\n'
           '    window.history.replaceState(window.history.state, "", sharedUrl);\n'
           '  }, { once: true });\n}')
    previous = """return asiReadSearchData().then(() =>
                asiSearchResults(query, state.context.asiScope || "", fuseSearchOptions));"""
    lookup = 'return asiLookup(query, asiCurrentScope(state), fuseSearchOptions, refresh);'
    text = text.replace('return asiLookup(query, state.context.asiScope || "", fuseSearchOptions, refresh);', lookup)
    if previous in text:
        render(previous, lookup)
    else:
        render("""return readSearchData().then(function (fuse) {
                return fuseSearch(query, fuse, fuseSearchOptions);
              });""", lookup)
    render('                language["search-no-results-text"]',
           '                [asiSearchScopes(createElement, state, setContext, refresh), '
           'language["search-no-results-text"]]')
    render('                  `${count} ${language["search-matching-documents-text"]}`',
           '                  [asiSearchScopes(createElement, state, setContext, refresh), '
           '`${count} ${language["search-matching-documents-text"]}`]')
    return adapter + "\n" + ADAPTER_END + text


def book_citation_entries(site: Path, chapters: list[dict], sources: list[dict]) -> list[dict]:
    pages = {name: (site / name).read_text(encoding="utf-8") for name in (SOURCE_APP, CLAIM_APP)}
    entries = []
    def add(title: str, section: str, text: str, page: str, anchor: str) -> None:
        if page not in pages:
            pages[page] = (site / page).read_text(encoding="utf-8")
        if f'id="{anchor}"' not in pages[page]:
            raise ValueError(f"Search target missing: {page}#{anchor}")
        href = f"{page}#{anchor}"
        entries.append({"objectID": f"asi-evidence:{href}", "href": href, "title": title,
                        "section": section, "text": text, "crumbs": []})

    for source in sources:
        if source.get("priority") == "external_literature":
            add(source["id"], "External source", source["title"], SOURCE_APP, source["id"])
    for chapter in chapters:
        claim = chapter["id"] + ".core"
        add(claim, "Core claim", chapter["title"], CLAIM_APP, claim)
    return entries


def search_identifiers(site, commit):
    identifiers = scientific_identifiers(site)
    dictionary = load(site / GRAPH / "dictionary.json")
    if dictionary["source_commit"] != commit:
        raise ValueError("Dictionary revision differs")
    for term in dictionary["terms"]:
        identifiers.append(dict(objectID="asi-evidence:dictionary:"+term["id"], href=term["url"],
                                title=term["term"], section="AI dictionary", text=term["definition"], crumbs=[],
                                dictionary_record=True, identifier_keys=["term:"+name.casefold() for name in (term["term"],*term["aliases"])]))
    return identifiers


def project_search(site, index, entries, adapter, files):
    projected = index_projection(site, index, entries, source=json.loads(files.text(site / index)))
    files.write(site / index, projected)
    rows = json.loads(projected)
    small = [row for row in rows if row.get("dictionary_record") or (
        row.get("evidence_primary") and row.get("evidence", {}).get("measurement") != "Case identifier")]
    write_case_lookup(site, Path(index).parent, rows, files)
    files.write(site / Path(index).with_name("evidence-search.json"),
                json.dumps(small, ensure_ascii=False, separators=(",", ":")) + "\n")
    script = site / Path(index).parent / QUARTO_SEARCH_SCRIPT
    files.write(script, quarto_search_links(files.text(script), adapter))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", required=True, type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    site = args.site.resolve()
    try:
        project_routes(site, write=not args.check)
    except ValueError as exc:
        parser.error(str(exc))
    print("Public documentation, citation paths and evidence search are bound to the site.")


def build_identity(page: str, status: dict) -> str:
    """Identify the assembled artifact without implying that deployment took place."""
    commit = status["source_commit"]
    if not re.fullmatch("[a-f0-9]{40}", commit):
        raise ValueError("expected a full build revision")
    context, tree = status["build_context"], status["source_tree_state"]
    if (context, tree) == ("tested_commit", "clean"):
        label = "Clean build from commit"
    elif context == "local_worktree" and tree in ("dirty", "clean"):
        label = "Local build with changes based on" if tree == "dirty" else "Local build from"
    else:
        raise ValueError("inconsistent build context and tree state")
    stamp = escape(status["build_timestamp"])
    identity = (
        f'<p id="edition-build">{label} <code>{commit}</code>. '
        f'Build timestamp <time>{stamp}</time>. '
        'Publication and remote verification require separate records.</p>'
    )
    marker = r'<p id="edition-build">.*?</p>'
    if page.count('id="edition-build"') != 1 or not re.search(marker, page, re.DOTALL):
        raise ValueError("expected a single edition build paragraph")
    return re.sub(marker, lambda _: identity, page, flags=re.DOTALL)


class RetiredRoute(HTMLParser):
    """Check both automatic navigation and the ordinary link a visitor can follow."""

    def __init__(self):
        super().__init__()
        self.refresh = []
        self.canonical = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        row = dict(attrs)
        if tag == "meta" and (row.get("http-equiv") or "").lower() == "refresh":
            self.refresh.append(row.get("content"))
        if tag == "link" and "canonical" in (row.get("rel") or "").lower().split():
            self.canonical.append(row.get("href"))
        if tag == "a":
            self.links.append(row.get("href"))


def project_retired_chapters(site: Path, chapters: list[dict], tracked: set[str],
                              files: ProjectionFiles) -> None:
    """Retain only declared redirects. Quarto may exclude all source chapter HTML."""
    active = {str(Path(row["file"]).with_suffix(".html")) for row in chapters}
    outputs = {}
    for old, current in RETIRED_CHAPTER_STUBS.items():
        name, destination = f"chapters/{old}.html", f"{current}.html"
        target = "chapters/" + destination
        if name in active or target not in active or not (site / target).is_file():
            raise ValueError(f"invalid retirement or unavailable current chapter {name} -> {target}")
        source = ROOT / name
        if (name not in tracked or not source.is_file() or source.is_symlink()
                or source.parent.is_symlink()):
            raise ValueError(f"missing ordinary tracked redirect {name}")
        text = source.read_bytes().decode("utf-8")
        page = RetiredRoute()
        page.feed(text)
        page.close()
        if (page.refresh != ["0; url=" + destination] or page.canonical != [destination]
                or destination not in page.links):
            raise ValueError(f"redirect does not preserve the recorded destination {name} -> {target}")
        outputs[site / name] = text
    for path, text in outputs.items():
        files.write(path, text)



def project_course(site: Path, files: ProjectionFiles, course: dict, name: str) -> None:
    """Give the unnumbered lessons the same diagram controls as the reference."""
    pages = [course["guide"], *course["chapters"]]
    if name not in ("training", "inference") or any(
            not re.fullmatch(rf"{name}/[a-z][a-z-]+[.]qmd", page) for page in pages):
        raise ValueError(f"Invalid {name} course path")
    defer_reader_overlays(site, files, pages)
    for source in pages:
        page = site / Path(source).with_suffix(".html")
        files.write(page, diagram_readings(files.text(page)))


def project_training_course(site: Path, files: ProjectionFiles, course: dict) -> None:
    project_course(site, files, course, "training")


def reader_practice_links(html, path):
    """Bind the Reader's public deep links to this same edition, including file previews."""
    for target in ("appendices/research-experiment-templates.html", "architecture/index.html"):
        relative = posixpath.relpath(target, posixpath.dirname("reader/"+path))
        html = html.replace('href="'+agent_reading.BOOK+target, 'href="'+relative)
    return html


def project_routes(site: Path, *, write: bool) -> set[str]:
    """Return exactly the routes produced by this pass, including unchanged exports."""
    status = load(site / "status/canonical-public-status.json")
    commit = status["source_commit"]
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Canonical status must provide a full source commit.")
    tracked = set(subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", commit], cwd=ROOT, text=True, timeout=30
    ).splitlines())
    structure = load(ROOT / "book_structure.json")
    chapters = [chapter for part in structure["parts"] for chapter in part["chapters"]]
    notes = (site / SOURCE_APP).read_text(encoding="utf-8")
    files = ProjectionFiles(write=write)
    from architecture_guide import project
    project(site, files)
    project_retired_chapters(site, chapters, tracked, files)
    files.write(site / LOG, log_projection(site, commit, tracked))
    changed = frozenset(subprocess.check_output(
        ["git", "diff", "--name-only", "-z", commit, "--"],
        cwd=ROOT, text=True, timeout=30).split("\0"))
    files.write(site / ROADMAP, log_projection(site, commit, tracked, source=ROADMAP, changed=changed))
    files.write(site / SOURCE_APP, re.sub(
        re.escape(REPO) + r"/blob/(?:main|[0-9a-f]{40})/sources/source_notes/",
        f"{REPO}/blob/{commit}/sources/source_notes/", notes
    ))
    defer_reader_overlays(site, files, [
        *structure["front_matter"], *(chapter["file"] for chapter in chapters),
        *(appendix["file"] for appendix in structure["appendices"]),
    ])
    landing = site / "index.html"
    files.write(landing, build_identity(diagram_readings(files.text(landing)), status))
    for name in ("training", "inference"):
        if course := structure.get(f"{name}_course"):
            project_course(site, files, course, name)
    sources = load(ROOT / "sources/source_inventory.json")
    inventory = {source["id"]: source for source in sources}
    from build_human_reader_public_site import route_map
    pairs = load(ROOT / agent_reading.EDITION_PAIRS)
    crosswalk = load(ROOT / "editions/reader_manuscript/current/conclusion_claim_crosswalk.json")
    expected = route_map(crosswalk)
    if load(site / "reader/route-map.json") != expected:
        raise ValueError("Rendered Reader map does not match the current owner crosswalk")
    routes = expected["routes"]
    by_source = {route["technical_source_file"]: route for route in routes}
    if len(by_source) != len(routes) or set(by_source) != {chapter["file"] for chapter in chapters}:
        raise ValueError("Reader map must cover each reference chapter exactly once")
    for chapter in chapters:
        page = site / Path(chapter["file"]).with_suffix(".html")
        route = by_source[chapter["file"]]
        if (route["chapter_id"] != chapter["id"] or page != site / route["technical_path"]
                or not (site / "reader" / route["reader_path"]).is_file()):
            raise ValueError("Mismatched Reader route for " + chapter["id"])
        text = edition_link(diagram_readings(files.text(page)), route, pairs)
        text = chapter_readings(text, chapter, inventory)
        files.write(page, chapter_exercise(text, chapter))
    research = evidence_entries(site, commit)
    citations = book_citation_entries(site, chapters, sources)
    adapter = "\n".join((ROOT / path).read_text(encoding="utf-8") for path in SEARCH_ADAPTER_ASSETS)
    identifiers = search_identifiers(site, commit)
    reader = load(ROOT / "editions/reader_manuscript/current/manifest.json")
    volumes = [(c["id"],c["title"],c["file"].replace(".qmd",".html")) for c in chapters]
    volumes += [("reader-first-lesson", "Make your first decision", "reader/first-lesson.html")]
    volumes += [(u["unit_id"],u["title"],"reader/"+u["source_file"].replace(".qmd",".html")) for u in reader["units"]]
    volumes += research_dictionary.practical_volumes(structure, ROOT)
    for path in ["index.html", *(v[2][7:] for v in volumes if v[2].startswith("reader/"))]:
        page = site / "reader" / path
        files.write(page, reader_practice_links(files.text(page), path))
    research_dictionary.subject_index(site, volumes, files, commit)
    agent_reading.publish(site, files, commit, lambda path: (ROOT / path).read_bytes())
    for index in SEARCH_INDEXES:
        entries = (citations + research if index == "search.json" else research) + identifiers
        project_search(site, index, entries, adapter, files)
    changes = files.changes(site)
    if changes:
        raise ValueError(f"Public reading routes are stale: {[row['path'] for row in changes]}")
    return {path.relative_to(site).as_posix() for path in files.outputs}


if __name__ == "__main__":
    main()
