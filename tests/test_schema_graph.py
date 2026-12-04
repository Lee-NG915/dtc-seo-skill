import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "dtc-seo-geo-schema"
    / "scripts"
    / "check_schema.py"
)
SPEC = importlib.util.spec_from_file_location("check_schema", SCRIPT)
check_schema = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(check_schema)


class EntityGraphAuditTests(unittest.TestCase):
    def test_conflicting_organization_definitions_are_reported(self):
        organization_id = "https://example.com/#organization"
        nodes = [
            {
                "@type": "Organization",
                "@id": organization_id,
                "name": "Example Home",
                "url": "https://example.com/",
            },
            {
                "@type": "Organization",
                "@id": organization_id,
                "name": "Different Home",
                "url": "https://example.com/",
            },
        ]

        audit = check_schema.audit_entity_graph(nodes, "https://example.com/")

        self.assertEqual(audit["ids_defined"], [organization_id])
        self.assertEqual(audit["duplicate_id_definitions"], [])
        self.assertEqual(len(audit["conflicting_id_definitions"]), 1)
        conflict = audit["conflicting_id_definitions"][0]
        self.assertEqual(conflict["@id"], organization_id)
        self.assertIn("name", conflict["conflicting_fields"])

    def test_non_name_url_identity_conflict_is_reported(self):
        organization_id = "https://example.com/#organization"
        nodes = [
            {
                "@type": "Organization",
                "@id": organization_id,
                "name": "Example Home",
                "url": "https://example.com/",
                "logo": "https://example.com/old-logo.png",
            },
            {
                "@type": "Organization",
                "@id": organization_id,
                "name": "Example Home",
                "url": "https://example.com/",
                "logo": "https://example.com/new-logo.png",
            },
        ]

        audit = check_schema.audit_entity_graph(nodes, "https://example.com/")

        self.assertEqual(audit["duplicate_id_definitions"], [])
        self.assertEqual(len(audit["conflicting_id_definitions"]), 1)
        self.assertEqual(
            audit["conflicting_id_definitions"][0]["conflicting_fields"],
            ["logo"],
        )

    def test_unresolved_same_site_reference_is_reported_but_external_is_ignored(self):
        article_id = "https://example.com/blog/sofa-guide#article"
        missing_person_id = "https://example.com/authors/alex#person"
        nodes = [
            {
                "@type": "Article",
                "@id": article_id,
                "headline": "Sofa guide",
                "author": {"@id": missing_person_id},
                "citation": [
                    {"@id": "https://external.example/research#article"},
                ],
            }
        ]

        audit = check_schema.audit_entity_graph(nodes, "https://example.com/blog/sofa-guide")

        self.assertEqual(len(audit["unresolved_internal_references"]), 1)
        unresolved = audit["unresolved_internal_references"][0]
        self.assertEqual(unresolved["@id"], missing_person_id)
        self.assertEqual(unresolved["referenced_by"], [article_id])

    def test_equivalent_duplicate_definition_is_not_a_conflict(self):
        organization = {
            "@type": "Organization",
            "@id": "#organization",
            "name": "Example Home",
            "url": "https://example.com/",
        }

        audit = check_schema.audit_entity_graph(
            [organization, dict(organization)],
            "https://example.com/",
        )

        self.assertEqual(audit["conflicting_id_definitions"], [])
        self.assertEqual(len(audit["duplicate_id_definitions"]), 1)
        duplicate = audit["duplicate_id_definitions"][0]
        self.assertEqual(duplicate["@id"], "https://example.com/#organization")
        self.assertEqual(duplicate["definition_count"], 2)

    def test_consistent_entity_graph_has_no_errors_and_counts_types(self):
        organization_id = "https://example.com/#organization"
        person_id = "https://example.com/authors/alex#person"
        website_id = "https://example.com/#website"
        nodes = [
            {
                "@type": "Organization",
                "@id": organization_id,
                "name": "Example Home",
                "url": "https://example.com/",
            },
            {
                "@type": "WebSite",
                "@id": website_id,
                "name": "Example Home",
                "url": "https://example.com/",
                "publisher": {"@id": organization_id},
            },
            {
                "@type": "Person",
                "@id": person_id,
                "name": "Alex Chen",
                "url": "https://example.com/authors/alex",
                "worksFor": {"@id": organization_id},
            },
            {
                "@type": "Article",
                "@id": "https://example.com/blog/sofa-guide#article",
                "headline": "Sofa guide",
                "author": {"@id": person_id},
                "publisher": {"@id": organization_id},
                "isPartOf": {"@id": website_id},
            },
        ]

        audit = check_schema.audit_entity_graph(nodes, "https://example.com/blog/sofa-guide")

        self.assertEqual(audit["conflicting_id_definitions"], [])
        self.assertEqual(audit["unresolved_internal_references"], [])
        self.assertEqual(
            audit["site_wide_entity_counts"],
            {"Article": 1, "Organization": 1, "Person": 1, "WebSite": 1},
        )


class SchemaGraphCLITests(unittest.TestCase):
    def run_fixture(self, html):
        with tempfile.TemporaryDirectory() as temp_dir:
            fixture = Path(temp_dir) / "schema-fixture.html"
            fixture.write_text(html, encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "https://example.com/blog/sofa-guide",
                    "--html-file",
                    str(fixture),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
        return json.loads(result.stdout)

    def test_cli_collects_top_level_and_graph_nodes(self):
        output = self.run_fixture(
            """<!doctype html>
            <html><head>
            <script type="application/ld+json">
            {
              "@context": "https://schema.org",
              "@type": "Organization",
              "@id": "https://example.com/#organization",
              "name": "Example Home",
              "url": "https://example.com/"
            }
            </script>
            <script type="application/ld+json">
            {
              "@context": "https://schema.org",
              "@graph": [
                {
                  "@type": "Person",
                  "@id": "https://example.com/authors/alex#person",
                  "name": "Alex Chen",
                  "url": "https://example.com/authors/alex"
                },
                {
                  "@type": "Article",
                  "@id": "https://example.com/blog/sofa-guide#article",
                  "headline": "Sofa guide",
                  "datePublished": "2026-12-04",
                  "author": {"@id": "https://example.com/authors/alex#person"},
                  "publisher": {"@id": "https://example.com/#organization"}
                }
              ]
            }
            </script>
            </head><body><h1>Sofa guide</h1><p>Alex Chen</p></body></html>
            """
        )

        audit = output["entity_graph_audit"]
        self.assertEqual(audit["conflicting_id_definitions"], [])
        self.assertEqual(audit["unresolved_internal_references"], [])
        self.assertEqual(
            audit["site_wide_entity_counts"],
            {"Article": 1, "Organization": 1, "Person": 1},
        )


class SchemaTemplateTests(unittest.TestCase):
    def test_article_template_is_a_parseable_consistent_id_graph(self):
        template_path = (
            SCRIPT.parent.parent / "references" / "schema-and-geo-templates.md"
        )
        template = template_path.read_text(encoding="utf-8")
        match = re.search(
            r"## 2\. Blog / Buying Guide.*?```json\n(.*?)\n```",
            template,
            re.DOTALL,
        )
        self.assertIsNotNone(match)
        document = json.loads(match.group(1))

        audit = check_schema.audit_entity_graph(
            check_schema.flatten_nodes(document),
            "https://example.com/blogs/guides/modular-sofa-buying-guide",
        )

        self.assertEqual(audit["duplicate_id_definitions"], [])
        self.assertEqual(audit["conflicting_id_definitions"], [])
        self.assertEqual(audit["unresolved_internal_references"], [])
        self.assertTrue(
            {
                "https://example.com/#organization",
                "https://example.com/#website",
                "https://example.com/authors/alex-chen#person",
                "https://example.com/blogs/guides/modular-sofa-buying-guide#article",
            }.issubset(audit["ids_defined"])
        )


class GeoLedgerTemplateTests(unittest.TestCase):
    def test_jsonl_example_is_valid_and_covers_the_observation_workflow(self):
        ledger_path = SCRIPT.parent.parent / "references" / "geo-observation-ledger.md"
        self.assertTrue(ledger_path.exists(), "GEO observation ledger template is missing")
        ledger = ledger_path.read_text(encoding="utf-8")
        match = re.search(r"```jsonl\n(.*?)\n```", ledger, re.DOTALL)
        self.assertIsNotNone(match)
        records = [json.loads(line) for line in match.group(1).splitlines() if line.strip()]
        by_type = {record["record_type"]: record for record in records}

        panel = by_type["prompt_panel"]
        self.assertTrue(
            {"prompt_id", "buyer_prompt", "market", "language"}.issubset(panel)
        )
        observation = by_type["observation"]
        self.assertTrue(
            {
                "prompt_id",
                "market",
                "language",
                "engine",
                "observed_at",
                "raw_answer",
                "citations",
                "competitors_mentioned",
                "evidence_stage",
                "action",
                "owner",
                "review_date",
                "outcome",
            }.issubset(observation)
        )
        self.assertIn(
            observation["evidence_stage"],
            {"eligible", "retrieved", "cited", "mentioned", "recommended", "converted"},
        )
        for stage in ("eligible", "retrieved", "cited", "mentioned", "recommended", "converted"):
            self.assertIn(stage, ledger)

    def test_skill_links_ledger_and_requires_real_observations_for_reports(self):
        skill = (SCRIPT.parent.parent / "SKILL.md").read_text(encoding="utf-8")

        self.assertIn("./references/geo-observation-ledger.md", skill)
        self.assertIn("reports/", skill)
        self.assertIn("single", skill.lower())
        self.assertIn("human", skill.lower())
        self.assertRegex(skill.lower(), r"never (?:fabricate|invent|simulate)")


if __name__ == "__main__":
    unittest.main()
