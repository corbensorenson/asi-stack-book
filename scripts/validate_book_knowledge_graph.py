#!/usr/bin/env python3
"""Check reproducibility and evidence and navigation invariants of the graph."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
import json

import book_knowledge_graph as kg
from build_knowledge_graph_companion import dependency_inventory


RETRIEVAL_TASKS = "experiments/knowledge_graph_navigation/retrieval_tasks.json"


def check_published_packets(directory, graph, manifest):
    snapshot = graph["snapshot_id"]
    assert manifest["snapshot_id"] == snapshot, "Archive snapshot identity differs from the companion"
    catalog = json.loads((directory / manifest["search"]).read_bytes())
    assert catalog["snapshot_id"] == snapshot
    evidence = json.loads((directory / manifest["evidence_catalog"]).read_bytes())
    assert evidence == kg.evidence_catalog(graph)
    inventory = json.loads((directory / manifest["dependency_inventory"]).read_bytes())
    assert inventory == dependency_inventory(graph)
    assert sum(row["occurrences"] for row in inventory["unresolved"]) == len(graph["unresolved"])
    assert any(row["reference"] == "privacy-rights-and-legal-constraints"
               and row["route"] == "dependency_reading" for row in inventory["reviewed"])
    positions = [row[0] for row in catalog["records"]]
    assert positions == [node["id"] for node in graph["nodes"]]
    limits = manifest["limits"]
    files = {}
    packets = {}
    for path in manifest["files"]:
        if path.startswith("relationships/") or path.startswith("nodes/"):
            raw = (directory / path).read_bytes()
            data = json.loads(raw)
            assert data["snapshot_id"] == snapshot, path
            if "pages" in data:
                assert len(raw) <= limits["relationship_file_bytes"], path
                files[path] = data["pages"]
            else:
                packets.update(data["records"])
    assert set(packets) == set(positions)

    def page(address):
        file, position = address
        return files[f"relationships/{file}.json"][position]

    adjacent = defaultdict(Counter)
    for edge in graph["edges"]:
        for direction, head, tail in (("out", "from", "to"), ("in", "to", "from")):
            row = {"id": edge[tail], "origin": edge["origin"], "qualifiers": edge["qualifiers"]}
            adjacent[edge[head], edge["predicate"], direction][kg.json_bytes(row)] += 1
    for key, packet in packets.items():
        assert sum(len(group["neighbors"]) for group in packet["relations"]) <= limits["preview_edges_per_node"], key
        for group in packet["relations"]:
            preview = group["neighbors"]
            assert len(preview) <= limits["preview_per_relation"], key
            pages = [page(address) for address in group.get("pages", ())]
            assert all(0 < len(rows) <= limits["relationship_page_size"] for rows in pages), key
            assert all(len(rows) == limits["relationship_page_size"] for rows in pages[:-1]), key
            rows = [*preview, *(row for segment in pages for row in segment)]
            relation = key, group["predicate"], group["direction"]
            actual = Counter(kg.json_bytes({k: v for k, v in row.items() if k != "title"}) for row in rows)
            assert len(rows) == group["total"] and adjacent.pop(relation) == actual, relation
            if len(rows) > limits["relationship_page_size"]:
                members = [positions[index] for index in page(group["member_index"])]
                assert members == [row["id"] for row in rows], relation
    assert not adjacent, "Published pages omit relationships from the archive"
    omitted = defaultdict(list)
    for gap in graph["unresolved"]:
        omitted[gap["from"]].append(gap)
    for key, packet in packets.items():
        gaps = [row for address in packet.get("unresolved_pages", ()) for row in page(address)]
        assert gaps == omitted[key] and len(gaps) == packet["unresolved"], key


def check_claim_ownership(graph, nodes, read):
    """Trace every retained row to one current owner, through the core if shared."""
    routes = defaultdict(list)
    for edge in graph["edges"]:
        if edge["predicate"] == "owns_claim":
            routes[edge["to"]].append(edge["from"])
        if edge["predicate"] == "retained_record_for":
            routes[edge["from"]].append(edge["to"])

    for path in (kg.CLAIMS, *kg.CLAIM_ADDENDA):
        packet = json.loads(read(path))
        for i, row in enumerate(packet["atoms"]):
            identity = row.get("atom_id") or row.get("id") or row["stable_claim_identity"]
            owner, _, _ = identity.partition(".")
            assert "chapter:" + owner in nodes, identity
            key = "claim:" + identity
            canonical = nodes[key]
            origin = {"path": path, "locator": f"/atoms/{i}"}
            if canonical["origin"] == origin:
                retained = canonical
            else:
                retained = nodes[f"claim_record:{Path(path).stem}:{identity}"]
                assert retained["origin"] == origin and routes[retained["id"]] == [key], identity
            assert retained["owner_ref"] == owner, identity
            assert routes[key] == ["chapter:" + owner], identity


def main():
    try:
        check_compiled_graph()
    except AssertionError:
        from validation_runtime import report_check
        report_check(finding="behavioral_failure", owner="scripts/validate_book_knowledge_graph.py",
                     action="Replay the graph check and inspect the failing graph invariant.")
        raise


def check_reference_routes(graph, nodes, read):
    """Compare raw occurrences with the register and the complete emitted edge set."""
    register = json.loads(read(kg.REFERENCE_ROUTES))
    assert kg.REFERENCE_ROUTES in graph["inputs_sha256"]
    expected = set()
    for path, collection, field in ((kg.INVENTORY, None, "chapter_targets"),
                                    (kg.CLAIMS, "atoms", "dependencies")):
        data = json.loads(read(path))
        for i, row in enumerate(data[collection] if collection else data):
            for j, token in enumerate(row.get(field, [])):
                if collection:
                    atom = row["atom_id"]
                    head = "claim:" + atom
                    if nodes[head]["origin"]["path"] != path:
                        head = f"claim_record:{Path(path).stem}:{atom}"
                    locator = f"/atoms/{i}/dependencies/{j}"
                    for n, rule in enumerate(register["dependencies"]):
                        if (rule["reference"] == token and atom.partition(".")[0] in rule["owners"]
                                and atom == rule.get("atom", atom)):
                            for tail in rule["readings"]:
                                expected.add((head, path, locator, token, "dependency_reading",
                                              tail, f"/dependencies/{n}"))
                else:
                    sid = row["id"]
                    head = "source:" + sid
                    locator = f"/{i}/chapter_targets/{j}"
                    if sid in register["archive"].get(token, {}).get("sources", []):
                        expected.add((head, path, locator, token, "historical_target",
                                      "historical_chapter:" + token, "/archive/" + token))
                    for n, rule in enumerate(register["source_topics"]):
                        if token == rule["reference"] and sid in rule["sources"]:
                            expected.add((head, path, locator, token, "source_reading",
                                          rule["reading"], f"/source_topics/{n}"))
    actual = []
    for edge in graph["edges"]:
        q = edge["qualifiers"]
        if "review_origin" not in q:
            continue
        assert q["review_origin"]["path"] == kg.REFERENCE_ROUTES
        assert q["evidence_effect"] == "none" and q["review_reason"]
        assert edge["predicate"] not in kg.PATH_PREDICATES
        actual.append((edge["from"], edge["origin"]["path"], edge["origin"]["locator"],
                       q["recorded_target"], edge["predicate"], edge["to"], q["review_origin"]["locator"]))
    assert Counter(actual) == Counter(expected), "Lost, duplicated or misdirected a reviewed reading"
    assert {r[-1] for r in actual} == (
        {f"/archive/{key}" for key in register["archive"]} |
        {f"/{section}/{i}" for section in ("dependencies", "source_topics")
         for i in range(len(register[section]))}
    ), "Unused review decision"
    occurrences = {r[:4] for r in actual}
    audit = dependency_inventory(graph)
    assert len(occurrences) == audit["reviewed_occurrences"] == 1772
    assert len(audit["reviewed"]) == 48 and audit["reviewed_records"] == 964
    assert Counter(r[1] for r in occurrences) == {kg.CLAIMS: 1685, kg.INVENTORY: 87}
    assert not graph["unresolved"], f"Unreviewed references: {graph['unresolved'][:3]}"
    assert nodes["historical_chapter:07"]["title"].endswith("Virtual Context Memory")
    assert any(r[0] == "source:viea" and r[5] == "historical_chapter:07" for r in actual)
    assert any(r[0].endswith("failure-modes-of-ungoverned-intelligence.failure_mode.002")
               and r[5] == "claim:virtual-context-abi.core" for r in actual)


def check_compiled_graph():
    from finalize_public_reading_routes import EVIDENCE_LABELS

    def read(path):
        return (kg.ROOT / path).read_bytes()

    def compile_snapshot(reader=read):
        return kg.compile_graph(reader, source_commit="0" * 40, worktree=True)

    graph = compile_snapshot()
    kinds = {row["kind"] for row in kg.evidence_catalog(graph)["records"]}
    missing = kinds - EVIDENCE_LABELS.keys()
    assert not missing, f"Missing public search labels for evidence types: {sorted(missing)}"
    nodes = {node["id"]: node for node in graph["nodes"]}
    check_claim_ownership(graph, nodes, read)
    check_reference_routes(graph, nodes, read)
    exercises = [e for e in graph["edges"] if e["predicate"] == "practiced_in"]
    assert "practiced_in" not in kg.PATH_PREDICATES and len(exercises) == 4
    owner = "failure-modes-of-ungoverned-intelligence"
    anchors = {"002": "review-memory", "005": "review-intent",
               "007": "review-learning", "004": "review-cost"}
    hub = read(f"chapters/{owner}.qmd").decode()
    assert "{#four-reviews}" in hub
    for edge in exercises:
        number = edge["from"].split(".")[-1]
        assert edge["from"] == f"claim:{owner}.failure_mode.{number}"
        anchor = anchors.pop(number)
        chapter = nodes[edge["to"]]
        assert chapter["kind"] == "chapter" and edge["qualifiers"]["evidence_effect"] == "none"
        assert edge["qualifiers"]["url"] == chapter["url"] + "#" + anchor
        file = Path(chapter["url"]).with_suffix(".qmd")
        article = read(str(file)).decode()
        assert article.count("{#" + anchor + "}") == 1
        assert f"({file.name}#{anchor})" in hub and f"({owner}.qmd#four-reviews)" in article
        destination = "local_experiment:" + anchor
        matches = [e for e in graph["edges"] if e["from"] == edge["from"]
                   and e["predicate"] == "local_comparison"]
        assert len(matches) == 1 and matches[0]["to"] == destination
        assert matches[0]["qualifiers"]["evidence_effect"] == "none"
        assert nodes[destination]["result_sha256"] == graph["inputs_sha256"][kg.REVIEW_RESULTS]
        assert nodes[destination]["url"] == edge["qualifiers"]["url"] + "-observed"
        assert article.count("{#" + anchor + "-observed}") == 1
    assert not anchors and "local_comparison" not in kg.PATH_PREDICATES
    study = "local_experiment:compression-study"
    assert nodes[study]["result_sha256"] == graph["inputs_sha256"][kg.COMPRESSION_RESULTS]
    connections = [e for e in graph["edges"] if e["to"] == study and e["predicate"] == "local_comparison"]
    assert len({e["from"] for e in connections}) == 4
    for edge in connections:
        page, anchor = edge["qualifiers"]["url"].split("#")
        assert edge["qualifiers"]["evidence_effect"] == "none" and page == nodes[edge["from"]]["url"]
        assert read(str(Path(page).with_suffix(".qmd"))).decode().count("{#" + anchor + "}") == 1
    coverage = Counter(node["kind"] for node in nodes.values())
    book = json.loads(read(kg.STRUCTURE))
    chapters = [chapter for part in book["parts"] for chapter in part["chapters"]]
    assert coverage["chapter"] == len(chapters)
    assert coverage["reader_unit"] == len(json.loads(read(kg.READER_MANIFEST))["units"])
    assert coverage["source"] == len(json.loads(read(kg.INVENTORY)))
    mappings = {(edge["from"], edge["to"]): edge["qualifiers"] for edge in graph["edges"]
                if edge["predicate"] == "maps_source_passage"}
    for chapter in chapters:
        for mapping in chapter.get("claim_source_mappings", []):
            pair = (f"chapter:{chapter['id']}", f"source:{mapping['source_id']}")
            fields = mappings[pair]
            note = f"sources/source_notes/{mapping['source_id']}.md"
            expected = []
            for ref in mapping.get("passage_refs", ()):
                if ref.startswith(note + ":"):
                    lines = list(map(int, ref.split(":")[-1].split("-")))
                    assert len(lines) in (1, 2)
                    assert 1 <= lines[0] <= lines[-1] <= len(read(note).decode("utf-8").splitlines())
                    expected.append(note + "#" + "-".join(f"L{line}" for line in lines))
            assert fields.get("note_ranges", []) == expected, pair
            if paper := mapping.get("paper_review"):
                urls = [ref.replace(".qmd#", ".html#") for ref in mapping["passage_refs"]
                        if ref.startswith("papers/") and "#" in ref]
                if "passages" in paper:
                    assert urls == [f"papers/{mapping['source_id']}.html#original-manuscript"]
                    assert fields["paper_passages"] == paper["passages"]
                else:
                    assert len(urls) == len(paper["sections"])
                assert fields["reading_url"] == urls[0] and fields["paper_sections"] == urls
                assert fields["review_basis"] == "author_paper" and fields["evidence_effect"] == "none"
                assert fields["checked_on"] == paper["checked_on"]
                assert fields["paper_sha256"] == paper["paper_sha256"]
                assert fields["proposed_check"] == mapping["passage_review_note"]
                continue
            correction = mapping.get("passage_correction") or mapping.get("author_reading") or mapping.get("external_reading")
            if not correction:
                assert "reading_url" not in fields
                continue
            assert fields["evidence_effect"] == "none"
            assert fields["finding"] == correction["finding"]
            assert fields["proposed_check"] == mapping["passage_review_note"]
            assert fields["location"] == correction["location"]
            assert fields["checked_on"] == correction["checked_on"]
            assert fields["review_basis"] == correction["basis"]
            assert not set(fields["passages"]).intersection(correction.get("previous_refs", []))
            author = correction["basis"] == "author_note"
            appendix = "G_corben_source_corpus" if author else "H_external_sources"
            assert fields["reading_url"] == f"appendices/{appendix}.html#reading-{mapping['source_id']}"
            assert fields["passages"] == ([] if author else mapping["passage_refs"])
    sample = "sources/source_notes/example.md"
    review = {"source_id": "example", "passage_refs": [
        sample + ":10-14", "sources/source_notes/other.md:1-2",
        "private/example.md:10-14", "sources/raw/example.txt:10-14",
    ], "passage_correction": {"previous_refs": [sample + ":4-7"]}}
    assert kg.note_ranges(review) == [sample + "#L10-L14"]
    assert kg.note_ranges(dict(review, passage_refs=[sample + ":7"])) == [sample + "#L7"]
    assert kg.note_ranges(dict(review, passage_refs=[sample + ":07-008"])) == [sample + "#L7-L8"]
    for bad in ("0", "0-4", "3-1", "1-", "1-4-extra"):
        try:
            kg.note_ranges(dict(review, passage_refs=[sample + ":" + bad]))
        except ValueError:
            continue
        raise AssertionError(f"invalid note interval accepted: {bad}")
    papers = json.loads(read(kg.PAPER_LIBRARY))["records"]
    for position, row in enumerate(papers):
        source = nodes[f"source:{row['source_id']}"]
        assert source["url"] == f"papers/{row['source_id']}.html"
        assert source["publication_origin"] == {"path": kg.PAPER_LIBRARY, "locator": f"/records/{position}"}
    assert coverage["proof_target"] == len(json.loads(read(kg.PROOFS))["records"])
    assert coverage["transition"] == len(json.loads(read(kg.IDENTITIES))["records"])
    assert coverage["study_run"] == len(json.loads(read(kg.STUDIES))["runs"])
    assert graph["authority"] == "navigation_only"
    assert len(nodes) == len(graph["nodes"])
    assert all(edge["from"] in nodes and edge["to"] in nodes for edge in graph["edges"])
    assert all(
        edge["qualifiers"]["parent_support_state_effect"] == "none"
        for edge in graph["edges"] if edge["predicate"] in {"proxy_for", "subclaim_of"}
    )

    sources_by_chapter = {chapter["id"]: set(chapter["source_ids"]) for chapter in chapters}
    for edge in graph["edges"]:
        if edge["predicate"] == "assigned_to" and edge["qualifiers"]["via_alias"]:
            slug = edge["to"].split(":", 1)[1]
            source = edge["from"].split(":", 1)[1]
            assert source in sources_by_chapter[slug]
    assert not any(row["from"].startswith("source:ext_") for row in graph["unresolved"])
    for query in ("e-means", "source:ext_emeans_2026"):
        match = kg.search(graph, query, kind="source", limit=2)["matches"][0]
        assert match["id"] == "source:ext_emeans_2026"
    replies = kg.neighborhood(graph, match["id"], depth=2, limit=10,
                              predicates=("assigned_to", "teaches_chapter"))
    assert {"reader_unit:unit-14", "reader_unit:unit-23"} <= {node["id"] for node in replies["nodes"]}
    assert replies["truncated"] and len(replies["edges"]) == 10
    rollout = kg.neighborhood(graph, "study:verifier-rollout", predicates=("retains_run", "investigates"))
    assert {edge["to"] for edge in rollout["edges"]} == {
        "claim:stable-capability-fields.core", "study_run:verifier-floor-cache", "study_run:verifier-paired",
        "study_run:verifier-revision-freshness", "study_run:verifier-process-boundary",
    }
    cases = kg.neighborhood(graph, "study_run:verifier-process-boundary", predicates=("follows_up",))
    assert [edge["to"] for edge in cases["edges"]] == ["study_run:verifier-revision-freshness"]
    assert "active operator time" in nodes["study_run:verifier-process-boundary"]["unmeasured"]
    routing = nodes["evidence_passage:ambiguous-routing-denominators"]
    transition = "transition:post_v2_1.ambiguous_routing.narrow"
    edge = next(e for e in graph["edges"] if e["from"] == transition and e["predicate"] == "proxy_for")
    assert edge["qualifiers"]["parent_support_state_effect"] == "none"
    assert edge["qualifiers"]["scope"]["outcome"] == nodes[transition]["summary"] == routing["summary"]
    assert "Fallback earned none" in routing["summary"] and "240 generations" in routing["summary"]
    assert "360 scored slots" in routing["summary"] and "Only empty normalized text" in routing["method"]
    # Change only the public interpretation in memory. The derived conclusion
    # should follow it without rewriting the cited transition or a peer claim.
    def alternate_interpretation(path):
        if path != kg.PASSAGES:
            return read(path)
        records = json.loads(read(path))
        row = next(item for item in records if item["id"] == "ambiguous-routing-denominators")
        row["summary"] = "Interpretation withheld pending reconciliation."
        return kg.json_bytes(records)

    revised = compile_snapshot(alternate_interpretation)
    changed = {row["id"]: row for row in revised["nodes"]}
    assert changed[transition]["summary"] == "Interpretation withheld pending reconciliation."
    assert changed[transition]["record_sha256"] == nodes[transition]["record_sha256"]
    assert changed[transition]["transition_origin"] == nodes[transition]["transition_origin"]
    revised_edge = next(e for e in revised["edges"] if e["from"] == transition and e["predicate"] == "proxy_for")
    assert revised_edge["qualifiers"]["scope"]["outcome"] == changed[transition]["summary"]
    assert revised_edge["qualifiers"]["parent_support_state_effect"] == "none"
    for peer in ("evidence_passage:scifact-certification-failures", "evidence_passage:atlas-corrected-decision"):
        assert changed[peer] == nodes[peer]
    del revised, changed
    original = "evidence_passage:atlas-original-proceed-decision"
    correction = "evidence_passage:atlas-corrected-decision"
    supersession = [edge for edge in graph["edges"] if edge["predicate"] == "supersedes_decision"]
    assert [(edge["from"], edge["to"], edge["qualifiers"]["evidence_effect"]) for edge in supersession] == [
        (correction, original, "none"),
        ("evidence_passage:withdrawal-uniform", "evidence_passage:withdrawal-shared-ranking", "none"),
    ]
    assert nodes[original]["record_version"] == "superseded"
    assert "0.052142" in nodes[original]["summary"] and "0.035299" in nodes[correction]["summary"]
    for query, identity in [
        ("ambiguous routing zero parse failures", "evidence_passage:ambiguous-routing-denominators"),
        ("shipment", "evidence_passage:shipment-shared-observation"),
        ("Why did the Atlas stop after adding the buy-all baseline?", "evidence_passage:atlas-corrected-decision"),
    ]:
        catalog_hits = kg.search(graph, query, kind="evidence_passage", limit=3)["matches"]
        assert identity in {hit["id"] for hit in catalog_hits}
    assert nodes["claim:stable-capability-fields.core"]["state"] == "argument"
    for study in (node for node in nodes.values() if node["kind"] == "study"):
        run = nodes[study["featured_run"]]
        assert all(study[field] == run[field] for field in ("summary", "limit", "disposition")), study["id"]
    for task in json.loads(read(RETRIEVAL_TASKS)):
        hits = kg.search(graph, task["query"], kind=task["kind"], limit=3)["matches"]
        assert task["target"] in {hit["id"] for hit in hits}, task["query"]
    assert not kg.search(graph, "zzzxxy unrelated nonexistent term")["matches"]

    start, end = "reader_unit:unit-09", "study_run:verifier-floor-cache"
    route = kg.connection(graph, start, end)
    assert route["status"] == "found" and route["authority"] == "navigation_only"
    assert [row["predicate"] for row in route["edges"]] == [
        "teaches_chapter", "owns_claim", "investigates", "retains_run",
    ]
    assert nodes[end]["limit"] and nodes[end]["result_sha256"]
    assert kg.connection(graph, end, start)["nodes"] == list(reversed(route["nodes"]))
    assert kg.connection(graph, start, end, depth=3)["status"] == "no_route_within_depth"
    assert not kg.connection(graph, start, end, predicates=("atom",))["edges"]

    def changed_bytes(path):
        return read(path) + (b"\n" if path == kg.STRUCTURE else b"")

    # A similar spelling or the same label on a different owner cannot acquire a route.
    def unreviewed(path):
        if path == kg.INVENTORY:
            inventory = json.loads(read(path))
            next(r for r in inventory if r["id"] == "viea")["chapter_targets"].extend(["77", "05"])
            return kg.json_bytes(inventory)
        if path == kg.CLAIMS:
            registry = json.loads(read(path))
            registry["atoms"][0]["dependencies"].extend(["memory-engineering-vcm.core",
                                                        "privacy-rights-and-legal-constraints"])
            return kg.json_bytes(registry)
        return read(path)

    gaps = compile_snapshot(unreviewed)["unresolved"]
    assert Counter(row["target_ref"] for row in gaps) == Counter([
        "77", "05", "memory-engineering-vcm.core", "privacy-rights-and-legal-constraints"])
    assert compile_snapshot(changed_bytes)["snapshot_id"] != graph["snapshot_id"]
    assert kg.json_bytes(graph) == kg.json_bytes(compile_snapshot())
    print(f"Knowledge graph validated: {len(nodes)} nodes, {len(graph['edges'])} edges, and "
          f"{len(graph['unresolved'])} recorded unresolved references.")


if __name__ == "__main__":
    main()
