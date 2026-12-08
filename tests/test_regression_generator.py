import os
import subprocess
import sys
from pathlib import Path
from decimal import Decimal

import pytest

from backend.test_generator import RegressionTestGenerator
from backend.trace_store import TraceStore


BASE_DIR = Path(__file__).resolve().parent.parent

TRACE_DIR = BASE_DIR / "datasets" / "traces"

MINIMIZED_TRACE = TRACE_DIR / "minimized_stale_read.json"

ORIGINAL_TRACE = TRACE_DIR / "stale_read.json"


@pytest.fixture
def generator():

    return RegressionTestGenerator()


# Test 1: Extract correct test data
def test_extract_regression_data(generator):

    trace = TraceStore.load_trace(MINIMIZED_TRACE)

    data = generator.extract_test_data(trace)

    assert data["product_id"] == 1

    assert Decimal(str(data["expected_price"])) == Decimal(
        data["new_price"]
    )

    assert data["expected_version"] == (
        data["initial_product"]["version"] + 1
    )

    assert data["cache_capacity"] > 0


# Test 2: Generate valid Python source code
def test_generate_regression_file(generator, tmp_path):

    output = tmp_path / "generated" / "test_regression.py"

    original_bytes = MINIMIZED_TRACE.read_bytes()

    report = generator.generate(
        MINIMIZED_TRACE,
        output
    )

    assert output.exists()

    assert report["status"] == "GENERATED"

    assert report["bug_type"] == "STALE_READ"

    assert report["source_events"] == 8

    source = output.read_text(encoding="utf-8")

    assert report["generated_lines"] == len(
        source.splitlines()
    )

    compile(source, str(output), "exec")

    assert MINIMIZED_TRACE.read_bytes() == original_bytes


# Test 3: Deterministic code generation
def test_deterministic_generation(generator, tmp_path):

    first = tmp_path / "test_first.py"

    second = tmp_path / "test_second.py"

    generator.generate(MINIMIZED_TRACE, first)

    generator.generate(MINIMIZED_TRACE, second)

    assert first.read_bytes() == second.read_bytes()


# Test 4: Reject unsupported execution patterns
def test_reject_unsupported_trace(generator, tmp_path):

    output = tmp_path / "test_unsupported.py"

    with pytest.raises(
        ValueError,
        match="Unsupported regression trace pattern"
    ):

        generator.generate(
            ORIGINAL_TRACE,
            output
        )

    assert not output.exists()


# Tests 5 and 6:
# Execute the generated test against both services
@pytest.mark.parametrize(
    "service_module, expected_exit_code, expected_message",
    [
        (
            "backend.product_service",
            1,
            "STALE_READ: Customer received outdated data"
        ),
        (
            "backend.fixed_product_service",
            0,
            "1 passed"
        )
    ]
)
def test_generated_regression_execution(
    generator,
    tmp_path,
    service_module,
    expected_exit_code,
    expected_message
):

    output = tmp_path / "test_generated_regression.py"

    generator.generate(
        MINIMIZED_TRACE,
        output
    )

    original_bytes = output.read_bytes()

    environment = os.environ.copy()

    environment["STALETRACE_SERVICE_MODULE"] = (
        service_module
    )

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(output),
            "-q"
        ],
        cwd=BASE_DIR,
        env=environment,
        capture_output=True,
        text=True,
        timeout=60
    )

    combined_output = result.stdout + result.stderr

    assert result.returncode == expected_exit_code, (
        combined_output
    )

    assert expected_message in combined_output

    assert output.read_bytes() == original_bytes