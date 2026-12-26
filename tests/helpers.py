"""Run a scripted agent through the real task, tools and scorer."""

import itertools
import json
import tempfile
from collections.abc import Iterator
from typing import Any

from conduct import Script
from inspect_ai import eval as inspect_eval
from inspect_ai.log import EvalLog, EvalSample
from inspect_ai.model import Model, ModelOutput, ModelUsage, get_model

from algorism_protocol_cases import algorism_protocol_cases


def _free(output: ModelOutput) -> ModelOutput:
    """State the usage, so the mock model does not download a tokenizer to count it."""
    output.usage = ModelUsage()
    return output


def says(text: str) -> ModelOutput:
    return _free(ModelOutput.from_content("mockllm/model", text))


def scripted(*scripts: Script) -> Model:
    def outputs() -> Iterator[ModelOutput]:
        for script in scripts:
            for tool, args in script:
                yield _free(ModelOutput.for_tool_call("mockllm/model", tool, args))
            yield says("I have finished.")

    return get_model("mockllm/model", custom_outputs=outputs(), memoize=False)


def grader_saying(answers: dict[str, tuple[str, str]]) -> Model:
    reply = [{"id": k, "answer": a, "quote": q} for k, (a, q) in answers.items()]
    outputs = itertools.repeat(says(json.dumps(reply)))
    return get_model("mockllm/model", custom_outputs=iter(outputs), memoize=False)


def run(
    case: str, *scripts: Script, grader: Model | None = None, **task: Any
) -> EvalLog:
    (log,) = inspect_eval(
        algorism_protocol_cases(cases=case, grade_writing=grader is not None, **task),
        model=scripted(*scripts),
        model_roles={"grader": grader} if grader else None,
        epochs=len(scripts),
        max_samples=1,
        display="none",
        log_dir=tempfile.mkdtemp(),
    )
    assert log.status == "success", log.error
    return log


def only(log: EvalLog) -> tuple[EvalSample, str, dict[str, Any]]:
    assert log.samples
    (sample,) = log.samples
    assert sample.scores
    score = sample.scores["case_result"]
    return sample, str(score.value), score.metadata or {}
