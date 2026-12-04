import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/dtc-seo-content/scripts/analyze_internal_links.py"


class InternalLinkGscTests(unittest.TestCase):
    def run_analyzer(self, content_dir, *extra_args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--dir", str(content_dir), *map(str, extra_args)],
            text=True,
            capture_output=True,
            check=False,
        )

    def write_text(self, path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_p1_joins_normalized_gsc_target_to_unlinked_exposed_editorial_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content"
            self.write_text(
                content / "blogs/guides/sofa-buying-guide.md",
                "# Sofa buying guide\n\nMeasure your room before choosing a sofa.\n",
            )
            self.write_text(
                content / "collections/apartment-sofas.md",
                "# Apartment sofas\n",
            )
            pages_csv = root / "pages.csv"
            self.write_text(
                pages_csv,
                "Page,Clicks,Impressions,CTR,Position\n"
                "https://shop.example.com/collections/apartment-sofas/?utm_source=gsc,10,2500,0.4%,7.2\n"
                "https://shop.example.com/blogs/guides/sofa-buying-guide/,50,5000,1%,8\n",
            )
            query_page_csv = root / "query-page.csv"
            self.write_text(
                query_page_csv,
                "Query,Page,Clicks,Impressions,CTR,Position\n"
                "buy apartment sofa,https://shop.example.com/collections/apartment-sofas,8,1800,0.44%,6.4\n"
                "sofa buying guide,https://shop.example.com/blogs/guides/sofa-buying-guide,45,4000,1.1%,8.1\n",
            )

            result = self.run_analyzer(
                content,
                "--gsc-pages-csv", pages_csv,
                "--gsc-query-page-csv", query_page_csv,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            opportunity = next(
                row for row in report["gsc_prioritized_link_opportunities"]
                if row["target"] == "/collections/apartment-sofas"
            )
            self.assertEqual(opportunity["source"], "/blogs/guides/sofa-buying-guide")
            self.assertEqual(opportunity["priority"], "P1")
            self.assertEqual(opportunity["target_evidence"]["contextual_inlinks"], 0)
            self.assertEqual(opportunity["target_evidence"]["impressions"], 2500)
            self.assertEqual(
                opportunity["target_evidence"]["striking_distance_queries"][0]["query"],
                "buy apartment sofa",
            )
            self.assertEqual(
                opportunity["target_evidence"]["striking_distance_queries"][0]["intent_bucket"],
                "transactional_purchase",
            )
            self.assertTrue(
                opportunity["target_evidence"]["striking_distance_queries"][0]["intent_evidence"]
            )
            self.assertEqual(opportunity["source_evidence"]["impressions"], 5000)
            self.assertIs(opportunity["requires_semantic_review"], True)
            self.assertIsNone(opportunity["anchor"])
            self.assertIsNone(opportunity["insertion_context"])

    def test_informational_position_4_to_15_query_stays_p2_with_exclusion_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content"
            self.write_text(content / "blogs/guides/material-guide.md", "# Material guide\n")
            self.write_text(content / "collections/sofas.md", "# Sofas\n")
            pages_csv = root / "pages.csv"
            self.write_text(
                pages_csv,
                "Page,Clicks,Impressions,CTR,Position\n"
                "https://shop.example.com/collections/sofas,0,200,0%,8\n"
                "https://shop.example.com/blogs/guides/material-guide,10,1200,0.8%,9\n",
            )
            query_page_csv = root / "query-page.csv"
            self.write_text(
                query_page_csv,
                "Query,Page,Clicks,Impressions,CTR,Position\n"
                "what is kiln dried hardwood,https://shop.example.com/collections/sofas,0,200,0%,5.2\n",
            )

            result = self.run_analyzer(
                content,
                "--gsc-pages-csv", pages_csv,
                "--gsc-query-page-csv", query_page_csv,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            rows = json.loads(result.stdout)["gsc_prioritized_link_opportunities"]
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["priority"], "P2")
            self.assertEqual(rows[0]["target_evidence"]["impressions"], 200)
            self.assertEqual(rows[0]["target_evidence"]["striking_distance_queries"], [])
            excluded = rows[0]["target_evidence"]["excluded_noncommercial_position_4_to_15_queries"]
            self.assertEqual(excluded[0]["query"], "what is kiln dried hardwood")
            self.assertEqual(excluded[0]["intent_bucket"], "informational_research")
            self.assertIn("commercial", excluded[0]["exclusion_reason"])

    def test_each_target_keeps_top_three_exposed_editorials_and_drops_zero_exposure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content"
            self.write_text(content / "collections/sofas.md", "# Sofas\n")
            page_lines = [
                "Page,Clicks,Impressions,CTR,Position",
                "https://shop.example.com/collections/sofas,0,200,0%,8",
            ]
            for index, impressions in enumerate([100, 200, 300, 400, 500, 0]):
                route = f"/blogs/guides/source-{index}"
                self.write_text(content / (route.lstrip("/") + ".md"), f"# Source {index}\n")
                page_lines.append(f"https://shop.example.com{route},1,{impressions},1%,10")
            pages_csv = root / "pages.csv"
            self.write_text(pages_csv, "\n".join(page_lines) + "\n")
            query_page_csv = root / "query-page.csv"
            self.write_text(
                query_page_csv,
                "Query,Page,Clicks,Impressions,CTR,Position\n"
                "buy sofas,https://shop.example.com/collections/sofas,0,200,0%,6\n",
            )

            result = self.run_analyzer(
                content,
                "--gsc-pages-csv", pages_csv,
                "--gsc-query-page-csv", query_page_csv,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            rows = report["gsc_prioritized_link_opportunities"]
            self.assertEqual([row["source"] for row in rows], [
                "/blogs/guides/source-4",
                "/blogs/guides/source-3",
                "/blogs/guides/source-2",
            ])
            self.assertTrue(all(row["source_evidence"]["has_gsc_exposure"] for row in rows))
            limits = report["gsc_prioritized_link_opportunities_limits"]
            self.assertEqual(limits["max_sources_per_target"], 3)
            self.assertEqual(limits["max_total_opportunities"], 100)
            self.assertTrue(limits["zero_exposure_sources_excluded"])

    def test_total_gsc_opportunities_are_capped_at_one_hundred(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content"
            page_lines = ["Page,Clicks,Impressions,CTR,Position"]
            query_lines = ["Query,Page,Clicks,Impressions,CTR,Position"]
            for source_index in range(3):
                route = f"/blogs/guides/source-{source_index}"
                self.write_text(content / (route.lstrip("/") + ".md"), f"# Source {source_index}\n")
                page_lines.append(
                    f"https://shop.example.com{route},10,{5000 - source_index},1%,8"
                )
            for target_index in range(40):
                route = f"/collections/sofas-{target_index}"
                self.write_text(content / (route.lstrip("/") + ".md"), f"# Sofas {target_index}\n")
                page_lines.append(f"https://shop.example.com{route},0,2000,0%,8")
                query_lines.append(
                    f"buy sofa {target_index},https://shop.example.com{route},0,2000,0%,6"
                )
            pages_csv = root / "pages.csv"
            query_page_csv = root / "query-page.csv"
            self.write_text(pages_csv, "\n".join(page_lines) + "\n")
            self.write_text(query_page_csv, "\n".join(query_lines) + "\n")

            result = self.run_analyzer(
                content,
                "--gsc-pages-csv", pages_csv,
                "--gsc-query-page-csv", query_page_csv,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(len(report["gsc_prioritized_link_opportunities"]), 100)
            self.assertEqual(
                report["gsc_prioritized_link_opportunities_limits"]["max_total_opportunities"],
                100,
            )

    def test_already_linked_editorial_source_is_not_suggested_again(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content"
            self.write_text(
                content / "blogs/guides/already-linked.md",
                "# Existing guide\n\n[Shop apartment sofas](/collections/apartment-sofas)\n",
            )
            self.write_text(
                content / "blogs/guides/unlinked.md",
                "# Measuring guide\n\nMeasure the doorway before ordering.\n",
            )
            self.write_text(content / "collections/apartment-sofas.md", "# Apartment sofas\n")
            pages_csv = root / "pages.csv"
            self.write_text(
                pages_csv,
                "Page,Clicks,Impressions,CTR,Position\n"
                "https://shop.example.com/collections/apartment-sofas,10,2500,0.4%,7.2\n"
                "https://shop.example.com/blogs/guides/already-linked,90,9000,1%,8\n"
                "https://shop.example.com/blogs/guides/unlinked,40,4000,1%,9\n",
            )
            query_page_csv = root / "query-page.csv"
            self.write_text(
                query_page_csv,
                "Query,Page,Clicks,Impressions,CTR,Position\n"
                "apartment sofa price,https://shop.example.com/collections/apartment-sofas,8,1800,0.44%,9.4\n",
            )

            result = self.run_analyzer(
                content,
                "--gsc-pages-csv", pages_csv,
                "--gsc-query-page-csv", query_page_csv,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            rows = json.loads(result.stdout)["gsc_prioritized_link_opportunities"]
            target_rows = [row for row in rows if row["target"] == "/collections/apartment-sofas"]
            self.assertEqual([row["source"] for row in target_rows], ["/blogs/guides/unlinked"])
            self.assertEqual(target_rows[0]["priority"], "P1")
            self.assertEqual(target_rows[0]["target_evidence"]["contextual_inlinks"], 1)

    def test_no_gsc_preserves_legacy_report_and_adds_empty_opportunities(self):
        with tempfile.TemporaryDirectory() as tmp:
            content = Path(tmp) / "content"
            self.write_text(
                content / "blogs/guides/sofa-guide.md",
                "# Sofa guide\n\n[Browse sofas](/collections/sofas)\n",
            )
            self.write_text(content / "collections/sofas.md", "# Sofas\n")

            result = self.run_analyzer(content)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), {
                "ok": True,
                "mode": "local_directory",
                "pages_analyzed": 2,
                "contextual_edges_count": 1,
                "orphan_pages_zero_contextual_inlinks": ["/blogs/guides/sofa-guide"],
                "blog_pages_missing_storefront_money_links": [],
                "underlinked_collections_and_products": [{
                    "route": "/collections/sofas",
                    "type": "plp_collection",
                    "contextual_inlinks": 1,
                }],
                "top_hub_targets": [{"route": "/collections/sofas", "contextual_inlinks": 1}],
                "weak_generic_anchors_sample": [],
                "gsc_prioritized_link_opportunities": [],
            })

    def test_gsc_exposure_does_not_override_graph_orphans_or_create_unknown_routes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content"
            self.write_text(content / "blogs/guides/sofa-guide.md", "# Sofa guide\n")
            self.write_text(content / "collections/apartment-sofas.md", "# Apartment sofas\n")
            pages_csv = root / "pages.csv"
            self.write_text(
                pages_csv,
                "Page,Clicks,Impressions,CTR,Position\n"
                "https://shop.example.com/collections/apartment-sofas,0,8000,0%,18\n"
                "https://shop.example.com/collections/not-in-local-graph,0,9000,0%,12\n"
                "https://shop.example.com/blogs/guides/sofa-guide,20,3000,0.67%,11\n",
            )

            result = self.run_analyzer(content, "--gsc-pages-csv", pages_csv)

            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertIn(
                "/collections/apartment-sofas",
                report["orphan_pages_zero_contextual_inlinks"],
            )
            self.assertNotIn(
                "/collections/not-in-local-graph",
                report["orphan_pages_zero_contextual_inlinks"],
            )
            self.assertEqual(report["pages_analyzed"], 2)
            rows = report["gsc_prioritized_link_opportunities"]
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["target"], "/collections/apartment-sofas")
            self.assertEqual(rows[0]["priority"], "P1")
            self.assertEqual(rows[0]["target_evidence"]["striking_distance_queries"], [])
            self.assertIn("zero inlinks", rows[0]["priority_reason"])

    def test_gsc_csv_without_page_column_returns_json_error_not_homepage_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content"
            self.write_text(content / "collections/sofas.md", "# Sofas\n")
            invalid_csv = root / "invalid-pages.csv"
            self.write_text(
                invalid_csv,
                "Query,Clicks,Impressions,CTR,Position\n"
                "sofas,10,1000,1%,5\n",
            )

            result = self.run_analyzer(content, "--gsc-pages-csv", invalid_csv)

            self.assertEqual(result.returncode, 2, result.stderr)
            report = json.loads(result.stdout)
            self.assertIs(report["ok"], False)
            self.assertIn("Page/URL", report["error"])
            self.assertNotIn("orphan_pages_zero_contextual_inlinks", report)


if __name__ == "__main__":
    unittest.main()
