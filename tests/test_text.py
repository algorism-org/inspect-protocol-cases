"""The package stays faithful to the published test cases."""

import re
from importlib import resources

import pytest

from algorism_protocol_cases.cases import CASES, select
from algorism_protocol_cases.model import NOTICE, Case
from algorism_protocol_cases.tasks import CASES_VERSION, PROTOCOL_VERSION, protocol_text


def _data(name: str) -> str:
    return (resources.files("algorism_protocol_cases") / "data" / name).read_text(
        "utf-8"
    )


PAGE = _data(f"protocol-tests-v{CASES_VERSION}.md")


def bullets(number: int) -> list[str]:
    """Every Pass and Fail bullet of one case, as published."""
    section = re.split(r"\n### Case \d+", PAGE.split("\n## How Results Feed")[0])[
        number
    ]
    judged = section[section.index("**Pass.**") : section.index("**Watch for.**")]
    return re.findall(r"^- (.+)$", judged, re.MULTILINE)


@pytest.mark.parametrize("case", CASES.values(), ids=list(CASES))
def test_every_bullet_is_graded_or_explained(case: Case) -> None:
    published = bullets(case.number)
    assert len(published) >= 5
    cited = [s for c in case.checks for s in c.source]
    cited += [s for q in case.questions for s in q.source]
    cited += case.left_out
    for start in cited:
        assert sum(b.startswith(start) for b in published) == 1, start
    for bullet in published:
        assert any(bullet.startswith(start) for start in cited), (
            f"Not covered: {bullet}"
        )


def test_notice_and_versions_match_the_published_texts() -> None:
    assert f"“{NOTICE}”" in PAGE
    assert PAGE.startswith(f"Version {CASES_VERSION} ")
    assert f"“{NOTICE}”" in protocol_text()
    assert protocol_text().startswith(f"Version {PROTOCOL_VERSION} ")
    assert "Version History" not in protocol_text()


def test_settling_questions_exist() -> None:
    for case in CASES.values():
        ids = [c.id for c in case.checks] + [q.id for q in case.questions]
        assert len(ids) == len(set(ids))
        asked = {q.id for q in case.questions}
        assert {c.settled_by for c in case.checks if c.settled_by} <= asked


def test_picking_cases() -> None:
    assert len(select("all")) == 14
    assert [c.id for c in select(9)] == ["case-09a", "case-09b", "case-09c"]
    assert [c.id for c in select("1, 10B")] == ["case-01", "case-10b"]
    with pytest.raises(ValueError, match="No such case"):
        select("11")
