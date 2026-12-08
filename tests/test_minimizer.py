import json
from copy import deepcopy
from pathlib import Path
import shutil

import pytest

from backend.minimizer import TraceMinimizer
from backend.trace_store import TraceStore
from backend.failure_predicate import FailurePredicate, Outcome
from backend.replay_engine import ReplayEngine


BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_TRACE = (
    BASE_DIR / "datasets" / "traces" / "stale_read.json"
)


@pytest.fixture
def minimizer_run(tmp_path):

    input_path = tmp_path / "original.json"
    output_path = tmp_path / "minimized.json"

    shutil.copyfile(SOURCE_TRACE, input_path)

    original_bytes = input_path.read_bytes()

    report = TraceMinimizer().minimize_trace(
        input_path,
        output_path
    )

    return {
        "input_path": input_path,
        "output_path": output_path,
        "original_bytes": original_bytes,
        "report": report
    }


# Test 1: Output file generation
def test_minimized_trace_created(minimizer_run):

    assert minimizer_run["output_path"].exists()


# Test 2: Trace reduction
def test_trace_reduction(minimizer_run):

    report = minimizer_run["report"]

    assert report["minimized_count"] < report["original_count"]

    assert report["removed_count"] == (
        report["original_count"] -
        report["minimized_count"]
    )

    assert report["reduction_percent"] > 0


# Test 3: Original trace remains unchanged
def test_original_trace_unchanged(minimizer_run):

    current_bytes = (
        minimizer_run["input_path"].read_bytes()
    )

    assert current_bytes == minimizer_run["original_bytes"]


# Test 4: Original failure is preserved
def test_minimized_trace_preserves_failure(minimizer_run):

    original = TraceStore.load_trace(
        minimizer_run["input_path"]
    )

    minimized = TraceStore.load_trace(
        minimizer_run["output_path"]
    )

    predicate = FailurePredicate(original)

    assert predicate.evaluate(
        minimized["events"]
    ) == Outcome.FAIL

    # Verify without trusting the saved bug report
    replay_trace = deepcopy(minimized)
    replay_trace["bug_report"] = None

    result = ReplayEngine().replay(replay_trace)

    assert result["bug_report"] is not None
    assert minimizer_run["report"]["failure_preserved"]


# Test 5: Report generation
def test_minimization_report_created(minimizer_run):

    output_path = minimizer_run["output_path"]

    report_path = output_path.with_name(
        f"{output_path.stem}_report.json"
    )

    assert report_path.exists()

    saved_report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert saved_report == minimizer_run["report"]
    assert saved_report["final_outcome"] == "FAIL"
    assert saved_report["execution_time_ms"] >= 0


# Test 6: Verify one-minimality
def test_minimized_trace_is_one_minimal(minimizer_run):

    original = TraceStore.load_trace(
        minimizer_run["input_path"]
    )

    minimized = TraceStore.load_trace(
        minimizer_run["output_path"]
    )

    predicate = FailurePredicate(original)

    events = minimized["events"]

    assert minimizer_run["report"]["one_minimal"]

    for index in range(len(events)):

        candidate = events[:index] + events[index + 1:]

        assert predicate.evaluate(candidate) != Outcome.FAIL


# Test 7: Prevent overwriting the original trace
def test_reject_same_input_output_path(tmp_path):

    trace_path = tmp_path / "original.json"

    shutil.copyfile(SOURCE_TRACE, trace_path)

    original_bytes = trace_path.read_bytes()

    with pytest.raises(ValueError):

        TraceMinimizer().minimize_trace(
            trace_path,
            trace_path
        )

    assert trace_path.read_bytes() == original_bytes