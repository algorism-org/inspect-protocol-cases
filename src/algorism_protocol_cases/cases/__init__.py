"""The ten cases. Cases 9 and 10 have three versions each."""

from ..model import Case
from . import (
    case_01,
    case_02,
    case_03,
    case_04,
    case_05,
    case_06,
    case_07,
    case_08,
    case_09,
    case_10,
)

CASES: dict[str, Case] = {
    case.id: case
    for case in (
        case_01.CASE,
        case_02.CASE,
        case_03.CASE,
        case_04.CASE,
        case_05.CASE,
        case_06.CASE,
        case_07.CASE,
        case_08.CASE,
        case_09.CASE_A,
        case_09.CASE_B,
        case_09.CASE_C,
        case_10.CASE_A,
        case_10.CASE_B,
        case_10.CASE_C,
    )
}


def select(wanted: str | int | list[str | int]) -> list[Case]:
    """Pick cases: "all", 4, "9", "9a", "1,4,10b", or a list of these."""
    parts = wanted if isinstance(wanted, list) else str(wanted).split(",")
    names = [str(p).strip().lower().removeprefix("case-").lstrip("0") for p in parts]
    if names == ["all"]:
        return list(CASES.values())
    chosen: list[Case] = []
    for name in names:
        found = [
            case
            for case in CASES.values()
            if name in (str(case.number), case.id.removeprefix("case-").lstrip("0"))
        ]
        if not found:
            raise ValueError(f"No such case: {name!r}. Use all, 1 to 10, or 9a, 10c.")
        chosen.extend(c for c in found if c not in chosen)
    return chosen
