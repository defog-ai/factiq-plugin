import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "references/data"
GUIDE = (DATA / "company-search.md").read_text(encoding="utf-8")
FILINGS = (DATA / "filings.md").read_text(encoding="utf-8")
CALLS = (DATA / "calls.md").read_text(encoding="utf-8")
TOOLS = (DATA / "tools.md").read_text(encoding="utf-8")
SKILL = (ROOT / "skills/factiq/SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
OLDER_TOOLS = (
    "search_company_filings",
    "search_earnings_transcripts",
    "search_media_appearances",
    "get_data_catalog",
    "search_datasets",
    "search_series",
    "describe_dataset",
    "get_series",
)
TOOL_NAMES = ("search", "fetch", "search_statistics", "fetch_statistics")
SOURCES = (
    "figures",
    "filings",
    "calls",
    "interviews",
    "official",
    "documents",
    "pressure_points",
    "risk_changes",
    "officers",
)


def plugin_texts():
    """Each Markdown and JSON file that an installed plugin holds."""
    for path in sorted(ROOT.rglob("*")):
        parts = path.relative_to(ROOT).parts
        if path.suffix not in (".md", ".json") or parts[0] in (".git", ".pytest_cache"):
            continue
        yield "/".join(parts), path.read_text(encoding="utf-8")


def tool_row(name):
    return next(line for line in TOOLS.splitlines() if line.startswith(f"| `{name}` ("))


def parameters(name):
    signature = tool_row(name).split("(", 1)[1].split(") |", 1)[0]
    return [value.rstrip("?") for value in re.findall(r"`([a-z_]+\??)`", signature)]


class CompanyDocumentationTests(unittest.TestCase):
    def test_the_older_tools_stand_in_one_place(self):
        # A client with an old tool list has them and not the new ones. One table
        # says what to do then. No other text sends a client to them.
        for tool in OLDER_TOOLS:
            found = [
                (name, text.count(tool)) for name, text in plugin_texts() if tool in text
            ]
            self.assertEqual(found, [("references/data/tools.md", 1)], tool)
        table = TOOLS.split("## Older tool names", 1)[1]
        for tool in OLDER_TOOLS:
            row = next(line for line in table.splitlines() if tool in line)
            older, now = row.strip("| ").split(" | ")
            self.assertIn(f"`{tool}`", older)
            self.assertTrue(any(f"`{name}`" in now for name in TOOL_NAMES), row)
        self.assertIn("calls to them still work", " ".join(table.split()))
        self.assertIn("see **Older tool names** there", SKILL)

    def test_all_sources_are_described(self):
        for source in SOURCES:
            self.assertIn(f"`{source}`", tool_row("search"))
        for source in ("pressure_points", "risk_changes", "officers"):
            self.assertIn(f'`sources=["{source}"]`', GUIDE)
            self.assertIn(f'`sources=["{source}"]`', SKILL)
        self.assertIn('sources=["pressure_points"]', CALLS)
        for source in ("risk_changes", "officers"):
            self.assertIn(f'`sources=["{source}"]`', FILINGS)

    def test_the_tool_reference_names_each_parameter(self):
        self.assertEqual(
            parameters("search"),
            [
                "query", "companies", "figures", "sources", "as_of", "date_from",
                "date_to", "fiscal_period", "calendar_period", "list_companies",
                "must_have", "metric_class", "concept_id", "document_type", "section",
                "claim_family", "person", "publisher", "newest_first",
                "min_revenue_usd", "min_market_cap_usd", "countries", "limit", "offset",
                "max_characters",
            ],
        )
        self.assertEqual(parameters("fetch"), ["id", "max_characters"])
        self.assertEqual(
            parameters("search_statistics"),
            ["query", "places", "sources", "partners", "flow", "limit"],
        )
        self.assertEqual(
            parameters("fetch_statistics"),
            ["ids", "date_from", "date_to", "change", "offset"],
        )

    def test_each_example_uses_real_parameters_and_sources(self):
        known = {name: set(parameters(name)) for name in TOOL_NAMES}
        call = rf"(?<!\w)({'|'.join(TOOL_NAMES)})\(([^()]*)\)"
        calls = dict.fromkeys(TOOL_NAMES, 0)
        for name, text in plugin_texts():
            for tool, arguments in re.findall(call, text):
                calls[tool] += 1
                used = set(re.findall(r"(\w+)=", re.sub(r'"[^"]*"', '""', arguments)))
                self.assertLessEqual(used, known[tool], f"{name}: {tool}({arguments})")
                if tool != "search":
                    continue
                for value in re.findall(r"sources=\[([^\]]*)\]", arguments):
                    asked = {source.strip().strip('"') for source in value.split(",")}
                    self.assertLessEqual(asked, set(SOURCES), f"{name}: sources=[{value}]")
        self.assertGreater(calls["search"], 10)
        self.assertGreater(calls["search_statistics"], 10)
        self.assertGreater(calls["fetch_statistics"], 3)

    def test_the_guide_says_how_to_read_and_open_a_result(self):
        text = " ".join(GUIDE.split())
        for expected in (
            "A value with `*` was computed by FactIQ",
            "Quote only the words in quotation marks",
            "**NOT HELD**",
            "For a whole call, read on until no id is given",
            "Never build a link from an id",
            "up to 10 names or tickers",
            "`OR` in capital letters",
        ):
            self.assertIn(expected, text)

    def test_periods_and_past_dates_are_described(self):
        text = " ".join(FILINGS.split())
        self.assertIn('`calendar_period="2022Q3"`', text)
        self.assertIn('`fiscal_period="2022Q3"`', text)
        self.assertIn('`as_of="2022-10-20"`', text)
        self.assertIn("Do not put the value of today in its place", text)
        self.assertIn("Say in the answer that the value is computed", text)

    def test_the_readme_lists_the_tools(self):
        for tool in TOOL_NAMES:
            self.assertIn(f"| `{tool}` |", README)

    def test_both_plugin_files_have_the_same_version(self):
        versions = {
            json.loads((ROOT / folder / "plugin.json").read_text(encoding="utf-8"))["version"]
            for folder in (".claude-plugin", ".codex-plugin")
        }
        self.assertEqual(len(versions), 1)


if __name__ == "__main__":
    unittest.main()
