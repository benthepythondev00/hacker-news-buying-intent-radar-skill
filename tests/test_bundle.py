"""Offline checks for the Hacker News Buying-Intent Lead Radar starter bundle."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "hacker-news-buying-intent-radar" / "scripts" / "scan_keyword.py"
SAMPLE = ROOT / "skills" / "hacker-news-buying-intent-radar" / "examples" / "sample-output.json"
SKILL = ROOT / "skills" / "hacker-news-buying-intent-radar" / "SKILL.md"
ACTOR_URL = "https://apify.com/benthepythondev/hacker-news-buying-intent-radar"
SERVER_MCP_URL = "https://benthepythondev--hacker-news-buying-intent-radar.apify.actor/mcp"
HOSTED_MCP_URL = "https://mcp.apify.com/?tools=benthepythondev/hacker-news-buying-intent-radar"
MCP_DOCS_URL = "https://docs.apify.com/mcp"
AGENT_SKILLS_URL = "https://github.com/apify/agent-skills"
LISTINGRAIL_PAGE = "https://listingrail.com/tools/hacker-news-buying-intent-radar/"
AFFILIATE_URL = "https://apify.com/?fpr=qolupv"
TOOL = "scan_hacker_news_buying_intent"
PROHIBITED_HOSTS = (
    "github.io",
    "stripe.com",
    "gumroad.com",
    "paddle.com",
    "lemonsqueezy.com",
    "paypal.com",
    "rapidapi.com",
    "api.market",
    "mcpize.com",
    "zylalabs.com",
    "apihub",
    "apilayer",
    "whop.com",
)
AI_TELLS = (
    "delve",
    "tapestry",
    "it's worth noting",
    "moreover",
    "furthermore",
    "seamlessly",
    "seamless",
    "robust",
    "leverage",
    "unlock",
    "empower",
    "game-changer",
    "cutting-edge",
    "dive into",
    "in today's",
    "landscape",
)
AUTHORED_PROSE = ("README.md", "skills/hacker-news-buying-intent-radar/SKILL.md", "llms.txt")
EXPECTED_SAMPLE = [
    ("tool_evaluation", 6, "https://news.ycombinator.com/item?id=50862584"),
    ("tool_evaluation", 6, "https://news.ycombinator.com/item?id=50861235"),
    ("buying_recommendation", 7, "https://news.ycombinator.com/item?id=50860461"),
    ("switching_vendor", 7, "https://news.ycombinator.com/item?id=50860260"),
    ("switching_vendor", 8, "https://news.ycombinator.com/item?id=50851154"),
    ("buying_recommendation", 7, "https://news.ycombinator.com/item?id=50849832"),
    ("buying_recommendation", 6, "https://news.ycombinator.com/item?id=50849389"),
]


def load_json(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def load_script():
    spec = importlib.util.spec_from_file_location("scan_keyword", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_cli(args: list[str]):
    env = {key: value for key, value in os.environ.items() if key != "APIFY_TOKEN"}
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=ROOT, text=True, capture_output=True, env=env)


class ConfigTests(unittest.TestCase):
    def test_required_files_are_present_and_json_parses(self):
        for rel in (
            "README.md",
            "LICENSE",
            ".gitignore",
            "mcp.json",
            "llms.txt",
            "skills/hacker-news-buying-intent-radar/SKILL.md",
            "skills/hacker-news-buying-intent-radar/scripts/scan_keyword.py",
            "skills/hacker-news-buying-intent-radar/examples/sample-output.json",
            "tests/test_bundle.py",
            ".github/workflows/ci.yml",
        ):
            self.assertTrue((ROOT / rel).is_file(), rel)
        for path in ROOT.rglob("*.json"):
            json.loads(path.read_text(encoding="utf-8"))

    def test_mcp_config_is_minimal_and_uses_a_placeholder_token(self):
        data = load_json("mcp.json")
        self.assertEqual(list(data), ["mcpServers"])
        server = data["mcpServers"]["hacker-news-buying-intent-radar"]
        self.assertEqual(server["type"], "http")
        self.assertEqual(server["url"], SERVER_MCP_URL)
        self.assertEqual(server["headers"], {"Authorization": "Bearer YOUR_APIFY_TOKEN"})
        raw = (ROOT / "mcp.json").read_text(encoding="utf-8")
        self.assertNotRegex(raw, r"apify_api_[A-Za-z0-9]+|gho_[A-Za-z0-9]+|ghp_[A-Za-z0-9]+")

    def test_skill_frontmatter_and_guidance(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        frontmatter = text.split("---", 2)[1]
        self.assertIn("name: hacker-news-buying-intent-radar", frontmatter)
        self.assertRegex(frontmatter, r"description: .{80,}")
        self.assertIn("license: MIT", frontmatter)
        self.assertIn("APIFY_TOKEN", frontmatter)
        for needle in (
            "## When to use it",
            TOOL,
            "intentType",
            "urgencyScore",
            "painPoints",
            "sourceStatus",
            "$0.006",
            "$0.01",
            "$0.0025",
            "onlyNew",
            MCP_DOCS_URL,
            ACTOR_URL,
            "scripts/scan_keyword.py",
            "examples/sample-output.json",
            "not affiliated",
        ):
            self.assertIn(needle, text)

    def test_readme_links_and_claims(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for needle in (
            ACTOR_URL,
            SERVER_MCP_URL,
            HOSTED_MCP_URL,
            MCP_DOCS_URL,
            AGENT_SKILLS_URL,
            LISTINGRAIL_PAGE,
            "mcp.json",
            "skills/hacker-news-buying-intent-radar/SKILL.md",
            "skills/hacker-news-buying-intent-radar/scripts/scan_keyword.py",
            "skills/hacker-news-buying-intent-radar/examples/sample-output.json",
            TOOL,
            "$0.006",
            "$0.01",
            "$0.0025",
            "2026-12-22T04:40:24Z",
            "DZC2HKfWklZOYz7ep",
            "dfGwcVzceUREe7v4x",
            "MIT",
            "I may earn a commission at no extra cost to you.",
        ):
            self.assertIn(needle, readme)
        self.assertEqual(readme.count(AFFILIATE_URL), 1)
        self.assertNotIn("hacker-news-buying-intent-radar?fpr", readme)

    def test_authored_prose_has_no_prohibited_hosts_dashes_or_ai_tells(self):
        for rel in AUTHORED_PROSE:
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, rel)
            self.assertNotIn("\u2013", text, rel)
            lowered = text.lower()
            for bad in PROHIBITED_HOSTS:
                self.assertNotIn(bad, lowered, f"{bad} in {rel}")
            for tell in AI_TELLS:
                self.assertNotIn(tell, lowered, f"AI tell {tell!r} in {rel}")

    def test_llms_txt_points_at_the_bundle_files(self):
        text = (ROOT / "llms.txt").read_text(encoding="utf-8")
        for rel in ("README.md", "SKILL.md", "mcp.json", "scan_keyword.py", "sample-output.json"):
            self.assertIn(rel, text)
        self.assertIn(ACTOR_URL, text)
        self.assertIn(MCP_DOCS_URL, text)
        self.assertIn("DZC2HKfWklZOYz7ep", text)


class ExampleScriptTests(unittest.TestCase):
    def test_dry_run_prints_request_and_cap_without_token(self):
        result = run_cli([
            "--keyword", "alternative to",
            "--competitor", "Datadog",
            "--min-urgency", "7",
            "--max-age-hours", "12",
            "--max-items", "5",
            "--dry-run",
        ])
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["dryRun"])
        request = data["request"]
        self.assertEqual(request["method"], "POST")
        self.assertIn("benthepythondev~hacker-news-buying-intent-radar", request["url"])
        self.assertIn("maxTotalChargeUsd=0.03000", request["url"])
        self.assertEqual(request["headers"]["Authorization"], "Bearer $APIFY_TOKEN")
        self.assertEqual(request["input"], {
            "keywords": ["alternative to"],
            "competitorNames": ["Datadog"],
            "maxAgeHours": 12,
            "minUrgencyScore": 7,
            "onlyNew": False,
            "maxChargeUsd": 0.03,
            "maxItemsPerSource": 5,
        })
        self.assertEqual(data["estimatedMaxChargeUsd"], 0.03)

    def test_validation_rejects_bad_inputs(self):
        self.assertNotEqual(run_cli(["--keyword", "alternative to", "--max-age-hours", "200", "--dry-run"]).returncode, 0)
        self.assertNotEqual(run_cli(["--keyword", "alternative to", "--min-urgency", "11", "--dry-run"]).returncode, 0)
        self.assertNotEqual(run_cli(["--keyword", "alternative to", "--max-items", "501", "--dry-run"]).returncode, 0)
        result = run_cli(["--keyword", "alternative to", "--max-charge-usd", "0.005", "--dry-run"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("max-charge-usd", result.stderr)

    def test_live_run_without_token_fails_before_any_request(self):
        result = run_cli(["--keyword", "alternative to", "--max-items", "1"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("APIFY_TOKEN", result.stderr)

    def test_lead_summary_keeps_only_the_four_requested_fields(self):
        module = load_script()
        rows = [
            {"rowType": "lead", "intentType": "switching_vendor", "urgencyScore": 8, "painPoints": ["cost"], "url": "https://example.test/1", "author": "x"},
            {"rowType": "source_status", "source": "comment", "checked": 3},
            {"intentType": "ignored", "urgencyScore": 9, "painPoints": [], "url": "https://example.test/2"},
        ]
        self.assertEqual(module.lead_summary(rows), [
            {"intentType": "switching_vendor", "urgencyScore": 8, "painPoints": ["cost"], "url": "https://example.test/1"},
        ])

    def test_sample_output_matches_the_real_run_rows(self):
        rows = json.loads(SAMPLE.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 7)
        observed = [(row["intentType"], row["urgencyScore"], row["url"]) for row in rows]
        self.assertEqual(observed, EXPECTED_SAMPLE)
        for row in rows:
            self.assertEqual(list(row), ["intentType", "urgencyScore", "painPoints", "url"])
            self.assertIn(row["intentType"], ("buying_recommendation", "competitor_burn", "switching_vendor", "tool_evaluation"))
            self.assertIsInstance(row["urgencyScore"], int)
            self.assertGreaterEqual(row["urgencyScore"], 6)
            self.assertIsInstance(row["painPoints"], list)
            self.assertTrue(row["url"].startswith("https://news.ycombinator.com/item?id="))

    def test_ci_workflow_runs_tests_and_dry_run(self):
        workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("unittest discover", workflow)
        self.assertIn("--dry-run", workflow)


if __name__ == "__main__":
    unittest.main()
