#!/usr/bin/env python3
"""Validate the executable three-product projections and their negative controls."""

from __future__ import annotations

import argparse
from collections import defaultdict
import copy
import gzip
import importlib.util
import hashlib
from html import escape, unescape
import current_support as support
import json
from pathlib import Path
import re
from urllib.parse import urlencode, unquote, urlsplit

from book_rehearsal import budget, workspace
import release_trace_tool
import scifact_certification
import research_studies as research
import agent_reading
import book_knowledge_graph as graph
import book_semantic_diff
import build_knowledge_graph_companion as knowledge
import validate_book_knowledge_graph as graph_checks
from research_case_rows import anchor as research_anchor, export_csv, publication_measurements, rows_for
from build_canonical_public_status import ROOT, build_status, validate_against_schema
from build_human_reader_public_site import LinkParser
from build_product_projections import (
    CONTRACTS,
    CONTRIBUTIONS,
    MANIFEST_SCHEMA_VERSION,
    SPINE,
    STRUCTURE,
    UNIT_CROSSWALK,
    build_evidence,
    build_narrative,
    build_reference,
    canonical_chapters,
    sha256_file,
    write_json,
    build_products,
)
from build_reader_edition import (
    filter_structure_for_narrative_spine,
    generate as generate_reader,
    source_snapshot,
    load_narrative_spine,
)


SPINE_SCHEMA = ROOT / "schemas" / "narrative_product_spine.schema.json"
PROJECTION_SCHEMA = ROOT / "schemas" / "product_projection_manifest.schema.json"
DOC = ROOT / "docs" / "product_projection_artifacts.md"


def research_lookup_errors(records):
    reader_path = ROOT / "skills" / "asi-stack-reader" / "scripts" / "read_book.py"
    spec = importlib.util.spec_from_file_location("public_research_lookup", reader_path)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    clues = {
        "repetition loops stop decoding intervention": "decoding-quality-at-fixed-weights",
        "judge false stops on legitimate repeated lines": "decoding-quality-at-fixed-weights",
        "backend sampling multi slot prefill interactive latency": "mixed-prefill-tail-latency",
        "short prompts blocked by long uncached prefill": "mixed-prefill-tail-latency",
        "document QA split chunks two conditions retrieval answer checker": "model-failure-diagnosis",
        "two required facts retrieved separately": "model-failure-diagnosis",
    }
    errors = []
    for result in reader.find_records(records, clues):
        key = "evidence_passage:" + clues[result["query"]]
        matches = result["matches"]
        if not matches or matches[0]["id"] != key:
            errors.append("Research symptom fails to rank its deciding passage first: " + result["query"])
    return errors


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_into(output: Path, status: dict) -> None:
    structure = load(STRUCTURE)
    spine = load(SPINE)
    contribution_data = load(CONTRIBUTIONS)
    canonical = canonical_chapters(structure)
    assignments = {row["chapter_id"]: row for row in contribution_data["chapter_assignments"]}
    narrative = build_narrative(output, canonical, spine, assignments)
    reference = build_reference(output, canonical, assignments, structure=structure)
    evidence = build_evidence(output, status)
    root = {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "generated_from": {
            "canonical_status_id": status["status_id"],
            "source_commit": status["source_commit"],
            "chapter_count": status["counts"]["chapters"],
            "source_count": status["counts"]["sources"],
            "structure_sha256": sha256_file(STRUCTURE),
            "contract_sha256": sha256_file(CONTRACTS),
            "narrative_spine_sha256": sha256_file(SPINE),
            "narrative_unit_crosswalk_sha256": sha256_file(UNIT_CROSSWALK),
        },
        "products": [
            {
                "id": "narrative_book",
                "status": narrative["status"],
                "entry_path": "narrative-book/index.html",
                "manifest_path": "narrative-book/manifest.json",
                "entry_count": narrative["selected_chapter_count"],
            },
            {
                "id": "architecture_reference",
                "status": reference["status"],
                "entry_path": "architecture-reference/index.html",
                "manifest_path": "architecture-reference/manifest.json",
                "entry_count": reference["chapter_count"],
            },
            {
                "id": "evidence_registry",
                "status": evidence["status"],
                "entry_path": "evidence-registry/index.html",
                "manifest_path": "evidence-registry/manifest.json",
                "entry_count": evidence["entry_count"],
            },
        ],
        "non_claims": [
            "Product projection is not product approval or publication review.",
            "Projection changes navigation and density, not canonical claim support.",
            "The canonical source tree and its evidence records remain authoritative.",
        ],
    }
    write_json(output / "product-projections.json", root)


def snapshot_errors(output: Path, evidence: dict) -> list[str]:
    errors: list[str] = []
    for group in evidence.get("groups", []):
        for entry in group.get("entries", []):
            if entry.get("publication_mode") != "content_addressed_snapshot":
                continue
            path = output / "evidence-registry" / entry["projection_path"]
            if not path.is_file():
                errors.append(f"missing evidence snapshot {entry['projection_path']}")
            elif sha256(path) != entry.get("sha256"):
                errors.append(f"evidence snapshot digest mismatch {entry['projection_path']}")
            canonical = ROOT / str(entry.get("canonical_path", ""))
            if canonical.is_file() and sha256(canonical) != entry.get("sha256"):
                errors.append(f"evidence snapshot is stale against canonical source {entry['canonical_path']}")
    return errors


def research_projection_errors(output: Path, source_commit: str, site: Path | None = None) -> list[str]:
    def read(path):
        return (ROOT / path).read_bytes()

    registry = output / "evidence-registry"
    manifest = json.loads(read(research.RECORDS))
    studies = research.studies_from(manifest, read)
    for run in manifest["runs"]:
        research.check_replay_inputs(run, read)
    paths = {
        "research-studies.json": json.dumps({
            "schema_version": manifest["schema_version"], "source_commit": source_commit,
            "studies": studies, "agenda": manifest["agenda"], "independent_reports": manifest["independent_reports"],
            "comparisons": research.comparisons(read),
        }, indent=2, ensure_ascii=False).encode() + b"\n",
        "results.csv": read(Path("research/results.csv")),
        "verifier-replay.zip": research.verifier_archive(read),
        "study-case-browser.js": read(Path("assets/study-case-browser.js")),
        research.AUDIT_PACKAGE: research.audit_replay_archive(manifest, read),
        research.RECEIVER_PACKAGE: research.receiver_replay_archive(manifest, read),
        research.GIT_PACKAGE: research.git_replay_archive(manifest, read),
    }
    analyzer_script, analyzer_metadata = release_trace_tool.artifact(read, source_commit)
    paths[release_trace_tool.FILENAME] = analyzer_script
    case_rows = {
        run["id"]: rows_for(run["format"], json.loads(read(Path(run["result"]))))
        for study in studies for run in study["runs"]
    }
    paths.update({f"cases-{run_id}.csv": export_csv(run_id, rows) for run_id, rows in case_rows.items()})
    errors = [
        f"research projection is missing or stale: {name}" for name, expected in paths.items()
        if not (registry / name).is_file() or (registry / name).read_bytes() != expected
    ]
    if len(analyzer_script) > 15000 or release_trace_tool.CITATION.encode() not in analyzer_script:
        errors.append("The executable release analyzer exceeds its read budget or lacks its exact citation")
    compile(analyzer_script, release_trace_tool.FILENAME, "exec")
    comparisons = (registry / "research-comparisons.html").read_text() if site else ""
    for name, source in (
        ("atlas-estimator-example", research.ATLAS_EXAMPLE / "result.json"),
        ("dory-serving-depth", research.DORY_STUDY / "results.json"),
        ("research-inference-judgment", research.INFERENCE_STUDY / "scores.json"),
    ):
        data = registry / (name + ".json")
        page = name + ".html"
        if (not data.is_file() or load(data) != load(ROOT / source)
                or not (registry / page).is_file() or (site and f'href="{page}"' not in comparisons)):
            errors.append("Research supplement is missing, stale, or undiscoverable: " + name)
    for study in studies:
        for run in study["runs"]:
            if run["format"] != "matched_publication":
                continue
            name = f'measurements-{run["id"]}.json'
            result = load(ROOT / run["result"])
            target = registry / name
            if (not target.is_file() or load(target) != publication_measurements(run, result)
                    or f'href="{name}"' not in (registry / research.study_page(study["id"])).read_text()):
                errors.append("Typed release measurements differ from the cited result or lack a run link: " + name)
    import chapter_challenges
    challenge_index = (registry / "index.html").read_text()
    for challenge in json.loads(read(chapter_challenges.PATH))["atoms"]:
        if not all(escape(challenge[field]) in challenge_index for field in (
            "proposition", "alternative", "counterexample", "falsifier", "next_observation"
        )):
            errors.append("Missing comparison for " + challenge["id"])
        if site:
            chapter = site / "chapters" / (challenge["chapter_id"] + ".html")
            if f'id="{challenge["anchor"]}"' not in chapter.read_text():
                errors.append("Missing example for " + challenge["id"])
    citations = list(graph.claim_citations(read))
    citation_page = registry / "claim-citations.html"
    reviews = support.current_support(read)
    if load(registry / "support-review.json") != reviews:
        errors.append("stale support review")
    for key, review in reviews.items():
        html = citation_page.read_text()
        body = html.partition(f'<section id="review-{key}">')[2].partition("</section>")[0]
        if any(escape(review[field]) not in body for field in ("effective", "scope", "reason", "recorded_scope")):
            errors.append("missing current decision or history for " + key)
    citation_data = registry / "claim-citations.json"
    if not citation_page.is_file() or not citation_data.is_file() or load(citation_data) != citations:
        errors.append("non-core citation data differs from the retained evidence decisions")
    else:
        html = citation_page.read_text()
        for citation in citations:
            identity = citation["id"]
            record = html.partition(f'<section id="{identity}">')[2].partition("</section>")[0]
            if (escape(citation["proposition"]) not in record
                    or any(escape(limit) not in record for limit in citation["limits"])
                    or f'href="knowledge-graph/?{urlencode({"node": "claim:" + citation["parent"]})}"' not in record
                    or f'href="../../appendices/C_claim_evidence_matrix.html#{citation["chapter_claim"]}"' not in record):
                errors.append(f"non-core citation lost proposition, parent, or scope: {identity}")
            for name in (citation["run"], citation["transition"]):
                snapshot = registry / "artifacts" / name
                if (f'href="artifacts/{name}"' not in record or not snapshot.is_file()
                        or snapshot.read_bytes() != read(name)):
                    errors.append(f"non-core citation target differs from its retained bytes: {name}")
    transfer = ROOT / "experiments/researcher_search_transfer"
    reserved = load(transfer / "queries.json")
    scored = load(transfer / "results.json")
    published_search = (registry / "search-transfer.html").read_text()
    if len(scored["queries"]) != len(reserved) or len(reserved) != 8:
        errors.append("reserved search report lost one or more questions")
    for label in ("before", "after"):
        observed = load(transfer / (label + ".json"))
        public_name = f"search-transfer-{label}.json"
        if (load(registry / public_name) != observed or public_name not in published_search
                or scored[label + "_revision"] != observed["revision"]):
            errors.append(f"reserved search observation differs from published report: {label}")
        if len(observed["rows"]) != len(reserved):
            errors.append(f"reserved search observation incomplete: {label}")
        for (question, anchor), raw, row in zip(reserved, observed["rows"], scored["queries"]):
            target = row["target"]
            links = raw["links"]
            rank = links.index(target) + 1 if target in links else 0
            if (row["query"] != question or raw["query"] != question or raw["target"] != anchor
                    or not target.endswith("#" + anchor) or row[label] != rank
                    or escape(question) not in published_search or escape(target.removeprefix("/asi-stack-book/")) not in published_search):
                errors.append(f"reserved search row or published destination differs: {label}, {question}")
    bibliography = registry / "bibliographies"
    external = {row["id"] for row in load(ROOT / "sources/source_inventory.json")
                if row["priority"] == "external_literature"}
    expected = {"external":external}
    for part in load(ROOT / "book_structure.json")["parts"]:
        for chapter in part["chapters"]:
            body = (ROOT / chapter["file"]).read_text().split("---\n", 2)[-1]
            cited = set(re.findall(r"\bext_[a-zA-Z0-9_]+\b", body)) & external
            expected[chapter["id"]] = set(chapter["source_ids"]) | cited
            if site:
                chapter_path = chapter["file"].replace(".qmd", ".html")
                anchors = set(re.findall(r'\sid="([^"]+)"', (site / chapter_path).read_text()))
                passages = (bibliography / (chapter["id"] + ".html")).read_text()
                for fragment in set(re.findall(re.escape(chapter_path) + r'#([^"]+)', passages)) - anchors:
                    errors.append(f"Bibliography passage missing: {chapter_path}#{fragment}")
    for key, identities in expected.items():
        records = load(bibliography / (key + ".json"))
        bib = (bibliography / (key + ".bib")).read_text()
        if (not identities.issubset({r["id"] for r in records}) or
                any("{" + r["id"] + ",\n" not in bib for r in records)):
            errors.append(f"chapter bibliography differs from source assignments: {key}")
    for study in studies:
        keys = {r["id"] for r in load(bibliography / ("study-" + study["id"] + ".json"))}
        if any("run-" + run["id"] not in keys for run in study["runs"]):
            errors.append(f"study bibliography lost a pinned protocol: {study['id']}")
    from importlib.util import spec_from_file_location, module_from_spec
    location = ROOT / "experiments/matched_publication_boundary"
    spec = spec_from_file_location("matched_release_replay", location / "score.py")
    scorer = module_from_spec(spec)
    spec.loader.exec_module(scorer)
    observed = load(location / "observations.json")
    scorer.score(observed)
    for field, bad in (("observed", "0" * 64), ("status", 503)):
        changed = copy.deepcopy(observed)
        row = next(row for row in changed if row["id"] == "click-exact-down-separate")
        row["arms"]["direct"][field] = bad
        try:
            scorer.score(changed)
        except ValueError as error:
            if row["id"] + " / direct" not in str(error):
                errors.append(f"Release replay failed without identifying the observation: {field}")
        else:
            errors.append(f"Release replay accepted an inconsistent observation: {field}")
    if site:
        dictionary_dir = registry / "knowledge-graph"
        terms = load(dictionary_dir / "dictionary.json")["terms"]
        terms_by_id = {r["id"]:r for r in terms}
        vocabulary = load(ROOT / "products/ai_dictionary.json")
        for row in vocabulary:
            key = "concept:" + graph.research_dictionary.term_id(row["term"])
            if key not in terms_by_id or terms_by_id[key]["aliases"] != row["aliases"]:
                errors.append("Dictionary term or aliases missing: "+key)
        subject = load(site / "terminology/subject-index.json")
        occurrences = load(site / "terminology/concordance.json")
        works = load(dictionary_dir / "works.json")
        if any(index["source_commit"] != source_commit for index in (subject, occurrences, works)):
            errors.append("Terminology indexes use a different revision")
        if {r["id"] for r in works["works"]} != {"source:"+r["id"] for r in load(ROOT / graph.INVENTORY)}:
            errors.append("Works index differs from the book source inventory")
        practical = graph.research_dictionary.practical_volumes(load(STRUCTURE), ROOT)
        agent_reading.validate_volumes(subject["volumes"])
        if (len(subject["volumes"]) != len(expected) + len(load(ROOT / graph.READER_MANIFEST)["units"]) + len(practical)
                or [(v["id"], v["title"], v["path"]) for v in subject["volumes"][-len(practical):]] != practical):
            errors.append("Subject index lacks complete edition coverage")
        if not occurrences["occurrences"].get("concept:transformer"):
            errors.append("Missing transformer concordance")
        agent = load(site / "agent-index.json")
        homepage = (site / "index.html").read_text()
        agent_entry = (site / "llms.txt").read_text()
        if (agent["source_commit"] != source_commit or "](agent-index.json)" not in agent_entry
                or 'href="llms.txt"' not in homepage or agent.get("reading") != agent_reading.READING):
            errors.append("Agent index is unreachable from the homepage or differs from the publication revision")
        passages = load(site / agent["passage_editions"])
        if passages != dict(source_commit=source_commit, pairs=load(ROOT / agent_reading.EDITION_PAIRS)):
            errors.append("Passage-level edition links differ from their authored mapping")
        discovery = load(site / agent["evidence_discovery"])
        if discovery["snapshot_id"] != agent["snapshot_id"] or any(
                row.get("measurement") == "Case identifier" for row in discovery["records"]):
            errors.append("Compact discovery includes bulk cases or differs from the agent index snapshot")
        public_records = {row["id"]: row for row in load(dictionary_dir / "evidence-catalog.json")["records"]}
        mining_packets = agent_reading.project_mining(
            load(ROOT / agent_reading.PROJECT_FINDINGS),
            {row["id"]: dict(public_records[row["id"]], **{field: row[field] for field in ("section_url", "superseded_by")
                                                        if field in row}) for row in discovery["records"]},
            source_commit, agent["snapshot_id"], analyzer_metadata)
        mining_route = agent_reading.PROJECT_MINING
        if (agent.get("project_mining") != mining_route
                or f'href="{mining_route}"' not in (site / "index.html").read_text()
                or any(mining_route not in path.read_text() for path in
                       (ROOT / "README.md", site / "llms.txt", registry / "SKILL.md"))
                or any(agent_reading.PROJECT_MINING_SCOPE not in path.read_text()
                       for path in (site / "llms.txt", registry / "SKILL.md"))):
            errors.append("Project mining is missing from a public entry point")
        analyzer = mining_packets["agent/findings/shared-release-observations.json"].get("analyzer")
        study = (site / release_trace_tool.STUDY_PATH).read_text()
        if (analyzer != analyzer_metadata or analyzer_metadata["sha256"] not in study
                or f"]({release_trace_tool.TOOL_PATH})" not in agent_entry
                or f'id="{release_trace_tool.ANCHOR}"' not in study
                or f'href="{release_trace_tool.FILENAME}" download' not in study):
            errors.append("The executable release analyzer or its exact citation is missing from public discovery")
        for route, canonical, study_path in (
            (release_trace_tool.POLICY_EXPORT, release_trace_tool.CITATION, release_trace_tool.STUDY_PATH),
            (scifact_certification.EXPORT,
             agent_reading.BOOK + scifact_certification.STUDY_PATH + "#" + scifact_certification.ANCHOR,
             scifact_certification.STUDY_PATH),
        ):
            targets = (site / route, registry / "index.html", registry / "research-comparisons.html", site / study_path)
            if (not all(path.is_file() for path in targets)
                    or f'href="{route}"' not in homepage
                    or f"]({route})" not in agent_entry
                    or any(f'href="../../{route}"' not in path.read_text() for path in targets[1:])):
                errors.append("A compact research route is missing from public navigation: " + route)
                continue
            packet = load(targets[0])
            if (packet["source_commit"] != source_commit or packet["url"] != canonical
                    or not canonical.partition("#")[2] or targets[0].stat().st_size > agent_reading.COMPACT_READ_BYTES):
                errors.append("Compact research route has stale provenance, incorrect citation or oversized payload: " + route)
            if route == release_trace_tool.POLICY_EXPORT and packet.get("analyzer") != analyzer_metadata:
                errors.append("Compact policy does not identify the exact analyzer")
            if route == scifact_certification.EXPORT:
                record = public_records[scifact_certification.RECORD]
                diagnostics = next(row for row in packet["evidence"] if row["id"] == record["id"])
                for field in ("comparison", "certification_failures", "result_sha256", "disposition"):
                    if diagnostics.get(field) != record[field]:
                        errors.append("Compact SciFact diagnostics differ from retained run: " + field)
                if scifact_certification.FOLLOW_UP not in packet["text"]:
                    errors.append("Compact SciFact diagnostics omit the prespecified comparison thresholds")
                download = load(registry / "scifact-certification-failures.json")
                if (scifact_certification.paired_summary(download) not in packet["text"]
                        or download["paired_outcomes"] != diagnostics["certification_failures"]["paired_outcomes"]):
                    errors.append("Compact SciFact flows differ from the paired download")
        dory_roles = dict(selection=agent_reading.BOOK + research.DORY_POLICY,
                          observations=agent_reading.BOOK + research.DORY_OBSERVATIONS)
        dory_policy = load(site / research.DORY_POLICY_EXPORT)
        dory_observations = load(site / research.DORY_OBSERVATIONS_EXPORT)
        if (f'href="{research.DORY_POLICY_EXPORT}"' not in homepage
                or f"]({research.DORY_POLICY_EXPORT})" not in agent_entry):
            errors.append("Homepage or agent entry omits the compact Dory selection policy")
        for role, route, packet in (
            ("selection", research.DORY_POLICY_EXPORT, dory_policy),
            ("observations", research.DORY_OBSERVATIONS_EXPORT, dory_observations),
        ):
            if (packet["source_commit"] != source_commit or packet["url"] != dory_roles[role]
                    or packet.get("citation_roles") != dory_roles
                    or (site / route).stat().st_size > agent_reading.COMPACT_READ_BYTES):
                errors.append("Dory passage has stale provenance, incorrect citation roles or oversized payload: " + route)
        if (dory_policy.get("compact_citation") != agent_reading.BOOK + research.DORY_POLICY_EXPORT
                or research.DORY_LOOKUP_EXAMPLE not in dory_policy["text"]
                or dory_policy.get("fixed_checkpoint") != research.dory_policy_observations(
                load(ROOT / research.DORY_STUDY / "results.json"))
                or dory_observations["reading"].get("selection_section_url")
                != agent_reading.BOOK + research.DORY_POLICY_EXPORT):
            errors.append("Dory passage omits the audited rows, worked lookup screen or direct citation")
        history = load(site / release_trace_tool.RESULT_EXPORT)
        historical_page = site / release_trace_tool.RESULT_PAGE
        policy = load(site / release_trace_tool.POLICY_EXPORT)
        if (f'href="{release_trace_tool.RESULT_PAGE}"' not in homepage
                or f'href="{release_trace_tool.RESULT_EXPORT}"' not in homepage
                or not historical_page.is_file()
                or f'{release_trace_tool.STUDY_PATH.rsplit("/", 1)[-1]}#{release_trace_tool.RESULT_ANCHOR}' not in historical_page.read_text()
                or policy.get("reading", {}).get("historical_result_url") != agent_reading.BOOK + release_trace_tool.RESULT_EXPORT
                or release_trace_tool.RECIPROCAL not in policy["text"]
                or history["source_commit"] != source_commit):
            errors.append("Release policy or the brief historical result lost its evidence route or reciprocal gate")
        for route, packet in mining_packets.items():
            path = site / route
            if not path.is_file() or path.read_text() != agent_reading.serialize(packet):
                errors.append("Project mining route differs from the revision-bound evidence: " + route)
        lookup = load(site / agent["evidence_lookup"]["catalog"])
        if agent.get("route_lookup") != dict(version=1, template=agent_reading.SECTION_LOOKUP, prefix_length=2):
            errors.append("Missing versioned section lookup")
        for path, decision in agent_reading.lab_decisions(site, read, source_commit, agent["snapshot_id"]):
            if not (site / path).is_file() or load(site / path) != decision:
                errors.append("Missing or stale decision and replay " + path)
        for path, descriptor in agent_reading.practice_descriptors(site, read, source_commit,
                                                                  agent["snapshot_id"], subject["volumes"]):
            if not (site / path).is_file() or load(site / path) != descriptor:
                errors.append("Missing practice descriptor " + path)
        if agent.get("word_lookup") != agent_reading.WORD_LOOKUP:
            errors.append("Missing word lookup")
        for path, shard in agent_reading.word_shards(subject["volumes"], source_commit, agent["snapshot_id"]):
            if not (site / path).is_file() or load(site / path) != shard:
                errors.append("Incorrect word lookup " + path)
        for path, shard in agent_reading.route_shards(subject["volumes"], lookup["records"],
                                                     source_commit, agent["snapshot_id"]):
            if not (site / path).is_file() or load(site / path) != shard:
                errors.append("Incorrect section lookup " + path)
        if (lookup["snapshot_id"] != agent["snapshot_id"] or lookup["source_commit"] != source_commit
                or lookup.get("reading") != agent_reading.READING
                or lookup["records"] != agent_reading.lookup_rows(discovery["records"])):
            errors.append("Agent lookup does not match the revision-bound discovery routes")
        errors.extend(research_lookup_errors(lookup["records"]))
        study_proof_path = agent["evidence_lookup"]["topics"]["Studies and proofs"]
        study_proof = load(site / study_proof_path)
        if (study_proof_path != agent_reading.STUDY_PROOF_LOOKUP
                or study_proof["snapshot_id"] != agent["snapshot_id"] or study_proof["source_commit"] != source_commit
                or study_proof.get("reading") != agent_reading.READING
                or study_proof["records"] != agent_reading.study_proof_lookup_rows(discovery["records"])
                or (site / study_proof_path).stat().st_size >= (site / agent["evidence_lookup"]["catalog"]).stat().st_size
                or f"]({study_proof_path})" not in agent_entry):
            errors.append("Study and proof lookup lacks its compact revision-bound routes or agent entry link")
        proof_path = agent["evidence_lookup"]["topics"]["Proofs"]
        proof_lookup = load(site / proof_path)
        cards = graph.declaration_cards(read)
        proof_cards = {row["name"]: card["reading_context"]
                       for card in cards.values() for row in card["declarations"]}
        proof_clues = {row["name"]: {field: row[field] for field in ("aliases", "question") if field in row}
                       for card in cards.values() for row in card["declarations"]}
        proof_tests = {row["name"]: row["empirical_test"] for card in cards.values()
                       for row in card["declarations"] if "empirical_test" in row}
        if (proof_path != agent_reading.PROOF_LOOKUP or proof_lookup["snapshot_id"] != agent["snapshot_id"]
                or proof_lookup["source_commit"] != source_commit or proof_lookup.get("reading") != agent_reading.PROOF_READING
                or proof_lookup["records"] != agent_reading.proof_lookup_rows(discovery["records"])
                or {row["id"] for row in proof_lookup["records"]} != {"evidence_passage:" + name for name in proof_cards}
                or any({key: row[key] for key in ("aliases", "question") if key in row}
                       != proof_clues.get(row["id"].removeprefix("evidence_passage:")) for row in proof_lookup["records"])
                or (site / proof_path).stat().st_size >= (site / study_proof_path).stat().st_size
                or (site / proof_path).stat().st_size > agent_reading.COMPACT_READ_BYTES
                or f"]({proof_path})" not in agent_entry):
            errors.append("Proof lookup lacks its complete, compact revision-bound routes or agent entry link")
        for name, (route, rows) in agent_reading.focused_topics(discovery["records"]).items():
            topic = load(site / route)
            if (agent["evidence_lookup"]["topics"].get(name) != route or topic["source_commit"] != source_commit
                    or topic["snapshot_id"] != agent["snapshot_id"] or topic["records"] != rows or not rows
                    or topic.get("reading") != agent_reading.TOPIC_READING
                    or (route == agent_reading.COST_LOOKUP and {row["id"] for row in rows} != agent_reading.COST_RECORDS)
                    or (site / route).stat().st_size > agent_reading.COMPACT_READ_BYTES
                    or f"]({route})" not in agent_entry):
                errors.append("Focused lookup lacks its revision-bound routes or agent entry link: " + name)
        scifact_path = agent["evidence_lookup"]["topics"]["SciFact"]
        scifact = load(site / scifact_path)
        scifact_ids = {row["id"] for row in scifact["records"]}
        if (scifact_path != agent_reading.SCIFACT_LOOKUP
                or scifact["snapshot_id"] != agent["snapshot_id"] or scifact["source_commit"] != source_commit
                or scifact.get("reading") != agent_reading.READING
                or scifact["records"] != agent_reading.scifact_lookup_rows(discovery["records"])
                or not {"study_run:scifact-release", "study_run:fresh-citation-retrieval", "study_run:three-paper-selection",
                        "evidence_case:scifact-release--75-triage", "evidence_passage:scifact-scoring-ceiling"} <= scifact_ids
                or (site / scifact_path).stat().st_size >= (site / agent["evidence_lookup"]["catalog"]).stat().st_size
                or f"]({scifact_path})" not in agent_entry):
            errors.append("SciFact lookup lacks its compact, revision-bound study routes or agent entry link")
        byteflow = next((row for row in lookup["records"] if "ByteFlow" in row.get("aliases", [])), None)
        if byteflow is None or byteflow["id"] != "evidence_passage:byteflow-boundary-budget":
            errors.append("Compact lookup is missing the ByteFlow comparison")
        discovery_by_id = {row["id"]: row for row in discovery["records"]}
        semantic_path = agent["semantic_review"]
        semantic = load(site / semantic_path)
        if (semantic_path != "products/evidence-registry/semantic-review.json"
                or semantic != book_semantic_diff.latest_report(ROOT, source_commit, lambda name: read(Path(name)))
                or 'href="semantic-review.json"' not in (registry / "semantic-review.html").read_text()
                or 'href="semantic-review.html"' not in (registry / "index.html").read_text()):
            errors.append("Semantic review differs from its revision-bound sources or loses public discovery")
        authored_passages = load(ROOT / graph.PASSAGES)
        corrections = {
            link["target"]: discovery_by_id["evidence_passage:" + row["id"]]
            for row in authored_passages for link in row["links"]
            if link["predicate"] == "supersedes_decision"
        }
        expected_versions = {"evidence_passage:" + row["id"]: row["record_version"]
                             for row in authored_passages if "record_version" in row}
        authored_contexts = {"evidence_passage:" + row["id"]: row["compact_context"]
                             for row in authored_passages if row.get("compact_context")}
        related_packets = agent_reading.linked_packets(discovery["records"], authored_passages)
        study_directories = agent_reading.run_sections(discovery["records"])
        runs_by_id = {run["id"]: run for run in manifest["runs"]}
        rendered_runs = {run["id"]: run for study in studies for run in study["runs"]}
        for row in discovery["records"]:
            for destination in [row, *row.get("locators", []), *row.get("compact_context", [])]:
                direct = destination.get("section_url", "")
                if not direct.startswith(tuple(agent_reading.BOOK + root for root in
                                               ("agent/sections/", "agent/passages/", "agent/compact/evidence/"))):
                    errors.append("Discovery result is missing a section export: " + destination["url"])
                    continue
                path, fragment = agent_reading.section_target(destination["url"], study=destination.get("kind") == "study")
                passage_file = site / unquote(direct.removeprefix(agent_reading.BOOK))
                passage = load(passage_file)
                cited = urlsplit(passage["url"])
                if (passage["source_commit"] != source_commit or not passage["text"] or not passage["url"].startswith(agent_reading.BOOK)
                        or not cited.path.endswith("/" + path) or unquote(cited.fragment) != fragment):
                    errors.append("Discovery export does not cite the exact rendered passage: " + destination["url"])
                reading = passage.get("reading", {})
                if (any(reading.get(k) != value for k, value in agent_reading.passage_reading(passage["url"]).items())
                        or any(urlsplit(url).path.endswith(".zip") for url in passage["links"])):
                    errors.append("Passage lacks compact reading guidance or exposes a replay link: " + destination["url"])
                if destination is row:
                    if (path == agent_reading.RECEIVER_PAGE
                            and reading.get("run_catalog_url") != agent_reading.BOOK + agent_reading.RECEIVER_LOOKUP):
                        errors.append("Receiver passage loses its direct run catalog: " + row["id"])
                    if row["id"] in authored_contexts:
                        locators = row.get("compact_context", [])
                        selection = [{key: value for key, value in locator.items() if key != "section_url"}
                                     for locator in locators]
                        if selection != authored_contexts[row["id"]]:
                            errors.append("Focused packet differs from its authored extract selection: " + row["id"])
                        else:
                            sources = [load(site / unquote(locator["section_url"].removeprefix(agent_reading.BOOK)))
                                       for locator in locators]
                            contexts = [agent_reading.selected_context(source, locator["section_url"], locator)
                                        for source, locator in zip(sources, locators, strict=True)]
                            expected_packet = agent_reading.focused_evidence(
                                sources[0], contexts, locators[0]["section_url"], related_packets[row["id"]])
                            if (passage != expected_packet or passage_file.stat().st_size > agent_reading.COMPACT_READ_BYTES
                                    or any(source["source_commit"] != source_commit for source in sources)):
                                errors.append("Focused packet loses an exact source or exceeds its reading budget: " + row["id"])
                    evidence = next((record for record in passage.get("evidence", []) if record["id"] == row["id"]), None)
                    if evidence is None:
                        errors.append("Primary export lacks its evidence record: " + row["id"])
                    elif row.get("record_version") or row["id"] in expected_versions:
                        version = expected_versions.get(row["id"])
                        current = corrections.get(row["id"])
                        successor = (dict(id=current["id"], url=agent_reading.BOOK + current["url"],
                                          section_url=current["section_url"]) if current else None)
                        if (row.get("record_version") != version or evidence.get("record_version") != version
                                or row.get("superseded_by") != successor or evidence.get("superseded_by") != successor):
                            errors.append("Compact evidence lost the authored historical boundary or direct correction: " + row["id"])
                    elif row["kind"] == "evidence_case" and not all(evidence.get(key) for key in
                            ("limit", "case_id", "case_sources", "result_sha256", "evidence_revision")):
                        errors.append("Case export lacks one or more citation fields: " + row["id"])
                    elif row["kind"] == "evidence_case":
                        run = evidence.get("study_run", {})
                        expected = discovery_by_id.get(row["id"].replace("evidence_case:", "study_run:", 1).split("--", 1)[0], {})
                        if (not run or run.get("id") != expected.get("id")
                                or run.get("section_url") != expected.get("section_url")
                                or run.get("url") != agent_reading.BOOK + expected.get("url", "")
                                or not all(run.get(field) for field in ("method", "limit"))):
                            errors.append("Case export does not link its run method and limits: " + row["id"])
                    elif row.get("measurement") == "Formal declaration":
                        declaration = evidence.get("declaration", {})
                        context = declaration.get("context", {})
                        context_route = context.get("section_url", "")
                        if (not declaration.get("statement")
                                or declaration.get("empirical_test") != proof_tests.get(row["id"].split(":", 1)[1])
                                or not context_route.startswith(agent_reading.BOOK + "agent/sections/")
                                or passage_file.stat().st_size > agent_reading.COMPACT_READ_BYTES):
                            errors.append("Formal export lacks its declaration or application passage: " + row["id"])
                        else:
                            application = load(site / unquote(context_route.removeprefix(agent_reading.BOOK)))
                            if (application["source_commit"] != source_commit or context != agent_reading.selected_context(
                                    application, context_route, proof_cards[row["id"].split(":", 1)[1]])):
                                errors.append("Formal export quotes the wrong application paragraph: " + row["id"])
                    if row["kind"] == "study_run":
                        run_id = row["id"].split(":", 1)[1]
                        run = runs_by_id[run_id]
                        route = (reading.get("protocol_url") or "").removeprefix(agent_reading.RAW_REPO)
                        revision, _, protocol = route.partition("/")
                        if (not evidence or revision != evidence.get("evidence_revision") or not protocol
                                or hashlib.sha256(read(Path(protocol))).hexdigest() != evidence.get("protocol_sha256")
                                or "Run from a checkout at this evidence revision" in passage["text"]
                                or 'data-agent-verification><summary>Replay and verify this run' not in (site / path).read_text()):
                            errors.append("Study protocol or replay is absent or exposed at the wrong reading tier: " + row["id"])
                        case_csv = Path(path).parent / f"cases-{run_id}.csv"
                        expected_cases = {case["id"].split("--", 1)[1]: case["section_url"]
                                          for case in discovery["records"]
                                          if case["id"].startswith(f"evidence_case:{run_id}--")}
                        if (reading.get("recorded_result_url") != agent_reading.RAW_REPO + f'{run["source_commit"]}/{run["result"]}'
                                or reading.get("case_table_url") != agent_reading.BOOK + case_csv.as_posix()
                                or not (site / case_csv).is_file()
                                or {case["case_id"]: case["section_url"] for case in reading.get("case_sections", [])} != expected_cases
                                or bool(reading.get("rerun_scope")) != (run["format"] in research.FRESH_OBSERVATION_FORMATS)):
                            errors.append("Study export lacks the exact result, case routes, or network rerun boundary: " + row["id"])
                        if evidence and any(evidence.get(field) != run[field]
                                            for field in ("unmeasured", "outside_question") if field in run):
                            errors.append("Study run export lost an authored measurement limit: " + row["id"])
                        if evidence and evidence.get("summary") != rendered_runs[run_id]["summary"]:
                            errors.append("Study run export differs from the authored measurement summary: " + row["id"])
                        if run["format"] == "sygus_external" and (
                                passage_file.stat().st_size > agent_reading.COMPACT_READ_BYTES
                                or any(term not in passage["text"] for term in (
                                    "Equal proposal caps can yield different solve outcomes",
                                    "library preprocessing", "fully expanded operator applications", "reuse horizon"))):
                            errors.append("SyGuS run exceeds the compact budget or omits cost accounting: " + row["id"])
                        if run["format"] == "multicaller_publication":
                            decision = discovery_by_id[agent_reading.RELEASE_SHARING_RECORD]["section_url"]
                            compact_path = site / unquote(decision.removeprefix(agent_reading.BOOK))
                            if (reading.get("decision_section_url") != decision or not compact_path.is_file()
                                    or compact_path.stat().st_size > agent_reading.COMPACT_READ_BYTES):
                                errors.append("Multi-caller release run lacks its compact sharing comparison")
                            else:
                                compact = load(compact_path)
                                if (compact["source_commit"] != source_commit
                                        or not compact["url"].endswith("#release-sharing-comparison")
                                        or not all(word in compact["text"] for word in (
                                            "distributed direct-side shared lock", "2g requests", "n+2", "update races"))):
                                    errors.append("Compact release sharing comparison lost its design and measurement scope")
                        if run["format"] == "package_transport":
                            measurement_url, exports = agent_reading.transport_exports(
                                dict(run, url=row["url"]), source_commit, lambda name: read(Path(name)))
                            if (reading.get("measurements_url") != measurement_url
                                    or not reading.get("measurements_for") or not reading.get("recorded_result_for")):
                                errors.append("Transport run does not lead to its exact measurement export: " + row["id"])
                            for route, expected in exports.items():
                                projection = site / route
                                if (not projection.is_file() or load(projection) != expected
                                        or projection.stat().st_size > agent_reading.COMPACT_READ_BYTES):
                                    errors.append("Transport export exceeds its reading budget or differs from the pinned result: " + route)
                    if row["kind"] == "study" and evidence:
                        if (reading.get("run_sections") != study_directories[path]
                                or (path == agent_reading.RECEIVER_PAGE
                                    and passage_file.stat().st_size > agent_reading.COMPACT_READ_BYTES)):
                            errors.append("Study overview lacks its complete run directory or exceeds the receiver budget: " + row["id"])
                        featured = discovery_by_id[evidence["featured_run"]]
                        authored = runs_by_id[featured["id"].removeprefix("study_run:")]
                        scope = {field: authored[field] for field in ("unmeasured", "outside_question") if authored.get(field)}
                        expected_scope = dict(run=featured["id"], url=agent_reading.BOOK + featured["url"],
                                              section_url=featured["section_url"], **scope) if scope else None
                        if evidence.get("featured_scope") != expected_scope:
                            errors.append("Study overview lost the identity or scope of its featured run: " + row["id"])
        sections = load(site / agent["section_index"])
        chapter_path = agent["chapter_directory"]
        chapter_directory = load(site / chapter_path)
        if (chapter_path != agent_reading.CHAPTER_DIRECTORY or chapter_directory["source_commit"] != source_commit
                or [row["id"] for row in chapter_directory["records"]] != [volume["id"] for volume in sections["volumes"]]
                or (site / chapter_path).stat().st_size >= (site / agent["section_index"]).stat().st_size
                or f"]({chapter_path})" not in agent_entry):
            errors.append("Compact chapter directory omits volumes, is not revision-bound, or lacks its agent entry link")
        headings = {volume["id"]: set(map(tuple, volume["headings"])) for volume in subject["volumes"]}
        source_volumes = {v["id"]: v for v in subject["volumes"]}
        pairing = {r["chapter_id"]: r["unit_id"] for r in load(site / "reader/route-map.json")["routes"]}
        exercise_owners = set()
        compact_directory = {row["id"]: row for row in chapter_directory["records"]}
        for volume in sections["volumes"]:
            identity = volume["id"]
            volume_path = agent_reading.CHAPTER_INDEX_DIRECTORY + f"/{identity}.json"
            chapter_url = agent_reading.BOOK + volume["path"]
            chapter_index = load(site / volume_path)
            chapter_rows = {row["id"]: row for row in chapter_index["records"]}
            if (compact_directory[identity]["section_url"] != agent_reading.BOOK + volume_path
                    or chapter_index["source_commit"] != source_commit or chapter_index["url"] != chapter_url
                    or {(row["id"], row["title"]) for row in chapter_rows.values()} != headings.get(identity, set())
                    or f'{volume_path}"' not in (site / volume["path"]).read_text()):
                errors.append("Compact chapter index differs from the edition's rendered headings: " + identity)
            if {(row["anchor"], row["heading"]) for row in volume["sections"]} != headings.pop(volume["id"], set()):
                errors.append("Agent section index differs from the rendered headings: " + volume["id"])
            source = dict(volume, headings=[(s["anchor"], s["heading"]) for s in volume["sections"]])
            for position, row in enumerate(volume["sections"]):
                passage = load(site / row["file"])
                if identity == "appendix-implementation-horizons" and row["anchor"].startswith("check-"):
                    task = agent_reading.exercise_packet(passage, row["anchor"], source_volumes, pairing)
                    if passage.get("exercise") != task or task["return_url"] not in passage["links"]:
                        errors.append("Broken exercise or return path " + row["file"])
                    exercise_owners.add(row["anchor"].removeprefix("check-"))
                if volume["scope"] == "technical" and row["anchor"] == "minimum-viable-implementation":
                    if passage.get("exercise_id") != "appendix:appendix-implementation-horizons#check-"+identity:
                        errors.append("Missing exercise relationship " + row["file"])
                if (row["file"] != agent_reading.section_file(identity, row["anchor"])
                        or chapter_rows[row["anchor"]].get("section") != agent_reading.describe_section(source, position, passage["text"])):
                    errors.append("Mismatched passage scope or section identity " + row["file"])
                default = chapter_rows[row["anchor"]]["section_url"]
                compact = load(site / unquote(default.removeprefix(agent_reading.BOOK)))
                if (passage["source_commit"] != source_commit or passage["url"] != chapter_url + "#" + row["anchor"]
                        or compact["source_commit"] != source_commit or compact["url"] != passage["url"]
                        or compact.get("reading") != agent_reading.passage_reading(passage["url"])
                        or ("/compact/" in default and not compact.get("subsections"))):
                    errors.append("Agent section export has an incorrect citation: " + row["file"])
        if exercise_owners != set(pairing):
            errors.append("Individual exercises differ from the paired edition roster")
        if headings or sections["source_commit"] != source_commit:
            errors.append("Agent section index omits volumes or differs from the publication revision")
    cards = graph.declaration_cards(read)
    proof_page = (registry / "proof-declarations.html").read_text()
    for card in cards.values():
        for row in card["declarations"]:
            line = row["origin"]["locator"].split(":")[1]
            if (f'/blob/{source_commit}/{card["module_path"]}#L{line}"' not in proof_page
                    or escape(row["premises"]) not in proof_page):
                errors.append(f"missing theorem locator or premise: {row['name']}")
    first = research.excerpt(studies, research.SITE_REGISTRY, home=True)
    reader = research.excerpt(studies, research.PUBLIC_REGISTRY, home=False)
    for name, data in [(research.HOME_EXCERPT, first), (research.READER_EXCERPT, reader)]:
        if read(name) != data.encode():
            errors.append(f"shared research excerpt is stale: {name}")

    index = (registry / "index.html").read_text()
    agenda = registry / "research-agenda.html"
    if "is the open comparison" in index or not agenda.is_file() or 'href="research-agenda.html"' not in index:
        errors.append("research registry lost its current agenda or retained a stale baseline")
    elif any(escape(row["question"]) not in agenda.read_text() for row in manifest["agenda"]):
        errors.append("active agenda lost a research question")
    for study in studies:
        name = research.study_page(study["id"])
        page = registry / name
        page_html = page.read_text() if page.is_file() else ""
        if (f'href="{name}"' not in index or escape(study["summary"]) not in index
                or escape(study["summary"]) not in page_html or study["result_sha256"] not in page_html):
            errors.append(f"study page or registry summary is missing or stale: {name}")
        if ('src="study-case-browser.js"' not in page_html
                or page_html.count("<details data-study-cases open>") != len(study["runs"])):
            errors.append(f"case view lost its disclosure or filter: {name}")
        decision = page_html.partition('<section id="current-decision">')[2].partition("</section>")[0]
        if study.get("download"):
            package = Path("experiments") / study["download"]
            if (f'href="../../{package.as_posix()}"' not in page_html
                    or f'href="../../{study["worked_example"]}"' not in page_html
                    or sha256(ROOT / package) not in page_html):
                errors.append(f"missing worked example, archive or digest: {name}")
            if site and (not (site / package).is_file() or sha256(site / package) != sha256(ROOT / package)):
                errors.append(f"mismatched public archive: {name}")
        featured = research_anchor(study["featured_run"])
        if (any(escape(study[key]) not in decision for key in ("disposition", "summary", "limit"))
                or f'href="#{featured}"' not in decision
                or not (0 <= page_html.find('id="current-decision"') < page_html.find('id="run-history"'))):
            errors.append(f"featured decision, evidence limit, or run link is stale: {name}")
        claim = study["claim"]["id"]
        claim_route = f"appendices/C_claim_evidence_matrix.html#{claim}"
        if f'href="../../{claim_route}"' not in page_html:
            errors.append(f"missing scoped claim route: {name}")
        for run in study["runs"]:
            run_fragment = research_anchor(run["id"])
            run_text = f'id="{run_fragment}"'
            amount = page_html.count(run_text)
            if amount != 1 or run["result_sha256"] not in page_html:
                errors.append(f"missing or duplicate pinned run: {run['id']}")
            starts = [
                page_html.find(f'id="{research_anchor(run["id"], row["id"])}"')
                for row in case_rows[run["id"]]
            ]
            if any(start < 0 for start in starts) or starts != sorted(set(starts)):
                errors.append(f"missing or unordered paired cases: {run['id']}")
            for position, row in zip(starts, case_rows[run["id"]], strict=True):
                opening = page_html[position:page_html.find(">", position)]
                if any((f" data-{key}" in opening) != row[key] for key in ("disagrees", "exhausted", "adverse")):
                    errors.append(f"case filter tags differ from retained outcomes: {run['id']} {row['id']}")
            if f'href="cases-{run["id"]}.csv"' not in page_html:
                errors.append(f"study page lacks its paired export: {run['id']}")
            kit = (research.AUDIT_PACKAGE if run["id"] in research.AUDIT_REPLAYS
                   else research.RECEIVER_PACKAGE if run["id"] == research.RECEIVER_REPLAY_ID else None)
            fragment_html = page_html.partition(f'<section {run_text}>')[2].partition("</section>")[0]
            if kit and (f'href="{kit}"' not in fragment_html or f'python3 replay.py {run["id"]}' not in fragment_html):
                errors.append(f"standalone replay kit or command is missing: {run['id']}")
        if study["id"] == "verifier-rollout":
            if ('id="independent-checks"' not in page_html
                    or f'/{source_commit}/{research.REPORT_TEMPLATE.as_posix()}' not in page_html):
                errors.append("verifier page lost its independent review route")
        if site is not None:
            matrix = site / "appendices/C_claim_evidence_matrix.html"
            if not matrix.is_file() or f'id="{claim}"' not in matrix.read_text():
                errors.append(f"scoped claim anchor is absent from Appendix C: {claim}")
            surfaces = [(site / "reader/quickstart.html", research.PUBLIC_REGISTRY)]
            if study["id"] in research.HOME_STUDIES:
                surfaces.append((site / "index.html", research.SITE_REGISTRY))
            for target, prefix in surfaces:
                if not target.is_file():
                    errors.append(f"rendered research surface missing: {target.relative_to(site)}")
                    continue
                html = " ".join(target.read_text().split())
                if f'href="{prefix}/{name}"' not in html or escape(study["summary"]) not in html:
                    errors.append(f"rendered research summary missing or stale: {target.relative_to(site)} for {name}")
            if study.get("paper"):
                paper = site / study["paper"]
                if not paper.is_file() or f'href="{research.PUBLIC_REGISTRY}/{name}"' not in paper.read_text():
                    errors.append(f"rendered paper lost its study link: {study['paper']}")
    return errors


def run_history_controls() -> list[str]:
    manifest = load(ROOT / research.RECORDS)
    earlier = next(row for row in manifest["runs"] if row["format"] == "transfer_pilot_v1")
    original = (ROOT / earlier["result"]).read_bytes()
    result = json.loads(original)
    for row in result["tasks"]:
        outcomes = row["outcomes"]
        if outcomes["ordinary_retrieval"]["terminal"] == "verified":
            outcomes["reusable_routines"] = copy.deepcopy(outcomes["ordinary_retrieval"])
    routine = result["totals"]["reusable_routines"]
    won = sum(row["outcomes"]["reusable_routines"]["terminal"] == "verified" for row in result["tasks"])
    routine["verified"] = won
    routine["budget_exhausted"] = len(result["tasks"]) - won
    test_result = json.dumps(result).encode()
    added = {
        **earlier, "id": "control-later-run", "result": "control-later.json",
        "result_sha256": hashlib.sha256(test_result).hexdigest(), "result_summary": "Routines verified {routines}.",
    }
    manifest["runs"].append(added)
    study = next(row for row in manifest["studies"] if row["id"] == earlier["study"])
    study["featured_run"] = added["id"]

    def read(path):
        return test_result if path.name == added["result"] else (ROOT / path).read_bytes()

    candidate = next(row for row in research.studies_from(manifest, read) if row["id"] == study["id"])
    errors = []
    if (candidate["metrics"]["routines"] <= candidate["metrics"]["retrieval"]
            or not any(row["result_sha256"] == earlier["result_sha256"] for row in candidate["runs"])):
        errors.append("run history cannot accept changed results while preserving the earlier citation")
    try:
        research.studies_from(manifest, lambda path: original + b" " if path.as_posix() == earlier["result"] else read(path))
    except ValueError as exc:
        if "pinned run bytes changed" not in str(exc):
            errors.append(f"run history rejected a mutation for the wrong reason: {exc}")
    else:
        errors.append("run history accepted changed bytes under an earlier citation")
    return errors


def narrative_projection_errors(spine: dict) -> list[str]:
    errors: list[str] = []
    projection_fields = (
        "plain_language_thesis",
        "normative_engineering_rule",
        "machine_contract",
    )
    for record in spine.get("chapters", []):
        for field in projection_fields:
            if len(str(record.get(field, "")).strip()) < (64 if field == "machine_contract" else 48):
                errors.append(f"{record.get('chapter_id')}: missing bounded narrative projection {field}")
        machine_contract = str(record.get("machine_contract", "")).lower()
        if "does not" not in machine_contract and "no " not in machine_contract:
            errors.append(f"{record.get('chapter_id')}: machine contract lacks an explicit noninheritance boundary")
    return errors


def narrative_routing_errors(
    narrative: dict,
    units: list[dict],
    canonical: list[dict],
    html_text: str,
) -> list[str]:
    """Require every specialist owner to be visible under its narrative unit."""
    errors: list[str] = []
    canonical_by_id = {row["chapter_id"]: row for row in canonical}
    unit_by_representative = {
        unit["representative_chapter_id"]: unit
        for unit in units
    }
    unit_by_chapter = {
        chapter_id: unit
        for unit in units
        for chapter_id in unit.get("chapter_ids", [])
    }
    selected = narrative.get("chapters", [])
    routed_ids: list[str] = []
    for row in selected:
        chapter_id = row.get("chapter_id")
        unit = unit_by_representative.get(chapter_id)
        if unit is None:
            errors.append(f"{chapter_id}: narrative representative has no unit")
            continue
        if row.get("unit_id") != unit.get("unit_id") or row.get("unit_label") != unit.get("label"):
            errors.append(f"{chapter_id}: narrative unit metadata does not match the crosswalk")
        expected_ids = [
            owner_id
            for owner_id in unit.get("chapter_ids", [])
            if owner_id != chapter_id
        ]
        owners = row.get("reference_owners", [])
        owner_ids = [owner.get("chapter_id") for owner in owners]
        if row.get("reference_owner_count") != len(expected_ids):
            errors.append(f"{chapter_id}: specialist-owner count does not match the crosswalk")
        if owner_ids != expected_ids:
            errors.append(f"{chapter_id}: specialist-owner routes do not match crosswalk order")
        routed_ids.extend(owner_ids)
        for owner in owners:
            owner_id = owner.get("chapter_id")
            canonical_owner = canonical_by_id.get(owner_id)
            if canonical_owner is None:
                errors.append(f"{chapter_id}: unknown specialist owner {owner_id!r}")
                continue
            expected_record = {
                "chapter_id": owner_id,
                "title": canonical_owner["title"],
                "canonical_order": canonical_owner["order"],
                "core_claim_ref": canonical_owner["core_claim_ref"],
                "distinct_responsibility": canonical_owner["core_claim"],
                "claim_label": canonical_owner["claim_label"],
                "support_state": canonical_owner["support_state"],
                "architecture_reference_path": canonical_owner["public_path"],
            }
            if owner != expected_record:
                errors.append(f"{chapter_id}: specialist owner {owner_id} is stale against canonical metadata")
            if canonical_owner["title"] not in html_text:
                errors.append(f"{chapter_id}: specialist owner {owner_id} is hidden from the narrative page")
            if escape(canonical_owner["core_claim"]) not in html_text:
                errors.append(f"{chapter_id}: specialist owner {owner_id} lacks a visible distinct responsibility")
            if f'{canonical_owner["public_path"]}?view=human' not in html_text:
                errors.append(f"{chapter_id}: specialist owner {owner_id} lacks a direct Human-view route")

    expected_routed_ids = [
        chapter_id
        for unit in units
        for chapter_id in unit.get("chapter_ids", [])
        if chapter_id != unit.get("representative_chapter_id")
    ]
    if routed_ids != expected_routed_ids:
        errors.append("narrative product does not visibly route every specialist owner exactly once")
    if len(routed_ids) != len(set(routed_ids)):
        errors.append("narrative product visibly routes a specialist owner more than once")

    omitted = narrative.get("reference_only_chapters", [])
    omitted_by_id = {row.get("chapter_id"): row for row in omitted}
    if set(omitted_by_id) != set(expected_routed_ids):
        errors.append("reference-only chapter index does not match visible specialist-owner routing")
    for chapter_id in expected_routed_ids:
        row = omitted_by_id.get(chapter_id)
        unit = unit_by_chapter.get(chapter_id)
        if row is None or unit is None:
            continue
        representative = unit.get("representative_chapter_id")
        if (
            row.get("nearest_narrative_owner") != representative
            or row.get("unit_id") != unit.get("unit_id")
            or row.get("unit_label") != unit.get("label")
        ):
            errors.append(f"{chapter_id}: reference-only unit route does not match the crosswalk")
    return errors


def reference_responsibility_errors(
    reference: dict,
    canonical: list[dict],
    html_text: str,
) -> list[str]:
    """Require the complete reference to expose canonical responsibility and support."""
    errors: list[str] = []
    rows = reference.get("chapters", [])
    if len(rows) != len(canonical):
        return ["architecture reference responsibility denominator does not match canonical chapters"]
    fields = ("chapter_id", "title", "core_claim_ref", "core_claim", "claim_label", "support_state")
    for row, expected in zip(rows, canonical):
        for field in fields:
            if row.get(field) != expected.get(field):
                errors.append(f"{expected['chapter_id']}: architecture reference has stale {field}")
        if escape(expected["core_claim"]) not in html_text:
            errors.append(f"{expected['chapter_id']}: architecture reference hides its distinct responsibility")
        if expected["support_state"] not in html_text:
            errors.append(f"{expected['chapter_id']}: architecture reference hides its support state")
    return errors


def landing_link_errors(site: Path, page: Path) -> list[str]:
    parser = LinkParser()
    parser.feed(page.read_text(encoding="utf-8"))
    errors = []
    for link in dict.fromkeys(parser.links):
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        target = (page.parent / unquote(url.path)).resolve() if url.path else page
        if target.is_dir():
            target = target / "index.html"
        if not target.is_relative_to(site) or not target.is_file():
            errors.append(f"{page.relative_to(site)}: missing internal target {link}")
        elif url.fragment and target.suffix == ".html":
            ids = re.findall(r'\sid=["\']([^"\']+)', target.read_text(encoding="utf-8"))
            if unquote(url.fragment) not in map(unescape, ids):
                errors.append(f"{page.relative_to(site)}: missing internal anchor {link}")
    return errors


def validate_rendered_site(site: Path, projection_schema: dict) -> list[str]:
    site = site.resolve()
    errors: list[str] = []
    products = site / "products"
    status_path = site / "status" / "canonical-public-status.json"
    root_path = products / "product-projections.json"
    if not status_path.is_file() or not root_path.is_file():
        return ["rendered site is missing canonical status or product-projections manifest"]
    try:
        build_products(products, status_path, check=True)
    except (ValueError, OSError, KeyError, TypeError) as error:
        errors.append(f"installed product byte/input integrity failed: {error}")
    status = load(status_path)
    root_manifest = load(root_path)
    errors.extend(validate_against_schema(root_manifest, projection_schema, "rendered product-projections.json"))
    generated = root_manifest.get("generated_from", {})
    expected_binding = {
        "canonical_status_id": status.get("status_id"),
        "source_commit": status.get("source_commit"),
        "chapter_count": status.get("counts", {}).get("chapters"),
        "source_count": status.get("counts", {}).get("sources"),
        "structure_sha256": sha256_file(STRUCTURE),
        "contract_sha256": sha256_file(CONTRACTS),
        "narrative_spine_sha256": sha256_file(SPINE),
        "narrative_unit_crosswalk_sha256": sha256_file(UNIT_CROSSWALK),
    }
    if generated != expected_binding:
        errors.append("rendered product projection is not bound to canonical status and current source digests")
    for row in root_manifest.get("products", []):
        for field in ("entry_path", "manifest_path"):
            target = products / str(row.get(field, ""))
            if not target.is_file():
                errors.append(f"rendered product projection missing {field}: {row.get(field)!r}")
            elif field == "entry_path":
                errors.extend(landing_link_errors(site, target))
    narrative_path = products / "narrative-book" / "manifest.json"
    reference_path = products / "architecture-reference" / "manifest.json"
    evidence_path = products / "evidence-registry" / "manifest.json"
    if not all(path.is_file() for path in (narrative_path, reference_path, evidence_path)):
        return errors
    narrative = load(narrative_path)
    reference = load(reference_path)
    evidence = load(evidence_path)
    graph_manifest = products / knowledge.COMPANION_DIR / "manifest.json"
    graph_home = products / knowledge.COMPANION_DIR / "index.html"
    if not graph_manifest.is_file() or not graph_home.is_file():
        errors.append("rendered evidence registry is missing the knowledge graph companion")
    else:
        graph = load(graph_manifest)
        expected = {"entry_path": "knowledge-graph/index.html", "manifest_path": "knowledge-graph/manifest.json",
                    "snapshot_id": graph.get("snapshot_id")}
        if (evidence.get("knowledge_graph") != expected or graph.get("source_commit") != status.get("source_commit")
                or graph.get("authority") != "navigation_only"):
            errors.append("knowledge graph identity or navigation authority differs from the rendered registry")
        registry = evidence_path.with_name("index.html").read_text(encoding="utf-8")
        home = (site / "index.html").read_text(encoding="utf-8")
        if 'href="knowledge-graph/index.html"' not in registry or knowledge.COMPANION_DIR + "/index.html" not in home:
            errors.append("knowledge graph is missing from the book home or Evidence Registry")
        archive_path = graph_manifest.with_name("graph.json.gz")
        if archive_path.is_file():
            with gzip.open(archive_path, "rt", encoding="utf-8") as stream:
                archive = json.load(stream)
            errors.extend(graph_route_errors(site, archive))
            claim_nodes = {n["id"] for n in archive["nodes"] if n["kind"] == "claim"}
            matrix = (site / "appendices/C_claim_evidence_matrix.html").read_text()
            for citation in load(graph_manifest.parent.parent / "claim-citations.json"):
                for key in ("parent", "chapter_claim"):
                    if "claim:" + citation[key] not in claim_nodes:
                        errors.append(f"Missing claim destination for {citation['id']}: {citation[key]}")
                if f'id="{citation["chapter_claim"]}"' not in matrix:
                    errors.append(f"Missing Appendix C anchor for {citation['id']}")
            try:
                graph_checks.check_published_packets(graph_manifest.parent, archive, graph)
            except (AssertionError, KeyError, IndexError, OSError, ValueError) as error:
                errors.append(f"Knowledge graph packet integrity failed: {error}")
    narrative_html = (products / "narrative-book" / "index.html").read_text(
        encoding="utf-8",
        errors="ignore",
    )
    current_reader = load(ROOT / "editions/reader_manuscript/current/manifest.json")
    current_projection = narrative.get("current_reader", {})
    if (
        current_projection.get("unit_count") != current_reader.get("unit_count")
        or current_projection.get("owner_route_count") != current_reader.get("owner_route_count")
        or current_projection.get("manifest_sha256") != sha256_file(ROOT / "editions/reader_manuscript/current/manifest.json")
        or narrative.get("custody_mode") != "historical_candidate_navigation"
        or 'href="../../reader/"' not in narrative_html
        or "Historical candidate navigation" not in narrative_html
    ):
        errors.append("narrative entry lost the current-reader route or historical-candidate boundary")
    reference_html = (products / "architecture-reference" / "index.html").read_text(
        encoding="utf-8",
        errors="ignore",
    )
    errors.extend(
        narrative_routing_errors(
            narrative,
            load(UNIT_CROSSWALK).get("units", []),
            canonical_chapters(load(STRUCTURE)),
            narrative_html,
        )
    )
    errors.extend(
        reference_responsibility_errors(
            reference,
            canonical_chapters(load(STRUCTURE)),
            reference_html,
        )
    )
    errors.extend(snapshot_errors(products, evidence))
    errors.extend(research_projection_errors(products, status["source_commit"], site))
    for row in narrative.get("chapters", []):
        if not (site / row.get("public_path", "")).is_file():
            errors.append(f"rendered narrative route target missing: {row.get('public_path')!r}")
    for row in reference.get("chapters", []):
        if not (site / row.get("public_path", "")).is_file():
            errors.append(f"rendered architecture route target missing: {row.get('public_path')!r}")
    for group in evidence.get("groups", []):
        for entry in group.get("entries", []):
            if entry.get("publication_mode") != "rendered_site_route":
                continue
            canonical_path = str(entry.get("canonical_path", ""))
            if not (site / canonical_path).is_file():
                errors.append(f"rendered evidence route target missing: {canonical_path!r}")
    latest_products = site / "latest" / "products"
    if (site / "latest").is_dir() and not (latest_products / "product-projections.json").is_file():
        errors.append("moving latest mirror is missing the product-projection manifest")
    return errors


def graph_route_errors(site: Path, graph: dict) -> list[str]:
    routes = defaultdict(set)
    errors = []
    urls = (row.get("url") for row in (
        *graph["nodes"], *(edge["qualifiers"] for edge in graph["edges"])
    ))
    for url in filter(None, urls):
        parts = urlsplit(url)
        path = Path(parts.path)
        if parts.scheme or parts.netloc or path.is_absolute() or ".." in path.parts:
            errors.append(f"unsafe internal knowledge graph route: {url}")
            continue
        routes[path].add(unquote(parts.fragment))
    for path, fragments in routes.items():
        page = site / path
        if not page.is_file():
            errors.append(f"missing knowledge graph destination: {path}")
            continue
        if fragments - {""}:
            ids = set(map(unescape, re.findall(r'\sid=["\']([^"\']+)', page.read_text(encoding="utf-8"))))
            errors.extend(f"missing knowledge graph anchor: {path}#{fragment}"
                          for fragment in sorted(fragments - ids - {""}))
    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, help="also validate generated product pages inside a rendered site")
    args = parser.parse_args()
    errors: list[str] = []
    graph_checks.main()
    errors.extend(run_history_controls())
    required = [STRUCTURE, CONTRACTS, SPINE, UNIT_CROSSWALK, CONTRIBUTIONS, SPINE_SCHEMA, PROJECTION_SCHEMA, DOC]
    for path in required:
        if not path.exists():
            errors.append(f"missing {path.relative_to(ROOT)}")
    if errors:
        fail(errors)
    structure = load(STRUCTURE)
    spine = load(SPINE)
    status = build_status()
    spine_schema = load(SPINE_SCHEMA)
    projection_schema = load(PROJECTION_SCHEMA)
    errors.extend(validate_against_schema(spine, spine_schema, str(SPINE.relative_to(ROOT))))
    canonical = canonical_chapters(structure)
    canonical_ids = [row["chapter_id"] for row in canonical]
    selected_ids = [row["chapter_id"] for row in spine["chapters"]]
    unit_crosswalk = load(UNIT_CROSSWALK)
    units = unit_crosswalk.get("units", [])
    if len(units) != 22 or [row.get("order") for row in units] != list(range(1, 23)):
        errors.append("narrative unit crosswalk must contain 22 ordered units")
    if [row.get("representative_chapter_id") for row in units] != selected_ids:
        errors.append("narrative unit representatives do not match the narrative spine")
    assigned_ids = [
        chapter_id
        for unit in units
        for chapter_id in unit.get("chapter_ids", [])
    ]
    if len(assigned_ids) != len(set(assigned_ids)):
        errors.append("narrative unit crosswalk assigns at least one chapter more than once")
    if set(assigned_ids) != set(canonical_ids) or len(assigned_ids) != len(canonical_ids):
        errors.append(f"narrative unit crosswalk does not assign all {len(canonical_ids)} canonical chapters exactly once")
    for unit in units:
        if unit.get("representative_chapter_id") not in unit.get("chapter_ids", []):
            errors.append(f"{unit.get('unit_id')}: representative chapter is absent from its unit")
    errors.extend(narrative_projection_errors(spine))
    if len(selected_ids) != 22:
        errors.append("narrative product must contain exactly 22 representative chapters")
    if selected_ids != [chapter_id for chapter_id in canonical_ids if chapter_id in set(selected_ids)]:
        errors.append("narrative product spine does not preserve canonical manifest order")
    if status["claim_state_distribution"]["support_states"] != {"argument": len(canonical)}:
        errors.append("product projection must preserve all chapter-core support states at argument")

    with workspace(ROOT, product_check=True) as temp:
        output = temp / "products"
        output.mkdir(parents=True)
        build_into(output, status)
        if budget(temp) > 128 * 1024 * 1024:
            raise ValueError("Product check exceeded 128 MiB")
        root_manifest = load(output / "product-projections.json")
        errors.extend(validate_against_schema(root_manifest, projection_schema, "product-projections.json"))
        if {row["id"] for row in root_manifest["products"]} != {"narrative_book", "architecture_reference", "evidence_registry"}:
            errors.append("projection manifest must contain exactly the three product IDs")
        narrative = load(output / "narrative-book" / "manifest.json")
        reference = load(output / "architecture-reference" / "manifest.json")
        evidence = load(output / "evidence-registry" / "manifest.json")
        narrative_html = (output / "narrative-book" / "index.html").read_text(
            encoding="utf-8",
            errors="ignore",
        )
        reference_html = (output / "architecture-reference" / "index.html").read_text(
            encoding="utf-8",
            errors="ignore",
        )
        errors.extend(narrative_routing_errors(narrative, units, canonical, narrative_html))
        errors.extend(reference_responsibility_errors(reference, canonical, reference_html))
        if narrative.get("selected_chapter_count") != len(selected_ids):
            errors.append("narrative projection selected count mismatch")
        if narrative.get("canonical_chapter_count") != len(canonical):
            errors.append("narrative projection canonical count mismatch")
        if len(narrative.get("reference_only_chapters", [])) != len(canonical) - len(selected_ids):
            errors.append("narrative projection does not route every omitted chapter")
        if [row["chapter_id"] for row in reference.get("chapters", [])] != canonical_ids:
            errors.append("architecture-reference projection is not the complete canonical chapter order")
        if reference.get("chapter_count") != len(canonical):
            errors.append("architecture-reference chapter count mismatch")
        errors.extend(snapshot_errors(output, evidence))
        errors.extend(research_projection_errors(output, status["source_commit"]))
        if evidence.get("chapter_count") != len(canonical) or evidence.get("source_count") != status["counts"]["sources"]:
            errors.append("evidence-registry projection does not match canonical counts")
        for relative in (
            "index.html",
            "narrative-book/index.html",
            "architecture-reference/index.html",
            "evidence-registry/index.html",
        ):
            if not (output / relative).is_file() and relative != "index.html":
                errors.append(f"missing generated product page {relative}")

        reader_output = temp / "narrative-reader"
        sources = source_snapshot("reader_release", SPINE)
        summary = generate_reader(reader_output, "reader_release", SPINE)
        if source_snapshot("reader_release", SPINE) != sources:
            raise ValueError("Reader inputs changed during the product check")
        if budget(temp) > 128 * 1024 * 1024:
            raise ValueError("Product check exceeded 128 MiB")
        if summary.get("chapters") != len(selected_ids) or summary.get("omitted_canonical_chapter_count") != len(canonical) - len(selected_ids):
            errors.append("bounded narrative reader summary count mismatch")
        if summary.get("selected_chapter_ids") != selected_ids:
            errors.append("bounded narrative reader selected ID mismatch")
        for record in spine["chapters"]:
            chapter_file = next(row["source_file"] for row in canonical if row["chapter_id"] == record["chapter_id"])
            generated = reader_output / chapter_file
            text = generated.read_text(encoding="utf-8") if generated.exists() else ""
            for phrase in (
                "Narrative orientation",
                "**Plain-language thesis.**",
                "**Engineering rule.**",
                "**Machine contract.**",
                "**Question.**",
                "**Running example.**",
                "**Strongest objection.**",
                "**Failure story.**",
                "**What would change the conclusion.**",
                record["core_claim_ref"],
                "adds no evidence and changes no support state",
            ):
                if phrase not in text:
                    errors.append(f"{record['chapter_id']}: generated orientation missing {phrase!r}")
        omitted_files = {
            row["source_file"]
            for row in canonical
            if row["chapter_id"] not in set(selected_ids)
        }
        leaked = sorted(path for path in omitted_files if (reader_output / path).exists())
        if leaked:
            errors.append(f"bounded narrative reader copied omitted chapter files: {leaked[:3]}")

        # Reject a too-wide narrative product.
        too_wide = copy.deepcopy(spine)
        extra_id = next(chapter_id for chapter_id in canonical_ids if chapter_id not in set(selected_ids))
        extra = copy.deepcopy(too_wide["chapters"][-1])
        extra["order"] = 23
        extra["chapter_id"] = extra_id
        extra["core_claim_ref"] = f"{extra_id}.core"
        too_wide["chapters"].append(extra)
        too_wide_path = temp / "too-wide.json"
        write_json(too_wide_path, too_wide)
        try:
            load_narrative_spine(too_wide_path)
        except ValueError:
            pass
        else:
            errors.append("negative control failed: 23-unit narrative spine was accepted")

        # Reject a missing editorial field.
        missing_field = copy.deepcopy(spine)
        del missing_field["chapters"][0]["machine_contract"]
        if not validate_against_schema(missing_field, spine_schema, "negative.missing_field"):
            errors.append("negative control failed: missing machine contract was accepted")

        # Reject a substantial-looking machine contract that omits the
        # noninheritance boundary.
        unbounded_contract = copy.deepcopy(spine)
        unbounded_contract["chapters"][0]["machine_contract"] = (
            "The transition record binds source identity, target identity, authority, "
            "obligations, evidence, residuals, consumers, expiry, and recovery state."
        )
        if not narrative_projection_errors(unbounded_contract):
            errors.append("negative control failed: machine contract without noninheritance was accepted")

        # Reject selection order that disagrees with the canonical manifest.
        wrong_order = copy.deepcopy(spine)
        wrong_order["chapters"][0], wrong_order["chapters"][1] = wrong_order["chapters"][1], wrong_order["chapters"][0]
        wrong_order["chapters"][0]["order"] = 1
        wrong_order["chapters"][1]["order"] = 2
        try:
            filter_structure_for_narrative_spine(structure, wrong_order)
        except ValueError:
            pass
        else:
            errors.append("negative control failed: out-of-order narrative spine was accepted")

        # Reject a changed evidence snapshot against its content digest.
        snapshot = next(
            output / "evidence-registry" / entry["projection_path"]
            for group in evidence["groups"]
            for entry in group["entries"]
            if entry["publication_mode"] == "content_addressed_snapshot"
        )
        snapshot.write_bytes(snapshot.read_bytes() + b"\nmutation")
        if not snapshot_errors(output, evidence):
            errors.append("negative control failed: changed evidence snapshot was accepted")

        # Reject a specialist owner that exists in the crosswalk but is hidden
        # from the narrative unit's visible route.
        hidden_owner = copy.deepcopy(narrative)
        unit_with_specialists = next(
            row for row in hidden_owner["chapters"]
            if row.get("reference_owners")
        )
        unit_with_specialists["reference_owners"].pop()
        unit_with_specialists["reference_owner_count"] -= 1
        if not narrative_routing_errors(hidden_owner, units, canonical, narrative_html):
            errors.append("negative control failed: hidden specialist owner was accepted")

        # Reject a responsibility summary that drifts from its canonical
        # chapter owner even when the link and claim identity remain present.
        stale_responsibility = copy.deepcopy(narrative)
        stale_responsibility["chapters"][2]["reference_owners"][0]["distinct_responsibility"] = (
            "A generic chapter responsibility that no longer matches the canonical owner."
        )
        if not narrative_routing_errors(stale_responsibility, units, canonical, narrative_html):
            errors.append("negative control failed: stale specialist responsibility was accepted")

        # Reject support inflation in a reader-facing specialist route.
        inflated_support = copy.deepcopy(narrative)
        inflated_support["chapters"][2]["reference_owners"][0]["support_state"] = "empirical-test-backed"
        if not narrative_routing_errors(inflated_support, units, canonical, narrative_html):
            errors.append("negative control failed: inflated specialist support state was accepted")

    doc = DOC.read_text(encoding="utf-8", errors="ignore")
    for phrase in (
        f"{len(selected_ids)}-unit",
        f"{len(canonical)}-chapter",
        "content-addressed",
        "not a reviewed reader release",
    ):
        if phrase not in doc:
            errors.append(f"{DOC.relative_to(ROOT)} missing {phrase!r}")
    if args.site is not None:
        site = args.site if args.site.is_absolute() else ROOT / args.site
        errors.extend(validate_rendered_site(site, projection_schema))
    fail(errors)
    print(
        f"Product-projection validation passed: {len(selected_ids)} narrative chapters, "
        f"{len(selected_ids) * 3} explicit unit projections, "
        f"{len(canonical) - len(selected_ids)} reference-routed omissions, "
        f"{len(canonical) - len(selected_ids)} visible specialist-owner routes, "
        f"{len(canonical)} reference chapters, {evidence['entry_count']} evidence routes, "
        "and research-history mutation controls."
    )


def fail(errors: list[str]) -> None:
    if not errors:
        return
    print("Product-projection validation failed:")
    for error in errors:
        print(f" - {error}")
    raise SystemExit(1)


if __name__ == "__main__":
    main()
