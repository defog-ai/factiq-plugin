import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CALLS = (ROOT / "references/data/calls.md").read_text(encoding="utf-8")
MEDIA = (ROOT / "references/data/media.md").read_text(encoding="utf-8")
TOOLS = (ROOT / "references/data/tools.md").read_text(encoding="utf-8")
PLAYBOOK = (
    ROOT / "references/report-patterns/earnings-intelligence.md"
).read_text(encoding="utf-8")
SCHEMAS = (ROOT / "references/data/schemas.md").read_text(encoding="utf-8")
STYLE = (ROOT / "references/earnings-style.md").read_text(encoding="utf-8")
SCHEMAS_EARNINGS = next(
    line for line in SCHEMAS.splitlines() if "| Earnings calls:" in line
)


class EarningsDocumentationContractTests(unittest.TestCase):
    """Protect load-bearing earnings instructions from semantic drift."""

    def test_the_search_compares_words(self):
        for text in (CALLS, PLAYBOOK, STYLE):
            self.assertIn("compares words, not meanings", " ".join(text.split()))
        for stale_claim in (
            "all query terms must match",
            "full claim spine",
            "mostly the **latest call only**",
        ):
            self.assertNotIn(stale_claim, CALLS.lower())
            self.assertNotIn(stale_claim, PLAYBOOK.lower())

    def test_a_whole_call_is_read_to_its_end(self):
        for text in (CALLS, PLAYBOOK):
            normalized = " ".join(text.split())
            self.assertIn("`fetch`", normalized)
            self.assertIn("until no id is given", normalized)
        self.assertIn('sources=["documents", "calls"]', CALLS)

    def test_single_call_workflow_names_the_quarter(self):
        section = PLAYBOOK.split("### 1. Single-call earnings note", 1)[1].split(
            "### 2.", 1
        )[0]
        listed_at = section.index('sources=["documents",')
        calls_at = section.index('sources=["calls"]')
        pressure_at = section.index('sources=["pressure_points"]')
        self.assertLess(listed_at, calls_at)
        self.assertLess(calls_at, pressure_at)
        self.assertIn("Never omit `fiscal_period`", " ".join(section.split()))

    def test_the_answers_to_analysts_have_four_kinds(self):
        for text in (CALLS, PLAYBOOK, STYLE):
            for kind in ("confirmed", "partial", "deflected", "declined"):
                self.assertIn(kind, text)

    def test_the_words_of_an_analyst_are_not_the_company(self):
        for text in (CALLS, PLAYBOOK, STYLE):
            self.assertIn("(analyst)", text)
        self.assertIn("[…]", CALLS)
        self.assertIn("[…]", STYLE)

    def test_the_text_of_a_call_never_comes_from_sql(self):
        self.assertIn("never use `run_sql`", SCHEMAS_EARNINGS)
        self.assertIn("`run_sql` does not read", CALLS)
        self.assertIn("Never `run_sql` for the text of a call", PLAYBOOK)

    def test_bespoke_tool_cap_never_routes_to_transcript_sql(self):
        cap_guidance = MEDIA
        normalized = " ".join(cap_guidance.split())
        self.assertIn("do not use SQL to read text.", normalized)
        self.assertIn(
            "The one `transcripts` table that `run_sql` reads is "
            "`transcripts.appearance_claims`",
            normalized,
        )
        self.assertIn("bounded searches", cap_guidance)
        self.assertNotIn("aggregate or compute in SQL", cap_guidance)

    def test_workflows_compare_the_same_months(self):
        self.assertIn("### 5. Multi-quarter change", PLAYBOOK)
        cross_company = PLAYBOOK.split("### 4. Cross-company", 1)[1].split(
            "### 5.", 1
        )[0]
        self.assertIn("`calendar_period`", cross_company)
        self.assertIn('calendar_period="2026Q3"', CALLS)

    def test_companies_outside_the_us_take_the_ticker_of_their_market(self):
        for ticker in ("TCS.NS", "NESN.SW"):
            self.assertIn(ticker, CALLS)
        # ROP is Roper Technologies; Roche needs the suffix.
        filings = (ROOT / "references/data/filings.md").read_text(encoding="utf-8")
        self.assertIn("`ROP.SW` is Roche", " ".join(filings.split()))

    def test_earnings_style_rules_are_a_file_of_the_plugin(self):
        # The Claude plugin directory asked for this (appeal reply, 16 Dec
        # 2026, rule 2.F): the plugin must hold the earnings style rules. It
        # must not tell Claude to fetch them from the server and follow them.
        guide = ROOT / "references/earnings-style.md"
        self.assertTrue(guide.is_file())
        self.assertIn("## Quoting discipline", guide.read_text(encoding="utf-8"))
        self.assertIn("references/earnings-style.md", " ".join(PLAYBOOK.split()))
        self.assertIn("references/earnings-style.md", TOOLS)
        for path in sorted(ROOT.glob("**/*.md")):
            if ".git" in path.parts:
                continue
            text = " ".join(path.read_text(encoding="utf-8").split())
            self.assertNotIn('get_style_guides(["earnings"])', text, path)
            self.assertNotIn('Fetch `"earnings"`', text, path)
            self.assertNotIn("Fetch the `earnings` style guide", text, path)
            self.assertNotIn("mostly the latest call", text.lower(), path)
        row = next(
            line for line in TOOLS.splitlines() if line.startswith("| `get_style_guides`")
        )
        self.assertNotIn('`"earnings"`', row)
        self.assertIn('do not pass `"all"`', row)


if __name__ == "__main__":
    unittest.main()
