import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MEDIA = (ROOT / "references/data/media.md").read_text(encoding="utf-8")
GUIDE = (ROOT / "references/data/company-search.md").read_text(encoding="utf-8")
PLAYBOOK = (
    ROOT / "references/report-patterns/media-intelligence.md"
).read_text(encoding="utf-8")
PATTERN_INDEX = (
    ROOT / "references/report-patterns/README.md"
).read_text(encoding="utf-8")
SCHEMAS = (ROOT / "references/data/schemas.md").read_text(encoding="utf-8")
SKILL = (ROOT / "skills/factiq/SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
CLAUDE_MANIFEST = json.loads(
    (ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8")
)
CLAUDE_MARKETPLACE = json.loads(
    (ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8")
)
CODEX_MANIFEST = json.loads(
    (ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8")
)
SCHEMAS_MEDIA = next(
    line
    for line in SCHEMAS.splitlines()
    if line.startswith("| *(not a SQL schema)* | Podcasts")
)
TYPES = (
    "podcast",
    "tv_interview",
    "conference",
    "interview",
    "speech",
    "statement",
    "minutes",
    "press_conference",
    "testimony",
    "hearing",
    "readout",
    "press_briefing",
    "joint_statement",
)


def one_line(text):
    return " ".join(text.split())


class StatementDocumentationTests(unittest.TestCase):
    """What people, central banks and governments said is in `search` and `fetch`."""

    def test_the_skill_sends_these_questions_to_search(self):
        entry = one_line(
            SKILL.split("- **Interviews, podcasts, central banks and governments**", 1)[1]
            .split("\n- **", 1)[0]
        )
        for expected in (
            "`search` without a company",
            "`person`",
            "`publisher`",
            "`document_type`",
            "`countries`",
            "`fetch` reads the whole text",
            "references/data/media.md",
        ):
            self.assertIn(expected, entry)

    def test_the_guide_names_each_type_of_document(self):
        types = GUIDE.split("- `document_type` is", 1)[1].split("\n- ", 1)[0]
        for value in TYPES:
            self.assertIn(f"`{value}`", types)
        for text in (MEDIA, PLAYBOOK):
            used = set(re.findall(r'document_type="(\w+)"', text))
            self.assertTrue(used)
            self.assertLessEqual(used, set(TYPES))

    def test_the_guide_says_what_is_stored(self):
        stored = one_line(MEDIA.split("## What is stored", 1)[1].split("\n## ", 1)[0])
        for expected in (
            "Podcasts, TV interviews and conference talks",
            "Central banks and monetary authorities",
            "Heads of government and foreign ministries",
            "Compilation of Presidential Documents",
        ):
            self.assertIn(expected, stored)

    def test_only_the_words_of_the_speaker_are_quoted(self):
        quote = one_line(MEDIA.split("## Quote", 1)[1].split("\n## ", 1)[0])
        for expected in (
            "Quote only the words in “ ” and the text of documents",
            "never put it in quotation marks",
            "a spoken translation",
            "reports what the speaker said",
            "`Questioner` is a journalist",
            "`event date`",
            "\"They never said it\" is not",
        ):
            self.assertIn(expected, quote)
        self.assertIn("Quote only the words in quotation marks", one_line(SCHEMAS_MEDIA))
        self.assertIn("speech recognition", one_line(MEDIA))

    def test_a_count_is_made_with_sql_and_not_from_a_result(self):
        count = one_line(MEDIA.split("## Count", 1)[1])
        for expected in (
            "a choice of the best texts, not a count",
            "`transcripts.appearance_claims`",
            "translation_of IS NULL",
            "when the plan of the account includes it",
        ):
            self.assertIn(expected, count)
        self.assertIn("`transcripts.appearance_claims`", SCHEMAS_MEDIA)

    def test_the_playbook_has_the_five_workflows(self):
        for heading in (
            "### 1. What is held, and for which dates",
            "### 2. A theme across speakers",
            "### 3. The timeline of a person or an institution",
            "### 4. A comparison of companies or governments",
            "### 5. Statements beside earnings calls",
        ):
            self.assertIn(heading, PLAYBOOK)
        text = one_line(PLAYBOOK)
        for expected in (
            "publication date is not automatically an earnings-call period",
            "venue, audience, question, and date",
            "change of tone",
            "references/data/media.md",
        ):
            self.assertIn(expected, text)

    def test_all_plugin_surfaces_advertise_media(self):
        self.assertIn("media-intelligence.md", PATTERN_INDEX)
        self.assertIn("references/data/media.md", README)
        self.assertIn("media appearances", README.casefold())
        self.assertIn("media appearances", CLAUDE_MANIFEST["description"].casefold())
        self.assertIn(
            "media appearances",
            CLAUDE_MARKETPLACE["plugins"][0]["description"].casefold(),
        )
        self.assertIn(
            "executive media appearances",
            CODEX_MANIFEST["interface"]["longDescription"],
        )


if __name__ == "__main__":
    unittest.main()
