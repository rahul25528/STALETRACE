from backend.failure_predicate import Outcome


class DeltaDebugger:

    def __init__(self, test_function):

        self.test_function = test_function

    def minimize(self, items):

        current = list(items)

        original_count = len(current)

        attempts = 0

        outcomes = {
            "PASS": 0,
            "FAIL": 0,
            "UNRESOLVED": 0
        }

        # Evaluate a candidate and record statistics
        def evaluate(candidate):

            nonlocal attempts

            outcome = Outcome(
                self.test_function(list(candidate))
            )

            attempts += 1

            outcomes[outcome.value] += 1

            return outcome

        # Original sequence must reproduce the failure
        if evaluate(current) != Outcome.FAIL:

            raise ValueError(
                "Original sequence must reproduce the failure"
            )

        # Handle cases where no events are required
        if current and evaluate([]) == Outcome.FAIL:

            current = []

        granularity = 2

        # DDMin algorithm
        while len(current) >= 2:

            length = len(current)

            granularity = min(
                granularity,
                length
            )

            reduced = False

            # Partition into groups
            for i in range(granularity):

                start = i * length // granularity

                end = (
                    (i + 1) * length // granularity
                )

                # Remove the selected partition
                complement = (
                    current[:start]
                    + current[end:]
                )

                outcome = evaluate(complement)

                # Accept only failure-preserving reductions
                if outcome == Outcome.FAIL:

                    current = complement

                    granularity = max(
                        2,
                        granularity - 1
                    )

                    reduced = True

                    break

            # Restart after successful reduction
            if reduced:

                continue

            # Cannot partition into smaller groups
            if granularity >= len(current):

                break

            # Increase granularity
            granularity = min(
                len(current),
                granularity * 2
            )

        # Independently verify 1-minimality
        one_minimal = True

        for i in range(len(current)):

            candidate = (
                current[:i]
                + current[i + 1:]
            )

            if evaluate(candidate) == Outcome.FAIL:

                one_minimal = False

        if not one_minimal:

            raise RuntimeError(
                "1-minimality verification failed"
            )

        minimized_count = len(current)

        removed_count = (
            original_count - minimized_count
        )

        reduction_percent = (
            removed_count / original_count * 100
            if original_count > 0
            else 0.0
        )

        return {
            "items": current,

            "original_count": original_count,

            "minimized_count": minimized_count,

            "removed_count": removed_count,

            "reduction_percent": round(
                reduction_percent,
                2
            ),

            "attempts": attempts,

            "outcomes": outcomes,

            "one_minimal": one_minimal
        }
if __name__ == "__main__":

    import json

    from pathlib import Path

    from backend.trace_store import TraceStore

    from backend.failure_predicate import (
        FailurePredicate
    )

    base_dir = Path(__file__).resolve().parent.parent

    trace_path = (
        base_dir
        / "datasets"
        / "traces"
        / "stale_read.json"
    )

    trace = TraceStore.load_trace(trace_path)

    predicate = FailurePredicate(trace)

    debugger = DeltaDebugger(
        predicate.evaluate
    )

    print("\nSTARTING DELTA DEBUGGING")

    result = debugger.minimize(
        trace["events"]
    )

    print("\nMINIMIZATION STATISTICS:")

    statistics = {
        key: value
        for key, value in result.items()
        if key != "items"
    }

    print(
        json.dumps(
            statistics,
            indent=4
        )
    )

    print("\nMINIMIZED EXECUTION SEQUENCE:")

    for event in result["items"]:

        print(
            f"{event['sequence']:02d} | "
            f"{event['request_id']:10s} | "
            f"{event['operation']:18s} | "
            f"Product {event['product_id']}"
        )

    print(
        "\nFinal failure outcome:",
        predicate.evaluate(result["items"])
    )