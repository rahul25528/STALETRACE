import hashlib
import shutil
from pathlib import Path

import pytest

from backend.app import create_app


BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_TRACES = BASE_DIR / "datasets" / "traces"


@pytest.fixture
def api_environment(tmp_path):

    trace_dir = tmp_path / "traces"

    generated_dir = tmp_path / "generated_tests"

    trace_dir.mkdir()

    generated_dir.mkdir()

    shutil.copyfile(
        SOURCE_TRACES / "stale_read.json",
        trace_dir / "stale_read.json"
    )

    shutil.copyfile(
        SOURCE_TRACES / "minimized_stale_read.json",
        trace_dir / "minimized_stale_read.json"
    )

    app = create_app(
        trace_dir=trace_dir,
        generated_dir=generated_dir
    )

    app.config["TESTING"] = True

    return {
        "client": app.test_client(),
        "trace_dir": trace_dir,
        "generated_dir": generated_dir
    }


@pytest.fixture
def client(api_environment):

    return api_environment["client"]


# Test 1: Server health
def test_health_check(client):

    response = client.get("/api/health")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "healthy"

    assert data["service"] == "STALETRACE"


# Test 2: List available traces
def test_list_traces(client):

    response = client.get("/api/traces")

    assert response.status_code == 200

    data = response.get_json()

    assert data["total"] == 2

    traces = {
        trace["name"]: trace
        for trace in data["traces"]
    }

    assert traces["original"]["event_count"] == 14

    assert traces["minimized"]["event_count"] == 8


# Tests 3 and 4: Retrieve both traces
@pytest.mark.parametrize(
    "trace_name, expected_events",
    [
        ("original", 14),
        ("minimized", 8)
    ]
)
def test_retrieve_trace(
    client,
    trace_name,
    expected_events
):

    response = client.get(
        f"/api/traces/{trace_name}"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["trace_name"] == trace_name

    assert len(
        data["trace"]["events"]
    ) == expected_events


# Tests 5 and 6: Replay both traces
@pytest.mark.parametrize(
    "trace_name, expected_events",
    [
        ("original", 14),
        ("minimized", 8)
    ]
)
def test_replay_trace(
    client,
    trace_name,
    expected_events
):

    response = client.post(
        f"/api/replay/{trace_name}"
    )

    assert response.status_code == 200

    result = response.get_json()["result"]

    assert result["status"] == "BUG_REPRODUCED"

    assert result["events_processed"] == expected_events

    assert result["violation_count"] == 1

    assert result["bug_report"]["bug_type"] == "STALE_READ"


# Test 7: Delta debugging endpoint
def test_minimize_trace(api_environment):

    client = api_environment["client"]

    original_path = (
        api_environment["trace_dir"]
        / "stale_read.json"
    )

    original_bytes = original_path.read_bytes()

    response = client.post("/api/minimize")

    assert response.status_code == 200

    report = response.get_json()["report"]

    assert report["original_count"] == 14

    assert report["minimized_count"] == 8

    assert report["removed_count"] == 6

    assert report["reduction_percent"] == 42.86

    assert report["failure_preserved"] is True

    assert report["one_minimal"] is True

    assert report["final_outcome"] == "FAIL"

    assert original_path.read_bytes() == original_bytes


# Test 8: Generate regression test
def test_generate_regression(api_environment):

    client = api_environment["client"]

    response = client.post("/api/generate-test")

    assert response.status_code == 200

    report = response.get_json()["report"]

    assert report["status"] == "GENERATED"

    assert report["bug_type"] == "STALE_READ"

    assert report["source_events"] == 8

    output_path = (
        api_environment["generated_dir"]
        / "test_stale_read_regression.py"
    )

    assert output_path.exists()

    source = output_path.read_text(
        encoding="utf-8"
    )

    compile(source, str(output_path), "exec")


# Test 9: Retrieve generated Python code
def test_retrieve_generated_test(client):

    generated = client.post("/api/generate-test")

    assert generated.status_code == 200

    response = client.get("/api/generated-test")

    assert response.status_code == 200

    data = response.get_json()

    assert data["language"] == "python"

    assert data["filename"] == (
        "test_stale_read_regression.py"
    )

    assert "def test_stale_read_regression" in (
        data["source_code"]
    )

    assert data["lines"] == len(
        data["source_code"].splitlines()
    )


# Test 10: Complete regression execution workflow
def test_regression_execution(api_environment):

    client = api_environment["client"]

    generated = client.post("/api/generate-test")

    assert generated.status_code == 200

    test_path = (
        api_environment["generated_dir"]
        / "test_stale_read_regression.py"
    )

    original_bytes = test_path.read_bytes()

    buggy_response = client.post(
        "/api/run-regression/buggy"
    )

    fixed_response = client.post(
        "/api/run-regression/fixed"
    )

    assert buggy_response.status_code == 200

    assert fixed_response.status_code == 200

    buggy = buggy_response.get_json()["result"]

    fixed = fixed_response.get_json()["result"]

    assert buggy["test_outcome"] == "FAILED"

    assert buggy["exit_code"] == 1

    assert buggy["matches_expected"] is True

    assert "AssertionError: STALE_READ:" in buggy["output"]

    assert fixed["test_outcome"] == "PASSED"

    assert fixed["exit_code"] == 0

    assert fixed["matches_expected"] is True

    assert "1 passed" in fixed["output"]

    expected_hash = hashlib.sha256(
        original_bytes
    ).hexdigest()

    assert buggy["test_sha256"] == expected_hash

    assert fixed["test_sha256"] == expected_hash

    assert test_path.read_bytes() == original_bytes


# Test 11: Unknown trace
def test_unknown_trace(client):

    response = client.get("/api/traces/unknown")

    assert response.status_code == 404

    assert response.get_json()["status"] == "error"


# Test 12: Missing original trace
def test_missing_original_trace(api_environment):

    original_path = (
        api_environment["trace_dir"]
        / "stale_read.json"
    )

    original_path.unlink()

    response = api_environment["client"].get(
        "/api/traces/original"
    )

    assert response.status_code == 404


# Test 13: Missing generated test
def test_missing_generated_test(client):

    response = client.get("/api/generated-test")

    assert response.status_code == 404

    assert response.get_json()["status"] == "error"


# Test 14: Execute without generating a test
def test_run_missing_generated_test(client):

    response = client.post(
        "/api/run-regression/buggy"
    )

    assert response.status_code == 404


# Test 15: Unsupported execution mode
def test_unknown_regression_mode(client):

    response = client.post(
        "/api/run-regression/unknown"
    )

    assert response.status_code == 404


# Test 16: Corrupted trace data
def test_corrupted_trace(api_environment):

    trace_path = (
        api_environment["trace_dir"]
        / "stale_read.json"
    )

    trace_path.write_text(
        "{invalid json",
        encoding="utf-8"
    )

    response = api_environment["client"].get(
        "/api/traces/original"
    )

    assert response.status_code == 422

    assert response.get_json()["status"] == "error"


# Test 17: Reject manually modified generated code
def test_modified_generated_test(api_environment):

    client = api_environment["client"]

    generated = client.post("/api/generate-test")

    assert generated.status_code == 200

    test_path = (
        api_environment["generated_dir"]
        / "test_stale_read_regression.py"
    )

    with test_path.open(
        "a",
        encoding="utf-8"
    ) as file:

        file.write("\n# Manually modified code\n")

    response = client.post(
        "/api/run-regression/fixed"
    )

    assert response.status_code == 422

    assert response.get_json()["status"] == "error"


# Test 18: Incorrect HTTP method
def test_method_not_allowed(client):

    response = client.get("/api/minimize")

    assert response.status_code == 405

    assert response.get_json()["status"] == "error"