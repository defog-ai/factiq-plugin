from pathlib import Path


def test_presentation_search_and_citations():
    root = Path(__file__).parents[1]
    skill = (root / "skills/factiq/SKILL.md").read_text()
    data = root / "references/data"
    filings = (data / "filings.md").read_text()
    sql = (data / "sql-guide.md").read_text()
    for doc in (skill, filings, (data / "tools.md").read_text()):
        assert 'document_type="presentation"' in doc
    assert "'gross_non_performing_assets'" in filings
    assert "in_presentation_observations" in filings
    assert "in_presentation_observations" in sql
    assert "in_presentation_figures" in sql
    for doc in (filings, sql):
        assert "distinct_value_count" in doc
        assert "scale" in doc and "crore" in doc
