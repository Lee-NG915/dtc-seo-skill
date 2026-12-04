import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SharedPolicyTests(unittest.TestCase):
    def test_orchestrator_routes_new_workflows_and_high_risk_gates(self):
        text = (ROOT / "skills/dtc-seo/SKILL.md").read_text()
        for phrase in [
            "SERP-Overlap Clustering",
            "Content Relevance & Evidence Audit",
            "Entity Graph Audit",
            "Repeatable GEO Observation Ledger",
            "**Risk**",
            "**Dependency**",
            "Fix Deployed & Technically Verified",
            "Search/GEO Outcome Observed",
        ]:
            self.assertIn(phrase, text)

    def test_pseo_gate_requires_real_evidence_not_percentage_uniqueness(self):
        text = (ROOT / "skills/dtc-seo-storefront/SKILL.md").read_text()
        self.assertIn("Every proposed URL MUST name its own verifiable data", text)
        self.assertNotIn("< 40%", text)
        self.assertIn("text-similarity percentages are not proof", text)

    def test_prompt_cheatsheet_has_eighteen_distinct_rows(self):
        text = (ROOT / "examples/prompt-cheatsheet.md").read_text()
        numbers = [int(value) for value in re.findall(r"\| \*\*(\d+)\.", text)]
        self.assertEqual(list(range(1, 19)), numbers)

    def test_plugin_manifests_remain_valid_json(self):
        for relative in [
            "plugin.json",
            ".claude-plugin/plugin.json",
            ".claude-plugin/marketplace.json",
        ]:
            with self.subTest(relative=relative):
                json.loads((ROOT / relative).read_text())


if __name__ == "__main__":
    unittest.main()
