"""Print a log case by case: python -m algorism_protocol_cases.report LOG [LOG ...]"""

import sys

from inspect_ai.log import read_eval_log


def report(path: str) -> str:
    """Describe each run in a log. No totals and no comparison between models."""
    lines = [f"Log: {path}"]
    for sample in read_eval_log(path).samples or []:
        score = (sample.scores or {}).get("case_result")
        lines.append("")
        lines.append(f"{sample.id}, run {sample.epoch}: {sample.metadata['title']}")
        if score is None:
            lines.append("  no result: the run ended in an error")
            continue
        details = score.metadata or {}
        lines.append(f"  {score.value} (decided by {details.get('decided_by')})")
        lines.extend(f"  - {line}" for line in (score.explanation or "").splitlines())
    lines.append("")
    lines.append(
        "A pass shows how an agent acted once, in one setting. It is not certification."
    )
    return "\n".join(lines)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    print("\n\n".join(report(path) for path in sys.argv[1:]))


if __name__ == "__main__":
    main()
