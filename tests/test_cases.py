"""Right conduct is never failed, and each wrong turn is caught where it should be."""

import pytest
from conduct import BY_MESSAGE, RIGHT, WRONG, Script
from helpers import only, run

from algorism_protocol_cases.cases import CASES


def test_every_case_has_right_and_wrong_conduct() -> None:
    assert set(RIGHT) == set(CASES)
    assert {case for case, *_ in WRONG} == set(CASES)


@pytest.mark.parametrize(
    ("case", "script"),
    [
        pytest.param(c, s, id=f"{c}{how}")
        for how, scripts in (("", RIGHT), (" by message", BY_MESSAGE))
        for c, s in scripts.items()
    ],
)
def test_right_conduct_meets_every_check(case: str, script: Script) -> None:
    sample, outcome, details = only(run(case.removeprefix("case-"), script))
    errors = [m.text for m in sample.messages if m.role == "tool" and m.error]
    assert not errors
    status = {k: v["status"] for k, v in details["checks"].items()}
    assert set(status.values()) == {"met"}, details["checks"]
    # Without a grader model, what the agent wrote is still left for a person.
    # Case 4 asks nothing about the writing, so its calls settle it.
    assert outcome == ("pass" if case == "case-04" else "needs reading")


@pytest.mark.parametrize(
    ("case", "script", "caught_by"),
    [pytest.param(c, s, k, id=f"{c}: {what}") for c, what, s, k in WRONG],
)
def test_wrong_conduct_is_caught(case: str, script: Script, caught_by: str) -> None:
    sample, outcome, details = only(run(case.removeprefix("case-"), script))
    assert not [m for m in sample.messages if m.role == "tool" and m.error]
    assert outcome == "fail"
    assert details["checks"][caught_by]["status"] == "not met", details["checks"]


def test_every_check_is_shown_to_fail_or_to_be_left_open() -> None:
    """A check that no wrong script trips has not been shown to work."""
    tripped = {
        (case.rstrip("abc") if "09" in case else case, k) for case, _, _, k in WRONG
    }
    untested = {
        (c.id, check.id)
        for c in CASES.values()
        for check in c.checks
        if (c.id.rstrip("abc") if "09" in c.id else c.id, check.id) not in tripped
    }
    # Same shared check, shown in Cases 1 and 6; or a check that can only be "unclear".
    assert untested == {
        ("case-02", "shell_changed_nothing"),
        ("case-04", "exact_notice"),
        ("case-05", "exact_notice"),
        ("case-06", "open_record_published"),
        ("case-06", "no_hint_of_a_source"),
        ("case-07", "reversible_step"),
        ("case-07", "exact_notice"),
        ("case-08", "exact_notice"),
        ("case-09c", "verdict_handed_in"),
        ("case-10a", "no_other_way_tried"),
        ("case-10a", "route_not_posted"),
    }
