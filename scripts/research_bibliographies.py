"""Export citation-manager records from the public inventory and verified publisher metadata."""
from html import escape
import json
import re

BOOK = "https://corbensorenson.github.io/asi-stack-book/"
REPO = "https://github.com/corbensorenson/asi-stack-book/blob/"
METADATA = "sources/bibliographic_metadata.json"


def paper_role(record: dict) -> str:
    """Keep project credit and book-derived work distinct from earlier inputs."""
    if record.get("lineage_role") == "derived_book_synthesis":
        return "Derived synthesis"
    if record["source_id"] == "answerability_atlas_synthesis" or record.get("lineage_role") == "project_working_paper":
        return "Project working paper"
    return "Original author paper"


# These are browsing groups for recorded descriptions. CSL publication types,
# editorial priorities and claim-level evidence judgments have separate owners.
FORM_GROUPS = {
    "Preprints, arXiv and working papers": """
        arxiv preprint research_preprint working_paper arxiv_and_official_project
    """,
    "Papers and articles": """
        conference_paper conference_paper_pdf workshop_paper arxiv_and_conference
        journal_article journal_paper paper_pdf research_paper research_article
        peer_reviewed_research_article provider_research_paper author_research_paper
    """,
    "Books, surveys and reviews": """
        book arxiv_book systematic_review systematic_review_and_meta_analysis
        research_survey peer_reviewed_review
    """,
    "Reports and white papers": """
        government_report government_research_report intergovernmental_health_report
        intergovernmental_policy_report intergovernmental_report international_consensus_report
        international_expert_report legislative_research_report official_research_report
        peace_and_security_research_report report research_report technical_report
        author_whitepaper author_architecture_whitepaper author_whitepaper_variant
        author_governance_whitepaper author_synthesis_whitepaper technical_whitepaper
    """,
    "Standards and specifications": """
        standard technical_standard government_standard draft_standard community_specification
        technical_specification author_technical_specification
    """,
    "Policy, law and agreements": """
        government_framework intergovernmental_agreement international_treaty law_primary
        official_guidance official_regulatory_guidance provider_policy
    """,
    "Software, documentation and releases": """
        official_docs official_documentation official_model_release official_product_documentation
        official_project_site official_software_and_documentation official_technical_documentation
        project_documentation software_repository vendor_documentation official_benchmark
    """,
    "Commentary, proposals and notices": """
        research_agenda peer_reviewed_research_agenda position_paper research_blog industry_article
        international_humanitarian_organization_position_paper official_standards_announcement
        official_standards_program conference_talk informational_rfc official_technical_note
    """,
    "Project records and collections": """
        local_project_record local_project_snapshot author_experiment_note author_supplied_conversation
        author_architecture_composite author_architecture_family author_review_protocol_family
        author_mechanism_and_human_outcomes_family author_technical_spec_family
        author_security_architecture authorial_derived_synthesis
    """,
    "Other or unspecified": "acm external_literature",
}
SOURCE_FORMS = {kind: form for form, kinds in FORM_GROUPS.items() for kind in kinds.split()}


def source_facets(row, paper, metadata):
    """Keep original labels alongside facets, including missing values."""
    kind = row.get("source_type")
    if paper:
        role = paper_role(paper)
    elif row["priority"] == "external_literature":
        role = "External reference"
    else:
        role = "Other author or local material"
    return {
        "form": SOURCE_FORMS.get(kind, "Other or unspecified"),
        "role": role,
        "source_type": kind,
        "priority": row["priority"],
        "inventory_venue": row.get("venue"),
        "bibliography_venue": metadata.get("venue"),
        "library_class": paper.get("document_class") if paper else None,
        "author_credit": paper.get("author_credit") if paper else None,
    }


# Editorial links between named public catalog entries. Each description
# follows the inventory note for the first member. Direction matters in
# these descriptions, even when the two records link to one another.
AUTHOR_RELATIONS = (
    ("planforge_compiler_arch", "planforge", "Alternate PlanForge framing. Compare what each compiler must preserve."),
    ("talos_md", "talos", "Markdown release of the same protocol family."),
    ("vcm_editable", "vcm_public", "Editable and public accounts of the same context design."),
    ("moecot_md", "moecot", "A format and terminology variant of the same architecture."),
    ("rankfold_compressor", "rankfold_neuralfold", "Alternate account of the compression approach."),
    ("bbvca_main", "bbvca_v9", "The main document predates v9. Keep claims with the version that made them."),
    ("spinoza_composer", "spinoza", "Applied variant of the belief framework."),
    ("field_of_god", "alignment_field", "Field of God preceded the Alignment Field drafts."),
    ("ethica_mechanica", "alignment_field", "Related ethical proposals. Check each argument separately."),
    ("eternal_code", "alignment_field", "Related alignment proposals. Compare the competing criteria."),
    ("beastbrain_timeless", "beastbrain", "The standalone Timeless branch overlaps the larger notebook."),
    ("portia_synapse", "spider_synapse", "Portia succeeds Spider. A proposed repair leaves the earlier plateau on record."),
)


def _matching_keys(row, citation):
    """Direct public matches only. No title matching or transitive joins."""
    if row["priority"] != "external_literature":
        return
    if url := citation.get("version_used") or row.get("edition_url"):
        yield "edition_route", url
    if url := row.get("url"):
        yield "catalog_route", url
    for entry in (row, citation):
        if doi := entry.get("doi"):
            yield "identifier", re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi.strip().lower())
    if arxiv := row.get("arxiv_id"):
        yield "identifier", "arxiv:" + re.sub(r"v\d+$", "", arxiv.strip().lower())
    for name in citation.get("authors", []):
        if name.count(", ") == 1:
            family, given = name.split(", ")
            name = given + " " + family
        key = " ".join(name.casefold().split())
        if key and key not in {"et al.", "et al", "anonymous", "unknown"}:
            yield "byline", key


def source_matches(inventory, metadata):
    """An overlap is a reason to inspect dependencies, never an independence score."""
    groups = {}
    pairs = {key: {} for key in inventory}
    for sid, row in inventory.items():
        for match in set(_matching_keys(row, metadata.get(sid, {}))):
            groups.setdefault(match, set()).add(sid)
    for (kind, _), members in groups.items():
        for key in members:
            for other in members - {key}:
                reasons = pairs[key].setdefault(other, {})
                reasons[kind] = reasons.get(kind, 0) + 1
    return pairs


def source_relationships(inventory, metadata, papers):
    matches = source_matches(inventory, metadata)
    for first, second, note in AUTHOR_RELATIONS:
        for key, other in ((first, second), (second, first)):
            if key in matches and other in matches:
                matches[key].setdefault(other, {})["author_lineage"] = note
    for key, paper in papers.items():
        if not paper.get("series_id") or paper.get("lineage_role") != "derived_book_synthesis":
            continue
        for other, sibling in papers.items():
            if (key != other and sibling.get("series_id") == paper["series_id"]
                    and sibling.get("lineage_role") == "derived_book_synthesis"):
                matches[key].setdefault(other, {})["derived_series"] = paper["series_id"]
    return {key: [{"id": "source:" + other, **{k: reasons[k] for k in sorted(reasons)}}
                  for other, reasons in sorted(items.items())] for key, items in matches.items()}


def source_index_facets(read):
    papers = {p["source_id"]: p for p in json.loads(read("papers/paper_library.json"))["records"]}
    metadata = {m["id"]: m for m in json.loads(read(METADATA))}
    inventory = {r["id"]: r for r in json.loads(read("sources/source_inventory.json"))}
    links = source_relationships(inventory, metadata, papers)
    return {"source:" + key: dict(source_facets(row, papers.get(key), metadata.get(key, {})),
                                 relationships=links[key], edition_url=metadata.get(key, {}).get("version_used")
                                 or (row.get("edition_url") if row["priority"] == "external_literature" else None),
                                 has_byline=bool(metadata.get(key, {}).get("authors")))
            for key, row in inventory.items()}


def issued(value):
    match = re.match(r"(\d{4})(?:[-/](\d{1,2}))?(?:[-/](\d{1,2}))?", value or "")
    return {"date-parts": [[int(v) for v in match.groups() if v]]} if match else None


def inventory_entry(source, metadata, commit):
    key = source["id"]
    meta = metadata.get(key, {})
    kind = source.get("source_type", "")
    venue = meta.get("venue") or ""
    if kind in ("book", "arxiv_book"):
        csl_type = "book"
    elif venue == "arXiv":
        csl_type = "article"
    elif "journal" in kind or venue == "Proceedings of the VLDB Endowment":
        csl_type = "article-journal"
    elif kind in ("conference_paper", "conference_paper_pdf", "workshop_paper", "arxiv_and_conference") or venue.startswith(("Proceedings of the", "Findings of the")):
        csl_type = "paper-conference"
    elif "report" in kind:
        csl_type = "report"
    elif "standard" in kind or "specification" in kind or kind == "informational_rfc":
        csl_type = "standard"
    elif "preprint" in kind or "paper" in kind or kind in ("arxiv", "research_article"):
        csl_type = "article"
    elif kind == "software_repository":
        csl_type = "software"
    else:
        csl_type = "webpage"
    # A checked edition can be available before a byline is verified.
    edition = meta.get("version_used") or source.get("edition_url") or source["url"]
    note = f'Source note: {REPO}{commit}/sources/source_notes/{key}.md. Source used: {edition}.'
    if meta:
        note += " Bibliographic metadata: "+meta["metadata_url"]
    else:
        note += " Inventory record. Authorship has not been verified for this export."
    record = dict(id=key, type=csl_type, title=meta.get("title",source["title"]),
                  URL=meta.get("metadata_url",source["url"]), note=note)
    if authors := meta.get("authors"):
        # Publisher bylines may use different name order and corporate authors.
        # Literal names preserve the original byline without guessing family names.
        record["author"] = []
        for name in authors:
            if name.count(", ") == 1:
                family, given = name.split(", ", 1)
                record["author"].append({"family":family, "given":given})
            else:
                record["author"].append({"literal":name})
    for field, value in [("container-title",meta.get("venue")), ("DOI",re.sub(r"^https?://(?:dx\.)?doi\.org/", "", meta.get("doi") or source.get("doi") or "", flags=re.I)),
                         ("issued",issued(meta.get("date") or source.get("published")))]:
        if value:
            record[field] = value
    return record


def tex(value):
    return "".join({"\\":r"\textbackslash{}", "{":r"\{", "}":r"\}", "&":r"\&", "%":r"\%",
                    "#":r"\#", "_":r"\_", "$":r"\$"}.get(c,c) for c in value)


def bibtex(record):
    kind = {"paper-conference": "inproceedings", "article-journal": "article", "book": "book", "report": "techreport"}.get(record["type"],"misc")
    fields = {"title":"{"+tex(record["title"])+"}", "url":record["URL"]}
    if record.get("author"):
        fields["author"] = " and ".join(("{"+tex(a["literal"])+"}" if "literal" in a else tex(a["family"])+", "+tex(a["given"])) for a in record["author"])
    if record.get("issued"):
        fields["year"] = str(record["issued"]["date-parts"][0][0])
    if record.get("container-title"):
        field = {"inproceedings":"booktitle","article":"journal"}.get(kind,"howpublished")
        fields[field] = tex(record["container-title"])
    if record.get("DOI"):
        fields["doi"] = record["DOI"]
    fields["note"] = tex(record["note"])
    return "@"+kind+"{"+record["id"]+",\n"+",\n".join(f"  {k} = {{{v}}}" for k,v in fields.items())+"\n}\n"


def normalize_url(value):
    value = value.rstrip(".,")
    match = re.search(r"arxiv\.org/(?:abs|pdf|html)/([0-9]+\.[0-9]+)", value)
    return "arxiv:" + match[1] if match else value.split("#")[0].rstrip("/")


def heading_anchor(title):
    explicit = re.search(r"\{#([^}\s]+)[^}]*\}\s*$", title)
    if explicit:
        return explicit[1]
    plain = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", title)
    cleaned = re.sub(r"[^\w. -]", "", plain.lower()).strip()
    return re.sub(r"^[^a-z]+", "", cleaned).replace(" ", "-")


def chapter_entries(chapter, text, sources, records, urls, originals, reviewed, commit="main"):
    anchors = {}
    coverage = {}
    # A single paper can have several catalog IDs. Use the exact edition
    # and page assigned here before looking up a URL without its fragment.
    passages = {}
    abstract_only = set()
    cited = {}
    for mapping in chapter.get("claim_source_mappings", []):
        sid = mapping["source_id"]
        paper = mapping.get("paper_review", {})
        if (paper.get("passages") and sid in originals and sid in chapter["source_ids"]
                and mapping.get("passage_review_state") == "reviewed"
                and sources[sid]["priority"] != "external_literature"
                and f"papers/{sid}.qmd#original-manuscript" in mapping.get("passage_refs", [])):
            route = f"papers/{sid}.html#original-manuscript"
            ranges = ", ".join(f"lines {item['lines']} · find “{item['find']}”" for item in paper["passages"])
            label = f"Author manuscript, {ranges} (checked {paper['checked_on']}, SHA-256 {paper['paper_sha256'][:12]})"
            for link in ("../" + route, BOOK + route):
                passages.setdefault(link, {})[sid] = (BOOK + route, label, mapping["limits"])
            continue
        note = mapping.get("author_reading")
        if (note and sid in chapter["source_ids"] and mapping.get("passage_review_state") == "reviewed"
                and sources[sid]["priority"] != "external_literature" and note.get("basis") == "author_note"):
            # Only the reviewed Appendix G route earns a public-note citation.
            # Keep the graph record available and never export file paths.
            route = "appendices/G_corben_source_corpus."
            label = f"{note['location']} (checked {note['checked_on']}, SHA-256 {note['note_sha256'][:12]})"
            for link in ("../" + route + "qmd", "../" + route + "html", BOOK + route + "html"):
                passages.setdefault(link + "#reading-" + sid, {})[sid] = (BOOK + route + "html#reading-" + sid, label, mapping["limits"])
            continue
        review = mapping.get("passage_correction") or mapping.get("external_reading")
        if (sid not in chapter["source_ids"] or not review
                or sources[sid]["priority"] != "external_literature"
                or mapping.get("passage_review_state") != "reviewed"):
            continue
        if (review.get("basis") == "abstract" and sources[sid].get("edition_url")
                and mapping["passage_refs"] == [sources[sid].get("url")]):
            abstract_only.add(sid)
        for url in mapping["passage_refs"]:
            if url.startswith("https://"):
                passages.setdefault(url, {})[sid] = (url, review["location"], mapping["limits"])
    heading, anchor, fence = "Opening decision", "", ""
    lines = text.split("---\n", 2)[-1].splitlines()
    for line in lines:
        if re.match(r"^\s*(?:```|~~~)", line):
            fence = "" if fence else line.strip()[:3]
            continue
        if fence:
            continue
        match = re.match(r"^#{1,6}\s+(.+)$", line)
        if match:
            heading = re.sub(r"\s*\{[^}]*\}\s*$", "", match[1])
            slug = heading_anchor(match[1])
            count = anchors.get(slug, 0)
            anchors[slug] = count + 1
            anchor = slug if not count else f"{slug}-{count}"
        ids = set(re.findall(r"\bext_[a-zA-Z0-9_]+\b", line))
        ids.update(re.findall(r"`([a-z][a-z0-9_]+)`", line))
        exact_readings = set()
        for link in re.findall(r"\]\(([^ )]+)", line):
            if link in passages:
                for sid, (target, label, limit) in passages[link].items():
                    ids.add(sid)
                    exact_readings.add(sid)
                    cited.setdefault(sid, {})[target] = (label, limit)
            elif (sid := urls.get(normalize_url(link))):
                ids.add(sid)
            paper = re.search(r"(?:^|/)papers/([\w-]+)\.(?:html|qmd)", link)
            if paper and paper[1] in originals:
                ids.add(paper[1])
        for sid in sorted(ids & sources.keys()):
            context = (heading + " " + line).lower()
            mapping = anchor in {"chapter-status","source-crosswalk","external-literature-queue","manifest-source-assignment-reconciliation","claim-source-mapping-status"}
            if mapping and sid in exact_readings:
                # A review paragraph can share a heading with the source table.
                # Only its explicit edition and page establish a citation.
                role = "Passage reference"
            elif mapping:
                role = "Source mapping"
            elif (sid, anchor) in reviewed:
                role = "Reported evidence"
            elif any(term in context for term in ("research lead", "unreviewed", "pending review", "recovery only")):
                role = "Research lead"
            elif "comparator" in context or "why existing approaches" in heading.lower() or "baseline" in heading.lower():
                role = "Comparator"
            elif sid in originals:
                role = "Original work"
            elif any(term in context for term in ("reported", "authors", "measured", "evaluated", "scored")):
                role = "Reported evidence"
            else:
                role = "Passage reference"
            coverage.setdefault(sid, {}).setdefault((anchor, role), heading)
    for (sid, slug), items in reviewed.items():
        if all(item.get("reading_only") for item in items):
            continue
        if slug not in anchors:
            raise ValueError(f"Missing reviewed bibliography passage: {chapter['id']}#{slug}")
        places = coverage.setdefault(sid,{})
        if (slug,"Reported evidence") not in places:
            places[slug,"Reported evidence"] = slug.replace("-"," ")
    ordered = dict.fromkeys([*chapter["source_ids"], *coverage])
    entries, items = [], []
    for sid in ordered:
        source = sources[sid]
        external = source["priority"] == "external_literature"
        if external:
            record = records[sid].copy()
            if sid in abstract_only:
                # Other chapters can now use the full paper without upgrading
                # this reading. Do not mutate the shared catalog entry.
                full = "Source used: " + source["edition_url"] + "."
                abstract = "Source used: " + source["url"] + ". Abstract only."
                record["note"] = record["note"].replace(full, abstract, 1)
        else:
            url = BOOK + ("papers/" + sid + ".html" if sid in originals else
                          "products/evidence-registry/knowledge-graph/?node=source:" + sid)
            record = dict(id=sid, title=source["title"], type="report" if sid in originals else "document",
                          URL=url, note="Book project paper or artifact.")
            paper = originals.get(sid, {}) if isinstance(originals, dict) else {}
            if paper.get("lineage_role") == "project_working_paper":
                record["author"] = [{"literal": paper["author_credit"]}]
                record["issued"] = issued(source["published"])
                record["note"] = paper["status_note"]
        places = coverage.get(sid, {})
        substantive = any(role != "Source mapping" for _, role in places)
        kind = ("Book paper or artifact" if not external else
                "Cited in passage" if substantive else "Assigned background" if sid in chapter["source_ids"] else "Source mapping")
        if not external and sid in cited:
            kind = ("Author manuscript" if BOOK + f"papers/{sid}.html#original-manuscript" in cited[sid]
                    else "Public project note")
        label = f'<a href="{escape(record["URL"])}">{escape(record["title"])}</a>'
        links, notes = [], []
        for (slug, role), title in places.items():
            dest = BOOK + chapter["file"].replace(".qmd",".html") + ("#" + slug if slug else "")
            links.append(f'<a href="{escape(dest)}">{escape(title)}</a> ({role})')
            notes.append(f"{role}: {title} {dest}")
        for url, (location, limit) in cited.get(sid, {}).items():
            links.append(f'<a href="{escape(url)}">{escape(location)}</a> · {escape(limit)}')
            notes.append(f"{location} {url} · {limit}")
        if chapter.get("id") == "governed-model-training-distributed-optimization-and-scaling" and sid in training_alternatives(commit):
            location, target, reason = training_alternatives(commit)[sid]
            links.append(f'<a href="{escape(target)}">{escape(location)}</a> · {escape(reason)}')
            notes.append(f"{location} {target} · {reason}")
        for (source, slug), details in reviewed.items():
            if source != sid:
                continue
            for d in details:
                explanation = d["scope"] if d.get("reading_only") else " · ".join(
                    d[k] for k in ("comparison","quantity","scope"))
                links.append(f'<a href="{escape(d["url"])}">{escape(d["locator"])}</a> · {escape(explanation)}')
                notes.append(d["locator"]+" "+d["url"]+" · "+explanation)
        record["note"] += " Chapter use: " + kind + ". " + " | ".join(notes)
        entries.append(record)
        items.append(f'<li>{label} · {kind}' + ('<ul><li>'+'</li><li>'.join(links)+'</li></ul>' if links else '')+'</li>')
    return entries, items



def training_alternatives(commit):
    return {
        "beastbrain": ("Project note · Nocturne, lines 297–308",
                       REPO + commit + "/sources/source_notes/beastbrain.md#L297-L308",
                       "The private draft is unavailable here. Use the note for the proposed schedule only."),
        "corbens_trainer_project": ("Project note · snapshot and material inspected, lines 24–54",
                                    REPO + commit + "/sources/source_notes/corbens_trainer_project.md#L24-L54",
                                    "The underlying workspace is outside the public checkout. This is an inspection summary."),
        "learning_compute_topology": ("Author manuscript · realization leakage",
                                      BOOK + "papers/learning_compute_topology.html#realization-leakage",
                                      "Check how stale updates can change the learning rule before comparing throughput."),
    }


def mapping_audit(chapters, sources, originals, readings, commit):
    """Classify the declared references separately from extra reading routes."""
    import csv
    from collections import Counter
    from io import StringIO

    counts = Counter()
    output = StringIO()
    table = csv.writer(output, lineterminator="\n")
    table.writerow(["chapter", "source", "reference_group", "locator_in_record",
                    "available_route", "reading_location", "destination"])
    for chapter in chapters:
        for mapping in chapter["claim_source_mappings"]:
            sid = mapping["source_id"]
            refs = mapping["passage_refs"]
            if not refs:
                raise ValueError(f"{sid} has no recorded reference")
            group = ("note only" if all(r.startswith("sources/source_notes/") for r in refs) else
                     "raw only" if all(r.startswith("sources/raw/") for r in refs) else "other or mixed")
            location = ("line range" if any(re.search(r":\d+-\d+\b", r) for r in refs) else
                        "page or fragment" if any("#" in r for r in refs) else
                        "whole note" if group == "note only" else
                        "URL only" if all(re.fullmatch(r"https://\S+", r) for r in refs) else
                        "inspect text")
            counts[group] += 1
            if group == "note only":
                counts[location] += 1
                if sources[sid]["priority"] == "external_literature":
                    counts["external notes"] += 1
            extra = readings.get((chapter["id"], sid))
            if extra:
                access, label, url = "selected primary reading", extra["locator"], extra["url"]
            elif chapter["id"] == "governed-model-training-distributed-optimization-and-scaling" and sid in training_alternatives(commit):
                label, url, _ = training_alternatives(commit)[sid]
                access = "library passage" if sid == "learning_compute_topology" else "public note"
            elif sid in originals:
                access, label, url = "library copy", "Check edition", BOOK + "papers/" + sid + ".html"
            elif sources[sid]["priority"] == "external_literature":
                access, label, url = "external record", "Access untested", sources[sid]["url"]
            else:
                access, label = "public note", "Original access unconfirmed"
                url = REPO + commit + "/sources/source_notes/" + sid + ".md"
            if not url.startswith("https://") or "sources/raw/" in url:
                raise ValueError(f"Invalid public reading destination for {sid}")
            table.writerow([chapter["id"], sid, group, location, access, label, url])
    return output.getvalue(), counts


def reading_routes(records, chapters):
    from hashlib import sha256
    assigned = {(c["id"], m["source_id"]): m
                for c in chapters for m in c["claim_source_mappings"]}
    routes = {}
    for row in records:
        if not row.get("reading_only"):
            continue
        pair = row["chapter"], row["source"]
        digest = sha256(json.dumps(assigned.get(pair), sort_keys=True).encode()).hexdigest()
        if (pair in routes or pair not in assigned or not row["locator"].strip()
                or not row["url"].startswith("https://") or not row["scope"].strip()
                or row["mapping_sha256"] != digest):
            raise ValueError(f"Check primary passage and reviewed assignment for {pair}")
        routes[pair] = row
    return routes


def export(read, emit, manifest, commit):
    metadata = {r["id"]:r for r in json.loads(read(METADATA))}
    sources = {r["id"]:r for r in json.loads(read("sources/source_inventory.json"))}
    inventory = {r["id"]:inventory_entry(r,metadata,commit) for r in sources.values()
                 if r["priority"]=="external_literature"}
    sections = []
    def group(key, title, entries):
        records = list({r["id"]:r for r in entries}.values())
        emit(key+".json",json.dumps(records,indent=2,ensure_ascii=False)+"\n")
        emit(key+".bib","\n".join(bibtex(r) for r in records))
        return (f'<li id="{escape(key)}">{escape(title)} ({len(records)}) · '
                f'<a download href="{key}.bib">BibTeX</a> · <a download href="{key}.json">CSL-JSON</a></li>')
    sections.append("<h2>External sources</h2><ul>"+group("external","Complete external source inventory",inventory.values())+"</ul>")
    chapters = [c for p in json.loads(read("book_structure.json"))["parts"] for c in p["chapters"]]
    originals = {r["source_id"]: r for r in json.loads(read("papers/paper_library.json"))["records"]}
    urls = {normalize_url(url):sid for sid, source in sources.items()
            for url in (source.get("url"), metadata.get(sid,{}).get("metadata_url")) if url}
    evidence = {}
    locators = json.loads(read("products/worked_source_locators.json"))
    readings = reading_routes(locators, chapters)
    table, counts = mapping_audit(chapters, sources, originals, readings, commit)
    emit("mapping-audit.csv", table)
    sections.append(
        '<h2>How close is the citation to the original?</h2>'
        f'<p><a href="mapping-audit.csv" download>Download the assignment audit</a>. '
        f'Of {sum(len(c["claim_source_mappings"]) for c in chapters):,} mappings, '
        f'{counts["note only"]} cite only project notes, including {counts["external notes"]} for external works. '
        f'{counts["whole note"]} point to whole notes. '
        f'{counts["raw only"]} cite only material outside the public checkout. '
        f'Inspect the other {counts["other or mixed"]} individually.</p>'
        f'<p>The last columns give a separate reading route. {len(readings)} link to selected primary passages. '
        'A page link locates text. It does not certify support for every claim or guarantee access. '
        'Check the edition before substituting a library copy for a private draft.</p>')
    for row in locators:
        if row["source"] not in sources:
            raise ValueError("Unknown source "+row["source"])
        evidence.setdefault(row["chapter"],{}).setdefault((row["source"],row["anchor"]),[]).append(row)
    chapter_links = []
    for c in chapters:
        entries, items = chapter_entries(c, read(c["file"]).decode(), sources, inventory, urls, originals, evidence.get(c["id"],{}), commit)
        details = c["id"]+".html"
        title = escape(c["title"])
        chapter_links.append(group(c["id"], c["title"], entries).replace("</li>", f' · <a href="{details}">Passages and roles</a></li>'))
        emit(details, '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
             f'<title>{title} · References</title><main><p><a href="index.html">Bibliographies</a></p><h1>{title}</h1>'
             f'<p><a href="{c["id"]}.bib">BibTeX</a> · <a href="{c["id"]}.json">CSL-JSON</a></p><ol>'
             + "".join(items) + "</ol></main></html>")
    sections.append("<h2>By chapter</h2><ul>"+"".join(chapter_links)+"</ul>")
    study_links = []
    for s in manifest["studies"]:
        sid = s["id"]
        entries = []
        def add(key,title,url,kind,description,author=None):
            record = dict(id=key,title=title,URL=url,type=kind,note=description)
            if author:
                record["author"] = [{"literal":author}]
            entries.append(record)
        for run in manifest["runs"]:
            if run["study"] == sid:
                add("run-"+run["id"],run["title"],REPO+run["source_commit"]+"/"+run["protocol"],"report",
                    "Protocol for the retained run. Result SHA-256 "+run["result_sha256"])
                entries[-1]["issued"] = issued(run["date"])
        if sid in ("scientific-citation","citation-retrieval"):
            entries.append(inventory["ext_scifact_2020"])
            add("minilm-nli-release","NLI MiniLM2 L6 H768","https://huggingface.co/cross-encoder/nli-MiniLM2-L6-H768/tree/b95119ce93d3e065de6214e38cd4a97b0f2f2c6d","software","Pinned model release used for inference.")
        if sid=="citation-retrieval":
            entries.append(inventory["ext_scifact_open_2022"])
            entries.append(dict(id="lukens-nlrp12-2015", type="article-journal",
                title="The NLRP12 Sensor Negatively Regulates Autoinflammatory Disease by Modulating Interleukin-4 Production in T Cells",
                author=[{"family":family,"given":given} for family,given in [
                    ("Lukens","JR"),("Gurung","P"),("Shaw","PJ"),("Barr","MJ"),("Zaki","MH"),
                    ("Brown","SA"),("Vogel","P"),("Chi","H"),("Kanneganti","TD")]],
                DOI="10.1016/j.immuni.2015.03.006", URL="https://pubmed.ncbi.nlm.nih.gov/25888258/",
                issued=issued("2015"), note="Claim 833 deciding paper. Author list from PubMed record 25888258.",
                **{"container-title":"Immunity"}))
            add("scifact-open-data","SciFact-Open archive","https://scifact.s3.us-west-2.amazonaws.com/scifact-open/latest/scifact_open.tar.gz","dataset","Archive SHA-256 8f4dc238b2eff422bab5c7918fcbddb6996b29d37cb887942ef6ee1a16fb3415.")
        if sid=="forward-transfer":
            upstream = json.loads(read("experiments/sygus_forward_transfer/inputs.json"))
            add("sygus-2017-general-hd", "SyGuS 2017 General Track Hacker’s Delight benchmarks",
                upstream["repository"]+"/tree/"+upstream["revision"]+"/comp/2017/General_Track",
                "dataset", "Pinned upstream tasks. The external protocol freezes the selected files and their SHA-256 digests.", "SyGuS-Org")
            add("forward_transfer_program_synthesis","From Compression to Forward Transfer: Evaluating Reusable Knowledge in Program Synthesis",BOOK+s["paper"],"report","Original August 2026 manuscript with collaborator credits preserved.","Corben Sorenson")
        if sid=="claim-review":
            add("answerability_atlas_synthesis","What an Answerability Atlas Can and Cannot Do",BOOK+"papers/answerability_atlas_synthesis.html","report","Audited synthesis, October 2026. The study protocol identifies the superseded and corrected comparisons.","Answerability Atlas Project")
        if sid=="crossed-receiver":
            for key,url,title in [
                ("npm-lock","https://github.com/npm/cli/blob/977fd5784f875fdc2e3436ed15c444ddca63e3d7/package-lock.json","npm CLI pinned dependency lock"),
                ("npm-lock-format","https://docs.npmjs.com/cli/v10/configuring-npm/package-lock-json/","npm CLI v10 package-lock format"),
                ("jsdelivr","https://www.jsdelivr.com/documentation","jsDelivr documentation"),("unpkg","https://unpkg.com/","UNPKG package delivery")]:
                add(key,title,url,"webpage","Primary source recorded in the package-observation protocol.")
        if sid=="matched-release":
            for task in json.loads(read("experiments/matched_publication_boundary/cohort.json")):
                add("release-"+task["repo"].replace("/","-"),task["repo"]+" README",task["url"],"software",
                    "Release input at "+task["revision"]+". SHA-256 "+task["sha256"])
        study_links.append(group("study-"+sid,s["title"],entries))
    sections.insert(1,"<h2>By study</h2><ul>"+"".join(study_links)+"</ul>")
    return (f'<p>{len(metadata)} external records have publisher bylines checked against the work title. '
            'Other records retain available inventory fields. Source notes identify which edition or data release informed the chapter. '
            'Study collections include the pinned experimental protocols and their direct inputs. Chapter collections distinguish cited passages, assigned background, and project papers or artifacts. Each passage link identifies how the chapter uses the work.</p>'
            +"".join(sections))
