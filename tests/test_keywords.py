import csv
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "dtc-seo-keywords" / "scripts" / "analyze_gsc_csv.py"
SAMPLE_CSV = ROOT / "examples" / "sample-gsc-export.csv"
SKILL_PATH = ROOT / "skills" / "dtc-seo-keywords" / "SKILL.md"
REFERENCE_PATH = (
    ROOT / "skills" / "dtc-seo-keywords" / "references" / "dtc-keyword-playbooks.md"
)
SPEC = importlib.util.spec_from_file_location("analyze_gsc_csv", SCRIPT)
ANALYZER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ANALYZER)

BUSINESS_INTENTS = {
    "transactional_purchase",
    "commercial_investigation",
    "comparison_evaluation",
}


class KeywordGscAnalyzerTests(unittest.TestCase):
    def analyze(self, csv_path=SAMPLE_CSV, *args):
        completed = subprocess.run(
            ["python3", str(SCRIPT), str(csv_path), "--pretty", *args],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        return json.loads(completed.stdout)

    def analyze_rows(self, fieldnames, rows, *args):
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "gsc.csv"
            with csv_path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            return self.analyze(csv_path, *args)

    def test_sample_quick_wins_prioritize_business_intent_without_click_estimates(self):
        result = self.analyze()
        quick_wins = result["quick_wins_pos_3_to_12"]

        self.assertIn(quick_wins[0]["intent_bucket"], BUSINESS_INTENTS)
        self.assertNotEqual(quick_wins[0]["query"], "what is kiln dried hardwood")
        for row in quick_wins:
            self.assertNotIn("estimated_click_upside", row)

    def test_exact_query_multi_page_rows_are_coexistence_candidates(self):
        result = self.analyze()

        self.assertIn("exact_query_coexistence_candidates", result)
        self.assertNotIn("exact_query_cannibalization", result)
        candidates = result["exact_query_coexistence_candidates"]
        self.assertTrue(candidates)
        for candidate in candidates:
            self.assertEqual(candidate["status"], "coexistence_observed")
            self.assertEqual(
                candidate["recommended_action"], "no_action_until_validated"
            )
            self.assertTrue({
                "read_both_content",
                "check_canonicals",
                "segment_by_date_country_device",
            }.issubset(candidate["required_checks"]))
            self.assertIn("coexisting_pages", candidate)
            self.assertNotIn("competing_pages", candidate)

    def test_classify_query_intent_emits_hypothesis_and_basis_not_boolean(self):
        definition = ANALYZER.classify_query_intent("what is kiln dried hardwood")
        commercial = ANALYZER.classify_query_intent("best leather sofa for cats")
        generic = ANALYZER.classify_query_intent("sofa doorway clearance")

        for classification in (definition, commercial, generic):
            self.assertIn("ai_click_resistance_hypothesis", classification)
            self.assertIn("ai_resistance_basis", classification)
            self.assertNotIn("ai_resistant_visit_likely", classification)
            self.assertIsInstance(classification["ai_click_resistance_hypothesis"], str)
            self.assertIsInstance(classification["ai_resistance_basis"], str)
            self.assertTrue(classification["ai_resistance_basis"])

        self.assertEqual(definition["ai_click_resistance_hypothesis"], "low")
        self.assertEqual(commercial["ai_click_resistance_hypothesis"], "high")
        self.assertEqual(generic["ai_click_resistance_hypothesis"], "unknown")

    def test_page_level_aggregate_uses_ai_hypothesis_fields(self):
        result = self.analyze_rows(
            ["page", "clicks", "impressions", "ctr", "position"],
            [{
                "page": "https://example.com/collections/sofas",
                "clicks": 20, "impressions": 1000,
                "ctr": "2.0%", "position": 5.4,
            }],
        )
        row = result["quick_wins_pos_3_to_12"][0]

        self.assertEqual(row["intent_bucket"], "page_level_aggregate")
        self.assertIn("ai_click_resistance_hypothesis", row)
        self.assertEqual(row["ai_click_resistance_hypothesis"], "unknown")
        self.assertEqual(row["ai_resistance_basis"], "query_text_unavailable")
        self.assertNotIn("ai_resistant_visit_likely", row)

    def test_business_priority_has_four_evidence_aware_levels(self):
        sample = self.analyze()
        by_query = {
            row["query"]: row for row in sample["quick_wins_pos_3_to_12"]
        }
        self.assertEqual(
            by_query["modular leather sofa for small apartment"]["business_priority"],
            "high",
        )
        self.assertEqual(
            by_query["apartment sofa doorway clearance calculator"]["business_priority"],
            "medium",
        )
        self.assertEqual(
            by_query["what is kiln dried hardwood"]["business_priority"],
            "deprioritized",
        )

        page_level = self.analyze_rows(
            ["page", "clicks", "impressions", "ctr", "position"],
            [{
                "page": "https://example.com/collections/sofas",
                "clicks": 20, "impressions": 1000,
                "ctr": "2.0%", "position": 5.4,
            }],
        )
        self.assertEqual(
            page_level["quick_wins_pos_3_to_12"][0]["business_priority"],
            "low",
        )

    def test_external_ctr_reference_is_explicitly_indicative(self):
        result = self.analyze_rows(
            ["query", "page", "clicks", "impressions", "ctr", "position"],
            [{
                "query": "modular leather sofa",
                "page": "https://example.com/collections/leather-sofas",
                "clicks": 20,
                "impressions": 1000,
                "ctr": "2.0%",
                "position": 5.4,
            }],
        )
        row = result["quick_wins_pos_3_to_12"][0]
        self.assertIn("ctr_reference", row)
        reference = row["ctr_reference"]

        self.assertEqual(reference["type"], "external_indicative")
        self.assertIsInstance(reference["value"], float)
        self.assertEqual(reference["sample_rows"], 0)
        self.assertEqual(reference["impressions"], 0)
        self.assertIsInstance(row["ctr_below_reference"], bool)
        self.assertNotIn("benchmark_ctr", row)

    def test_internal_ctr_reference_is_impression_weighted_and_segmented(self):
        fields = [
            "query", "page", "clicks", "impressions", "ctr", "position",
            "device", "country",
        ]
        rows = [
            {
                "query": "leather sofa for small apartment",
                "page": "https://example.com/collections/apartment-leather-sofas",
                "clicks": 10, "impressions": 1000, "ctr": "1.0%",
                "position": 5.2, "device": "desktop", "country": "us",
            },
            {
                "query": "pet friendly sectional sofa",
                "page": "https://example.com/collections/pet-friendly-sofas",
                "clicks": 40, "impressions": 2000, "ctr": "2.0%",
                "position": 4.9, "device": "desktop", "country": "us",
            },
            {
                "query": "best solid walnut dining table seats 6",
                "page": "https://example.com/collections/walnut-tables",
                "clicks": 30, "impressions": 1000, "ctr": "3.0%",
                "position": 5.5, "device": "desktop", "country": "us",
            },
            {
                "query": "modular leather sofa",
                "page": "https://example.com/collections/mobile-sofas",
                "clicks": 100, "impressions": 1000, "ctr": "10.0%",
                "position": 5.1, "device": "mobile", "country": "us",
            },
            {
                "query": "small space leather sofa",
                "page": "https://example.com/collections/ca-sofas",
                "clicks": 100, "impressions": 1000, "ctr": "10.0%",
                "position": 5.1, "device": "desktop", "country": "ca",
            },
            {
                "query": "what is kiln dried hardwood",
                "page": "https://example.com/blogs/kiln-dried-hardwood",
                "clicks": 100, "impressions": 1000, "ctr": "10.0%",
                "position": 5.1, "device": "desktop", "country": "us",
            },
        ]
        result = self.analyze_rows(fields, rows)
        row = next(
            item for item in result["quick_wins_pos_3_to_12"]
            if item["query"] == "leather sofa for small apartment"
        )
        reference = row["ctr_reference"]

        self.assertEqual(reference["type"], "internal_segmented")
        self.assertEqual(reference["value"], 0.0233)
        self.assertEqual(reference["sample_rows"], 2)
        self.assertEqual(reference["impressions"], 3000)
        self.assertEqual(reference["segment"], {
            "position_band": "3_to_5",
            "intent_bucket": "commercial_investigation",
            "device": "desktop",
            "country": "us",
        })
        self.assertTrue(row["ctr_below_reference"])

    def test_brand_queries_are_excluded_from_internal_ctr_reference_pool(self):
        fields = ["query", "page", "clicks", "impressions", "ctr", "position"]
        rows = [
            {
                "query": "leather sofa for small apartment",
                "page": "https://example.com/collections/apartment-sofas",
                "clicks": 10, "impressions": 1000, "ctr": "1.0%", "position": 5.2,
            },
            {
                "query": "pet friendly sectional sofa",
                "page": "https://example.com/collections/pet-sofas",
                "clicks": 20, "impressions": 1000, "ctr": "2.0%", "position": 5.1,
            },
            {
                "query": "DemoHome leather sofa",
                "page": "https://example.com/collections/brand-sofas",
                "clicks": 1000, "impressions": 1000, "ctr": "100.0%", "position": 5.0,
            },
        ]
        result = self.analyze_rows(fields, rows, "--brand", "DemoHome")
        quick_wins = result["quick_wins_pos_3_to_12"]
        self.assertNotIn("DemoHome leather sofa", {row["query"] for row in quick_wins})
        target = next(
            row for row in quick_wins
            if row["query"] == "leather sofa for small apartment"
        )

        self.assertEqual(target["ctr_reference"]["type"], "internal_segmented")
        self.assertEqual(target["ctr_reference"]["value"], 0.02)
        self.assertEqual(target["ctr_reference"]["sample_rows"], 1)
        self.assertEqual(target["ctr_reference"]["impressions"], 1000)

    def test_ctr_below_reference_outranks_impressions_within_business_priority(self):
        fields = ["query", "page", "clicks", "impressions", "ctr", "position"]
        rows = [
            {
                "query": "leather sofa for small apartment",
                "page": "https://example.com/collections/apartment-sofas",
                "clicks": 10, "impressions": 1000, "ctr": "1.0%", "position": 5.2,
            },
            {
                "query": "pet friendly sectional sofa",
                "page": "https://example.com/collections/pet-sofas",
                "clicks": 180, "impressions": 2000, "ctr": "9.0%", "position": 5.1,
            },
            {
                "query": "best fabric sofa",
                "page": "https://example.com/collections/fabric-sofas",
                "clicks": 100, "impressions": 1000, "ctr": "10.0%", "position": 5.0,
            },
        ]
        result = self.analyze_rows(fields, rows)

        self.assertEqual(
            result["quick_wins_pos_3_to_12"][0]["query"],
            "leather sofa for small apartment",
        )

    def test_ctr_below_reference_false_outranks_null_regardless_of_impressions(self):
        fields = ["query", "page", "clicks", "impressions", "ctr", "position"]
        rows = [
            {
                "query": "buy leather sofa",
                "page": "https://example.com/collections/leather-sofas",
                "clicks": 100, "impressions": 1000, "ctr": "10.0%", "position": 5.0,
            },
            {
                "query": "buy dining table",
                "page": "https://example.com/collections/dining-tables",
                "clicks": 10, "impressions": 1000, "ctr": "1.0%", "position": 5.1,
            },
            {
                "query": "buy fabric sofa",
                "page": "https://example.com/collections/fabric-sofas",
                "clicks": 90, "impressions": 9000, "ctr": "1.0%", "position": 6.8,
            },
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "gsc.csv"
            with csv_path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            stdout = io.StringIO()
            with patch.object(ANALYZER, "CTR_BENCHMARK", {}), patch(
                "sys.argv", [str(SCRIPT), str(csv_path)]
            ), redirect_stdout(stdout):
                ANALYZER.main()
        result = json.loads(stdout.getvalue())
        quick_wins = result["quick_wins_pos_3_to_12"]
        by_query = {row["query"]: row for row in quick_wins}

        self.assertIs(by_query["buy leather sofa"]["ctr_below_reference"], False)
        self.assertIsNone(by_query["buy fabric sofa"]["ctr_below_reference"])
        self.assertLess(
            quick_wins.index(by_query["buy leather sofa"]),
            quick_wins.index(by_query["buy fabric sofa"]),
        )

    def test_ctr_below_reference_tie_uses_impressions_not_gap_size(self):
        fields = ["query", "page", "clicks", "impressions", "ctr", "position"]
        rows = [
            {
                "query": "buy leather sofa",
                "page": "https://example.com/collections/leather-sofas",
                "clicks": 10, "impressions": 1000, "ctr": "1.0%", "position": 5.2,
            },
            {
                "query": "buy dining table",
                "page": "https://example.com/collections/dining-tables",
                "clicks": 40, "impressions": 2000, "ctr": "2.0%", "position": 5.1,
            },
            {
                "query": "buy fabric sofa",
                "page": "https://example.com/collections/fabric-sofas",
                "clicks": 100, "impressions": 1000, "ctr": "10.0%", "position": 5.0,
            },
        ]
        result = self.analyze_rows(fields, rows)
        quick_wins = result["quick_wins_pos_3_to_12"]
        by_query = {row["query"]: row for row in quick_wins}

        self.assertTrue(by_query["buy leather sofa"]["ctr_below_reference"])
        self.assertTrue(by_query["buy dining table"]["ctr_below_reference"])
        self.assertEqual(quick_wins[0]["query"], "buy dining table")

    def test_missing_ctr_reference_is_unavailable_and_below_reference_is_null(self):
        result = self.analyze_rows(
            ["query", "page", "clicks", "impressions", "ctr", "position"],
            [{
                "query": "solid oak bed frame king",
                "page": "https://example.com/collections/oak-beds",
                "clicks": 8,
                "impressions": 500,
                "ctr": "1.6%",
                "position": 14.3,
            }],
        )
        row = result["striking_distance_pos_13_to_20"][0]

        self.assertEqual(row["ctr_reference"], {
            "type": "unavailable",
            "value": None,
            "sample_rows": 0,
            "impressions": 0,
        })
        self.assertIsNone(row["ctr_below_reference"])

    def test_frontmatter_routes_serp_clustering_and_coexistence_candidates(self):
        frontmatter = SKILL_PATH.read_text(encoding="utf-8").split("---", 2)[1]
        for token in ("SERP overlap", "clustering", "coexistence candidates"):
            with self.subTest(token=token):
                self.assertTrue(
                    token in frontmatter,
                    f"{token} missing from frontmatter description",
                )

    def test_skill_and_reference_document_serp_cluster_url_predecisions(self):
        required = (
            "SERP overlap",
            "hypothesis_no_serp",
            "Upgrade Existing",
            "Create",
            "Merge Candidate",
            "Section Only",
            "Reject",
            "Blocked",
            "evidence_status",
            "sufficient",
            "insufficient",
            "blocked",
        )
        for document in (SKILL_PATH, REFERENCE_PATH):
            text = document.read_text(encoding="utf-8")
            for token in required:
                with self.subTest(document=document.name, token=token):
                    self.assertTrue(
                        token in text,
                        f"{token} missing from {document.name}",
                    )

    def test_skill_and_reference_document_coexistence_states_and_human_gates(self):
        required = (
            "exact_query_coexistence_candidates",
            "coexistence_observed",
            "conflict_probable",
            "conflict_confirmed",
            "no_action",
            "insufficient_data",
            "read_both_content",
            "check_canonicals",
            "segment_by_date_country_device",
            "no_action_until_validated",
            "human approval",
            "rollback",
        )
        for document in (SKILL_PATH, REFERENCE_PATH):
            text = document.read_text(encoding="utf-8")
            for token in required:
                with self.subTest(document=document.name, token=token):
                    self.assertTrue(
                        token in text,
                        f"{token} missing from {document.name}",
                    )
        self.assertNotIn(
            "exact_query_cannibalization",
            SKILL_PATH.read_text(encoding="utf-8"),
        )

    def test_reference_quick_win_card_uses_structured_ctr_evidence(self):
        text = REFERENCE_PATH.read_text(encoding="utf-8")
        for token in (
            "ctr_reference",
            "internal_segmented",
            "external_indicative",
            "unavailable",
            "sample_rows",
            "impressions",
            "ctr_below_reference",
        ):
            with self.subTest(token=token):
                self.assertTrue(token in text, f"{token} missing from reference")
        self.assertNotIn("Benchmark ~", text)

    def test_skill_documents_evidence_safe_quick_win_contract(self):
        text = SKILL_PATH.read_text(encoding="utf-8")

        for token in (
            "business_priority",
            "high > medium > low > deprioritized",
            "ctr_below_reference",
            "internal_segmented",
            "external_indicative",
            "unavailable",
            "ai_click_resistance_hypothesis",
            "ai_resistance_basis",
        ):
            with self.subTest(token=token):
                self.assertIn(token, text)
        self.assertNotIn("below-benchmark CTR", text)


if __name__ == "__main__":
    unittest.main()
