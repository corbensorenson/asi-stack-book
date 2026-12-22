"""Chapter ownership, reviewed passages and formal targets are separate claims."""

import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_chapter_substance_contract as substance
import validate_chapter_substance_contract as check
from projection_files import install_manifest


class ChapterReferenceScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.current = substance.build()
        cls.rows = cls.current["chapter_records"]
        cls.proofs = substance.load(substance.ROOT / "proofs/proof_manifest.json")["records"]
        cls.chapters = substance.manifest_chapters()

    def test_controls_reject_without_rebuilding_for_each_mutation(self):
        with patch.object(check, "build", return_value=self.current) as generate, \
                contextlib.redirect_stdout(io.StringIO()) as summary:
            check.validate_current()
        generate.assert_called_once_with()
        self.assertIn("14/14 rejecting mutations", summary.getvalue())

    def test_invalid_contract_never_reaches_installation(self):
        from argparse import Namespace
        candidate = copy.deepcopy(self.current)
        candidate["summary"]["atom_count_is_acceptance_target"] = True
        with patch.object(substance, "build", return_value=candidate), \
                patch.object(substance, "install_manifest", side_effect=AssertionError), \
                contextlib.redirect_stdout(io.StringIO()), self.assertRaisesRegex(ValueError, "invalid chapter contract"):
            substance.synchronize(Namespace(check=False))

    def test_counts_separate_claim_records_from_targets(self):
        report = substance.reference_report(self.current, self.proofs, self.chapters)
        self.assertIn("64 in the main registry, 25 supplemental only, 0 with proof targets only", report)
        owners = [r for r in self.rows if r["atom_refs"][0]["source_path"] == substance.chapter_challenges.PATH]
        self.assertEqual(5, len(owners))
        self.assertEqual(14, sum(p["chapter_id"] in {r["chapter_id"] for r in owners}
                                 for p in self.proofs if p["status"] == "planned"))

    def test_reject_unrelated_source_missing_locator_stale_chapter_and_changed_plan(self):
        module = substance.chapter_challenges
        packet = substance.load(substance.ROOT / module.PATH)
        for change in ("source", "locator", "chapter", "target", "status"):
            candidate = copy.deepcopy(packet)
            row = candidate["atoms"][0]
            if change == "source":
                row["source"]["id"] = "ext_chinchilla_compute_optimal_2022"
                row["dependencies"] = [row["source"]["id"]]
            elif change == "locator":
                row["source"]["locator"] = ""
            elif change == "chapter":
                row["chapter_sha256"] = "0" * 64
            elif change == "status":
                row["proof_limits"][0]["status"] = "implemented"
            else:
                row["proof_limits"][0]["target_sha256"] = "0" * 64
            with self.subTest(change=change), self.assertRaises(ValueError):
                module.validate(candidate, self.chapters, self.proofs)

    def test_mixed_foreign_duplicate_and_changed_target_rejected(self):
        # Keep a real proof-only example for the historical fallback contract.
        owner = next(r for r in self.rows if r["atom_refs"][0]["source_path"] == substance.chapter_challenges.PATH)
        owner = dict(owner, atom_refs=[dict(atom_id=p["tag"], source_path="proofs/proof_manifest.json")
                                       for p in self.proofs if p["chapter_id"] == owner["chapter_id"]])
        self.assertIn("1 with proof targets only", substance.reference_report(
            {"chapter_records": [owner]}, self.proofs, self.chapters))
        for change in ("mixed", "foreign", "duplicate", "status"):
            candidate = copy.deepcopy(owner)
            refs = candidate["atom_refs"]
            proofs = copy.deepcopy(self.proofs)
            if change == "mixed":
                refs.append(self.rows[0]["atom_refs"][0])
            elif change == "foreign":
                refs[0]["atom_id"] = self.proofs[0]["tag"]
            elif change == "duplicate":
                refs[0]["atom_id"] = refs[1]["atom_id"]
            else:
                next(p for p in proofs if p["tag"] == refs[0]["atom_id"])["status"] = "implemented"
            with self.subTest(change=change), self.assertRaises(ValueError):
                substance.reference_report({"chapter_records": [candidate]}, proofs, self.chapters)

    def test_each_role_is_located_in_its_own_passage(self):
        checked = set()
        for row in self.rows:
            for concept in row["concept_contracts"]:
                key = concept["concept_id"]
                if key not in substance.REVIEWED_PASSAGES:
                    continue
                self.assertNotIn(key, checked)
                checked.add(key)
                text = substance.canonical_chapter_text(substance.ROOT / row["path"])
                section = substance.concept_passage(text, concept)
                self.assertGreaterEqual(len(section.split()), 150)
                pairs = substance.role_locators(concept)
                self.assertEqual(4, len({label for label, _ in pairs}))
                self.assertEqual(concept["observed_elements"], [label for label, phrase in pairs if phrase in section])
                for label, phrase in pairs:
                    with self.subTest(concept=key, role=label):
                        damaged = section.replace(phrase, "")
                        self.assertEqual(3, sum(s in damaged for _, s in pairs))
                if key == "retention-forgetting-deletion":
                    broken = text.replace("### What survives a reset?", "### Unrelated\n\n### What survives a reset?")
                    self.assertEqual("", substance.concept_passage(broken, concept))
        self.assertEqual(checked, set(substance.REVIEWED_PASSAGES))

    def test_matching_words_alone_cannot_renew_a_review(self):
        row = copy.deepcopy(next(r for r in self.rows if r["concept_contracts"]))
        specs = substance.CONCEPT_SPECS[row["chapter_id"]]
        self.assertEqual([], check.concept_errors(row, specs))
        row["sha256"] = "0" * 64
        self.assertTrue(any("digest" in e for e in check.concept_errors(row, specs)))
        row["concept_contracts"][0]["heading"] = specs[1]["heading"]
        self.assertTrue(any("section" in e for e in check.concept_errors(row, specs)))

    def test_changed_sources_cannot_install_a_unicode_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve() / "contract.json"
            path.write_bytes(b"prior")
            value = {"title": "Régime"}
            with self.assertRaises(ValueError):
                install_manifest(path, b"prior", value, lambda: {"title": "drift"}, ensure_ascii=False)
            self.assertEqual(b"prior", path.read_bytes())
            install_manifest(path, b"prior", value, lambda: value, ensure_ascii=False)
            expected = (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()
            self.assertEqual(path.read_bytes(), expected)
            with patch("projection_files.os.replace", side_effect=AssertionError("unexpected replacement")):
                install_manifest(path, expected, value, lambda: value, ensure_ascii=False)


class RetainedReviewTests(unittest.TestCase):
    def setUp(self):
        import build_post_activation_six_chapter_claim_atom_addendum as packet
        self.packet = packet
        self.original = packet.OUT.read_bytes()
        self.data = json.loads(self.original)

    def test_no_invocation_reissues_a_stale_or_missing_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "review.json"
            proposed = copy.deepcopy(self.data)
            proposed["chapter_reviews"][0]["chapter_sha256"] = "1" * 64
            for args in ([], ["--check"]):
                with patch.object(self.packet, "OUT", path), patch.object(sys, "argv", ["compare", *args]), patch.object(
                        self.packet, "build", return_value=proposed):
                    with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                        self.packet.main()
                    self.assertFalse(path.exists())
                    path.write_bytes(self.original)
                    before = path.stat().st_mtime_ns
                    with self.assertRaisesRegex(SystemExit, "Preserve the original"):
                        self.packet.main()
                    self.assertEqual((self.original, before), (path.read_bytes(), path.stat().st_mtime_ns))
                    path.unlink()

    def test_replay_rejects_substituted_packet_or_chapter(self):
        with patch("retained_chapter_reviews.historical_bytes", return_value=b"unrelated"):
            with self.assertRaisesRegex(ValueError, "packet differs"):
                self.packet.compare_retained(self.original, self.data)
        with patch("retained_chapter_reviews.historical_bytes", side_effect=[self.original, b"unrelated"]):
            with self.assertRaisesRegex(ValueError, "review digest"):
                self.packet.compare_retained(self.original, self.data)

    def test_claim_change_and_text_change_are_independent(self):
        historical = b"retained chapter"
        data = copy.deepcopy(self.data)
        for row in data["chapter_reviews"]:
            row["chapter_sha256"] = hashlib.sha256(historical).hexdigest()
        packet = json.dumps(data).encode()
        with patch.object(self.packet, "PACKET_DIGEST", hashlib.sha256(packet).hexdigest()), patch(
                "retained_chapter_reviews.historical_bytes", side_effect=lambda _, path: packet if path.endswith(".json") else historical):
            self.assertTrue(self.packet.compare_retained(packet, data)["current_projection_matches"])
            changed = copy.deepcopy(data)
            changed["chapter_reviews"][0]["chapter_sha256"] = "1" * 64
            report = self.packet.compare_retained(packet, changed)
            self.assertEqual(1, sum(not row["text_matches"] for row in report["chapter_comparisons"]))
            self.assertTrue(report["claims_match"])
            self.assertFalse(report["current_projection_matches"])
            self.assertTrue(report["review_fields_match_except_digest"])
            changed["atoms"][0]["claim"] = "changed"
            report = self.packet.compare_retained(packet, changed)
            self.assertFalse(report["claims_match"])
            self.assertEqual([{"id": data["atoms"][0]["id"], "changed_fields": ["claim"]}], report["changed_claims"])
            changed["chapter_reviews"][0]["atom_ids"].pop()
            self.assertFalse(self.packet.compare_retained(packet, changed)["review_fields_match_except_digest"])

    def test_round22_claim_drift_is_reported_without_renewing_the_receipt(self):
        import build_round22_concept_linked_claim_atom_addendum as packet

        old = json.loads(packet.OUTPUT.read_bytes())
        chapter = b"historical text"
        for row in old["chapter_reviews"]:
            row["chapter_sha256"] = hashlib.sha256(chapter).hexdigest()
        retained = json.dumps(old).encode()
        candidate = copy.deepcopy(old)
        atom = candidate["atoms"][0]
        self.assertIn("source_grounding", atom)
        atom["source_grounding"] = "a new explanation"

        def from_git(commit, name):
            self.assertEqual(packet.PACKET_COMMIT, commit)
            return retained if name == "packet.json" else chapter

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "packet.json"
            path.write_bytes(retained)
            before = path.stat().st_mtime_ns
            with (
                patch.object(packet, "OUTPUT", path),
                patch.object(packet, "ROOT", path.parent),
                patch.object(packet, "build", return_value=candidate),
                patch.object(packet, "PACKET_DIGEST", hashlib.sha256(retained).hexdigest()),
                patch("retained_chapter_reviews.historical_bytes", side_effect=from_git),
            ):
                for args in ([], ["--check"], ["--compare-retained"]):
                    out = io.StringIO()
                    with patch.object(sys, "argv", ["compare", *args]), contextlib.redirect_stdout(out):
                        with self.assertRaisesRegex(SystemExit, "Preserve"):
                            packet.main()
                    self.assertEqual((retained, before), (path.read_bytes(), path.stat().st_mtime_ns))
                    if args == ["--compare-retained"]:
                        report = json.loads(out.getvalue())
                        self.assertEqual(report["changed_claims"], [
                            {"id": atom["id"], "changed_fields": ["source_grounding"]}])
                        self.assertTrue(all(row["text_matches"] for row in report["chapter_comparisons"]))

    def test_missing_history_cannot_substitute_the_current_chapter(self):
        with patch("retained_chapter_reviews.historical_bytes", side_effect=ValueError("historical input unavailable")):
            with self.assertRaisesRegex(ValueError, "historical input unavailable"):
                self.packet.compare_retained(self.original, self.data)


class EditorialComparisonTests(unittest.TestCase):
    """Retained attribution, exact current readings and live drift are independent."""

    def test_all_reviewed_sections_reproduce_the_recorded_differences(self):
        import build_post_activation_six_chapter_claim_atom_addendum as six
        import build_round22_concept_linked_claim_atom_addendum as later
        import chapter_review_comparison as review

        owners = review.editorial_review()["chapters"]
        covered = set()
        for path, commit, count in ((six.OUT, six.PACKET_COMMIT, 8), (later.OUTPUT, later.PACKET_COMMIT, 27)):
            packet = json.loads(path.read_bytes())
            changed_count = 0
            for row in packet["chapter_reviews"]:
                owner = row["chapter_id"]
                covered.add(owner)
                version = review.WORLD_VERSION if owner == review.WORLD else commit
                name = f"chapters/{owner}.qmd"
                old = review.canonicalize_chapter_source(review.historical_bytes(version, name).decode())
                current = substance.canonical_chapter_text(review.ROOT / name)
                claims = [a for a in packet["atoms"] if a["chapter_id"] == owner]
                self.assertEqual(len(claims), owners[owner]["sections_compared"])
                changed = []
                for claim in claims:
                    heading = claim.get("heading") or claim["chapter_anchor"].lstrip("# ")
                    before, after = (substance.heading_section(text, heading).split() for text in (old, current))
                    self.assertTrue(before and after, (owner, heading))
                    if before != after:
                        changed.append(claim.get("concept_id") or claim["role"])
                self.assertEqual(changed, owners[owner]["changed_sections"], owner)
                changed_count += len(changed)
            self.assertEqual(count, changed_count)
        self.assertEqual(covered, set(owners))

    def test_no_implicit_renewal_for_changed_review_or_text(self):
        import build_post_activation_six_chapter_claim_atom_addendum as six
        import chapter_review_comparison as review

        def verify(candidate):
            review.verify_claims(six.OUT, candidate, packet_commit=six.PACKET_COMMIT,
                                 packet_digest=six.PACKET_DIGEST)

        candidate = six.build()
        verify(candidate)
        with patch.object(review, "canonical_chapter_sha256", return_value="0" * 64):
            with self.assertRaisesRegex(ValueError, "changed since"):
                verify(candidate)
        candidate["chapter_reviews"][0]["receipt_id"] += "-renewed"
        with self.assertRaisesRegex(ValueError, "Unreviewed"):
            verify(candidate)
        with tempfile.TemporaryDirectory() as tmp:
            changed = Path(tmp) / "edited.json"
            changed.write_bytes(review.REVIEW.read_bytes().replace(b"Codex", b"author"))
            with patch.object(review, "REVIEW", changed), self.assertRaisesRegex(ValueError, "comparison changed"):
                review.editorial_review()

    def test_field_decisions_are_specific_to_the_approved_text(self):
        import build_round22_concept_linked_claim_atom_addendum as later
        import chapter_review_comparison as review

        def verify(candidate):
            review.verify_claims(later.OUTPUT, candidate, packet_commit=later.PACKET_COMMIT,
                                 packet_digest=later.PACKET_DIGEST, round22=True)

        candidate = later.build()
        verify(candidate)
        for item in review.editorial_review()["field_reviews"]:
            changed = copy.deepcopy(candidate)
            row = next(a for a in changed["atoms"] if a["id"] == item["id"])
            row[item["field"]] += " Broader conclusion."
            with self.subTest(field=item["id"]), self.assertRaisesRegex(ValueError, "changed again"):
                verify(changed)
        candidate["atoms"][0]["falsifier"] += " Changed."
        with self.assertRaisesRegex(ValueError, "identities or fields"):
            verify(candidate)

    def test_maturity_replay_preserves_both_files_and_rejects_new_substitutions(self):
        import build_p7_2_t1d_six_chapter_maturity as maturity
        import chapter_review_comparison as review

        def snapshot():
            return [(path.read_bytes(), path.stat().st_mtime_ns) for path in (maturity.OUT, maturity.REPORT)]

        before = snapshot()
        with contextlib.redirect_stdout(io.StringIO()):
            maturity.main()
        self.assertEqual(before, snapshot())
        for group, field in (("chapter_records", "chapter_specificity_evidence"),
                             ("accepted_existing_owner_repairs", "anchor")):
            candidate = maturity.build()
            candidate[group][-1][field] = "different passage"
            with self.subTest(group=group), self.assertRaisesRegex(ValueError, "Unreviewed"):
                review.verify_maturity(maturity.OUT, maturity.REPORT, candidate)
