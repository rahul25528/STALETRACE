from copy import deepcopy
from dataclasses import dataclass
from enum import StrEnum

from backend.replay_engine import (
    ReplayEngine,
    ReplayError
)

from backend.trace_store import TraceStore


class Outcome(StrEnum):

    PASS = "PASS"
    FAIL = "FAIL"
    UNRESOLVED = "UNRESOLVED"


@dataclass(frozen=True)
class FailureSignature:

    bug_type: str
    request_id: str
    product_id: int
    sequence: int

    observed_version: int
    expected_version: int

    observed_price: str
    expected_price: str

    @classmethod
    def from_violation(cls, violation):

        report = violation["report"]

        return cls(
            bug_type=report["bug_type"],

            request_id=violation["request_id"],

            product_id=report["product_id"],

            sequence=violation["sequence"],

            observed_version=report["observed"]["version"],

            expected_version=report["expected"]["version"],

            observed_price=report["observed"]["price"],

            expected_price=report["expected"]["price"]
        )


class FailurePredicate:

    def __init__(self, original_trace):

        TraceStore.validate_trace(original_trace)

        self._original_trace = deepcopy(
            original_trace
        )

        self._engine = ReplayEngine()

        # Independently replay the original execution
        original_result = self._engine.replay(
            self._original_trace
        )

        violations = original_result["violations"]

        if not violations:

            raise ValueError(
                "Original trace does not reproduce a bug"
            )

        # Select the first reproduced failure
        self.target = FailureSignature.from_violation(
            violations[0]
        )

    def evaluate(self, candidate_events):

        # Construct an isolated candidate trace
        candidate_trace = deepcopy(
            self._original_trace
        )

        candidate_trace["events"] = deepcopy(
            candidate_events
        )

        # Never rely on the original saved bug report
        candidate_trace["bug_report"] = None

        # Validate the candidate structure
        try:

            TraceStore.validate_trace(
                candidate_trace
            )

        except ValueError:

            return Outcome.UNRESOLVED

        # Execute the candidate trace
        try:

            result = self._engine.replay(
                candidate_trace
            )

        except ReplayError:

            return Outcome.UNRESOLVED

        # Check whether the original failure survives
        for violation in result["violations"]:

            signature = FailureSignature.from_violation(
                violation
            )

            if signature == self.target:

                return Outcome.FAIL

        return Outcome.PASS

if __name__ == "__main__":

    from pathlib import Path
    from dataclasses import asdict
    import json

    base_dir = Path(__file__).resolve().parent.parent

    trace_path = (
        base_dir
        / "datasets"
        / "traces"
        / "stale_read.json"
    )

    trace = TraceStore.load_trace(trace_path)

    predicate = FailurePredicate(trace)

    events = trace["events"]

    print("\nTARGET FAILURE SIGNATURE:")

    print(
        json.dumps(
            asdict(predicate.target),
            indent=4
        )
    )

    # Experiment 1: Original trace
    print("\nEXPERIMENT 1: ORIGINAL TRACE")

    print("Events:", len(events))

    print("Outcome:", predicate.evaluate(events))

    # Experiment 2: Remove diagnostic events
    no_diagnostics = [
        event
        for event in events
        if event["request_id"] != "DETECTOR"
    ]

    print("\nEXPERIMENT 2: REMOVE DIAGNOSTICS")

    print("Events:", len(no_diagnostics))

    print(
        "Outcome:",
        predicate.evaluate(no_diagnostics)
    )

    # Experiment 3: Remove administrator request
    no_writer = [
        event
        for event in events
        if event["request_id"] != "B"
    ]

    print("\nEXPERIMENT 3: REMOVE ADMIN REQUEST")

    print("Events:", len(no_writer))

    print(
        "Outcome:",
        predicate.evaluate(no_writer)
    )

    # Experiment 4: Remove required database read
    no_db_read = [
        event
        for event in events
        if not (
            event["request_id"] == "A"
            and event["operation"] == "DB_READ"
        )
    ]

    print("\nEXPERIMENT 4: REMOVE REQUIRED DB_READ")

    print("Events:", len(no_db_read))

    print(
        "Outcome:",
        predicate.evaluate(no_db_read)
    )