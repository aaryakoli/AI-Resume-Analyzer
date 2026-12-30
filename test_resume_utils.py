import pytest

from resume_utils import describe, to_markdown, to_score


@pytest.mark.parametrize("raw,expected", [(85, 85), ("85/100", 85), ("72%", 72), (140, 100), (-3, 0)])
def test_to_score(raw, expected):
    assert to_score(raw) == expected


@pytest.mark.parametrize("raw", [None, "high", "nan"])
def test_to_score_rejects_bad_values(raw):
    with pytest.raises(ValueError):
        to_score(raw)


def test_describe_uses_resume_field_names():
    assert describe({"role": "Intern", "organization": "Acme", "highlights": ["A", "B"]}) == ("Intern", "Acme | A, B")
    assert describe({"area": "Summary", "recommendation": "Shorten it"}) == ("Summary", "Shorten it")


def test_markdown_report():
    report = to_markdown("Report", {"overall_score": 80, "skills": {"technical": ["SQL"]}})
    assert "- SQL" in report and "80" in report
