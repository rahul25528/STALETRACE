import os
import sys
import hashlib
import subprocess

from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from backend.test_generator import RegressionTestGenerator


BASE_DIR = Path(__file__).resolve().parent.parent


class RegressionRunner:

    SERVICE_MODULES = {
        "buggy": "backend.product_service",
        "fixed": "backend.fixed_product_service"
    }

    EXPECTED_OUTCOMES = {
        "buggy": "FAILED",
        "fixed": "PASSED"
    }

    def run(self, trace_path, test_path, mode):

        if mode not in self.SERVICE_MODULES:
            raise ValueError("Unsupported service mode")

        trace_path = Path(trace_path)
        test_path = Path(test_path)

        if not test_path.is_file():
            raise FileNotFoundError(
                "Generated regression test not found"
            )

        original_source = test_path.read_bytes()

        with TemporaryDirectory() as temp_directory:

            isolated_test = (
                Path(temp_directory)
                / "test_stale_read_regression.py"
            )

            RegressionTestGenerator().generate(
                trace_path,
                isolated_test
            )

            generated_source = isolated_test.read_bytes()

            if original_source != generated_source:
                raise ValueError(
                    "Saved test does not match generated source"
                )

            test_hash = hashlib.sha256(
                generated_source
            ).hexdigest()

            environment = os.environ.copy()

            environment["STALETRACE_SERVICE_MODULE"] = (
                self.SERVICE_MODULES[mode]
            )

            environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"

            environment.pop("PYTEST_ADDOPTS", None)

            start_time = perf_counter()

            try:

                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "pytest",
                        str(isolated_test),
                        "-q",
                        "--tb=short",
                        "-p",
                        "no:cacheprovider"
                    ],
                    cwd=BASE_DIR,
                    env=environment,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=60
                )

            except subprocess.TimeoutExpired as error:

                raise RuntimeError(
                    "Regression execution timed out"
                ) from error

            elapsed_time = (
                perf_counter() - start_time
            ) * 1000

            output = result.stdout + result.stderr

            # Interpret Pytest execution result
            if result.returncode == 0:

                outcome = "PASSED"

                message = (
                    "Consistency requirement satisfied"
                )

            elif (
                result.returncode == 1
                and "AssertionError: STALE_READ:" in output
            ):

                outcome = "FAILED"

                message = (
                    "Stale-read consistency violation detected"
                )

            else:

                raise RuntimeError(
                    "Unexpected regression execution error"
                )

            # Remove local file paths from output
            paths_to_hide = [
                str(isolated_test)
            ]

            try:

                paths_to_hide.append(
                    os.path.relpath(
                        isolated_test,
                        BASE_DIR
                    )
                )

            except ValueError:
                pass

            for path in paths_to_hide:

                output = output.replace(
                    path,
                    isolated_test.name
                )

                output = output.replace(
                    path.replace("\\", "/"),
                    isolated_test.name
                )

            output = output.replace(
                str(temp_directory),
                "<temporary-test-directory>"
            )

            output = output.replace(
                str(BASE_DIR),
                "<project-directory>"
            )

            expected = self.EXPECTED_OUTCOMES[mode]

            # Return structured execution results
            return {
                "mode": mode,
                "service_module": self.SERVICE_MODULES[mode],
                "test_outcome": outcome,
                "expected_outcome": expected,
                "matches_expected": outcome == expected,
                "exit_code": result.returncode,
                "execution_time_ms": round(elapsed_time, 3),
                "test_sha256": test_hash,
                "message": message,
                "output": output.strip()
            }