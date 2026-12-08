import json
from copy import deepcopy
from pathlib import Path
from time import perf_counter

from backend.trace_store import TraceStore
from backend.failure_predicate import FailurePredicate, Outcome
from backend.delta_debugger import DeltaDebugger
from backend.replay_engine import ReplayEngine


class TraceMinimizer:

    def minimize_trace(self, input_path, output_path):

        input_path = Path(input_path)
        output_path = Path(output_path)

        if input_path.resolve() == output_path.resolve():
            raise ValueError(
                "Input and output paths must be different"
            )

        start_time = perf_counter()

        # Step 1: Load original trace
        original_trace = TraceStore.load_trace(input_path)

        # Step 2: Identify target failure
        predicate = FailurePredicate(original_trace)

        # Step 3: Minimize execution sequence
        debugger = DeltaDebugger(predicate.evaluate)

        result = debugger.minimize(
            original_trace["events"]
        )

        # Step 4: Build minimized trace
        minimized_trace = deepcopy(original_trace)

        minimized_trace["events"] = result["items"]

        # Remove previously recorded bug report
        minimized_trace["bug_report"] = None

        # Step 5: Verify failure preservation
        outcome = predicate.evaluate(
            minimized_trace["events"]
        )

        if outcome != Outcome.FAIL:
            raise RuntimeError(
                "Minimized trace did not preserve the target failure"
            )

        # Step 6: Generate a fresh bug report
        replay_result = ReplayEngine().replay(
            minimized_trace
        )

        minimized_trace["bug_report"] = (
            replay_result["bug_report"]
        )

        # Step 7: Save minimized trace
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        TraceStore.save_trace(
            minimized_trace,
            output_path
        )

        # Step 8: Reload and independently replay
        saved_trace = TraceStore.load_trace(output_path)

        saved_outcome = predicate.evaluate(
            saved_trace["events"]
        )

        if saved_outcome != Outcome.FAIL:
            raise RuntimeError(
                "Saved trace failed verification"
            )

        elapsed_time = perf_counter() - start_time

        # Step 9: Generate minimization report
        report = {
            key: value
            for key, value in result.items()
            if key != "items"
        }

        report.update({
            "original_trace": str(input_path),
            "minimized_trace": str(output_path),
            "failure_preserved": True,
            "final_outcome": saved_outcome.value,
            "execution_time_ms": round(
                elapsed_time * 1000, 3
            )
        })

        report_path = output_path.with_name(
            f"{output_path.stem}_report.json"
        )

        report_path.write_text(
            json.dumps(report, indent=4),
            encoding="utf-8"
        )

        return report


if __name__ == "__main__":

    base_dir = Path(__file__).resolve().parent.parent

    trace_directory = base_dir / "datasets" / "traces"

    input_path = trace_directory / "stale_read.json"

    output_path = (
        trace_directory / "minimized_stale_read.json"
    )

    minimizer = TraceMinimizer()

    print("\nSTARTING TRACE MINIMIZATION SERVICE")

    report = minimizer.minimize_trace(
        input_path,
        output_path
    )

    print("\nMINIMIZATION REPORT:")
    print(json.dumps(report, indent=4))

    print("\nTRACE MINIMIZATION SUCCESSFUL")