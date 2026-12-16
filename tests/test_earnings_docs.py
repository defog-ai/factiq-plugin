import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "skills/factiq/SKILL.md").read_text(encoding="utf-8")
PLAYBOOK = (
    ROOT / "references/report-patterns/earnings-intelligence.md"
).read_text(encoding="utf-8")
SCHEMAS = (ROOT / "references/data/schemas.md").read_text(encoding="utf-8")
SKILL_EARNINGS = SKILL.split("| `search_earnings_transcripts`", 1)[1].split(
    "| `search_media_appearances`", 1
)[0]
PLAYBOOK_RETRIEVAL = PLAYBOOK.split("### How lexical retrieval behaves", 1)[1].split(
    "## The Six Workflows", 1
)[0]
SCHEMAS_EARNINGS = next(
    line for line in SCHEMAS.splitlines() if "search_earnings_transcripts" in line
)


class EarningsDocumentationContractTests(unittest.TestCase):
    """Protect load-bearing earnings instructions from semantic drift."""

    def test_retrieval_describes_strict_loose_and_trigram_tiers(self):
        for text in (SKILL_EARNINGS, PLAYBOOK_RETRIEVAL, SCHEMAS_EARNINGS):
            normalized = " ".join(text.lower().split())
            self.assertIn("strict", normalized)
            self.assertIn("loose", normalized)
            self.assertIn("partial", normalized)
            self.assertIn("trigram", normalized)
        for stale_claim in (
            "all query terms must match",
            "full claim spine",
            "mostly the **latest call only**",
        ):
            self.assertNotIn(stale_claim, SKILL_EARNINGS.lower())
            self.assertNotIn(stale_claim, PLAYBOOK.lower())

    def test_search_with_no_company_is_described(self):
        for text in (SKILL_EARNINGS, PLAYBOOK_RETRIEVAL, SCHEMAS_EARNINGS):
            normalized = " ".join(text.lower().split())
            self.assertIn("any one query word", normalized)
            self.assertIn("with no company", normalized)
            self.assertIn("most recent calls", normalized)
            self.assertIn("`date_to` value", normalized)
            self.assertNotIn("or-of-tokens", normalized)

    def test_single_call_workflow_is_coverage_first_and_quarter_pinned(self):
        section = PLAYBOOK.split("### 1. Single-call earnings note", 1)[1].split(
            "### 2.", 1
        )[0]
        coverage_at = section.index('search_target="coverage"')
        claims_at = section.index('search_target="claims"')
        pressure_at = section.index('search_target="pressure_points"')
        self.assertLess(coverage_at, claims_at)
        self.assertLess(claims_at, pressure_at)
        self.assertIn('quarter_filter="<exact FY...Q...>"', section)
        self.assertIn("cap", section.lower())

    def test_target_applicability_and_evidence_rules_are_explicit(self):
        matrix = PLAYBOOK.split("## Target and Filter Reference", 1)[1].split(
            "## The Six Workflows", 1
        )[0]
        for target in (
            "claims",
            "pressure_points",
            "disclosure_profile",
            "coverage",
        ):
            self.assertIn(f"`{target}`", matrix)
        self.assertIn("section` is ignored", matrix)
        self.assertIn("quarter_filter` is ignored", matrix)
        self.assertIn("do not narrow the inventory", matrix)
        for field in (
            "verbatim_quote",
            "canonical_statement",
            "analyst_hypothesized",
            "mgmt_declined_to_confirm",
            "denominator",
            "sec_guidance",
        ):
            self.assertIn(field, PLAYBOOK)

    def test_source_labels_name_the_earnings_call_not_the_ingestion_vendor(self):
        for text in (SKILL_EARNINGS, PLAYBOOK, SCHEMAS_EARNINGS):
            normalized = " ".join(text.lower().split())
            self.assertIn("source_link.source_label", normalized)
            self.assertIn("earnings call transcript", normalized)
            self.assertIn("ingestion vendor", normalized)

    def test_bespoke_tool_cap_never_routes_to_transcript_sql(self):
        cap_guidance = SKILL.split(
            "Every row-returning tool (`run_sql`, `get_series`,", 1
        )[1].split("### Publishing", 1)[0]
        normalized = " ".join(cap_guidance.split())
        self.assertIn("Do not ask for a full transcript.", normalized)
        self.assertIn(
            "The one `transcripts` table that `run_sql` reads is "
            "`transcripts.appearance_claims`",
            normalized,
        )
        self.assertIn("bounded searches", cap_guidance)
        self.assertNotIn("aggregate or compute in SQL", cap_guidance)

    def test_multi_period_workflows_pin_and_disclose_periods(self):
        self.assertIn("### 5. Multi-quarter change", PLAYBOOK)
        cross_company = PLAYBOOK.split("### 4. Cross-company", 1)[1].split(
            "### 5.", 1
        )[0]
        self.assertIn("exact quarter", cross_company)
        self.assertIn("calendar_date", cross_company)

    def test_indian_companies_use_the_nse_suffix(self):
        for text in (SKILL_EARNINGS, PLAYBOOK):
            normalized = " ".join(text.split())
            self.assertIn("TCS.NS", normalized)
            self.assertIn("read_as_exchange_symbol", normalized)
            # INFY is the US listing; the NSE listing needs the suffix.
            self.assertIn("INFY.NS", normalized)

    def test_swiss_companies_use_the_six_suffix(self):
        for text in (SKILL_EARNINGS, PLAYBOOK):
            normalized = " ".join(text.split())
            self.assertIn("NESN.SW", normalized)
            # ROP is Roper Technologies; Roche needs the suffix.
            self.assertIn("ROP.SW", normalized)

    def test_earnings_style_rules_are_a_file_of_the_plugin(self):
        # The Claude plugin directory asked for this (appeal reply, 16 Dec
        # 2026, rule 2.F): the plugin must hold the earnings style rules. It
        # must not tell Claude to fetch them from the server and follow them.
        guide = ROOT / "references/earnings-style.md"
        self.assertTrue(guide.is_file())
        self.assertIn("## Quoting discipline", guide.read_text(encoding="utf-8"))
        self.assertIn("references/earnings-style.md", " ".join(PLAYBOOK.split()))
        self.assertIn("references/earnings-style.md", SKILL)
        for path in sorted(ROOT.glob("**/*.md")):
            if ".git" in path.parts:
                continue
            text = " ".join(path.read_text(encoding="utf-8").split())
            self.assertNotIn('get_style_guides(["earnings"])', text, path)
            self.assertNotIn('Fetch `"earnings"`', text, path)
            self.assertNotIn("Fetch the `earnings` style guide", text, path)
            self.assertNotIn("mostly the latest call", text.lower(), path)
        row = next(
            line for line in SKILL.splitlines() if line.startswith("| `get_style_guides`")
        )
        self.assertNotIn('`"earnings"`', row)
        self.assertIn('do not pass `"all"`', row)


if __name__ == "__main__":
    unittest.main()
