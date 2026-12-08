import json

from pathlib import Path
from tempfile import NamedTemporaryFile

from backend.event import EventType


class TraceStore:

    SCHEMA_VERSION = 1

    @classmethod
    def validate_trace(cls, trace):

        if not isinstance(trace, dict):
            raise ValueError("Trace must be a dictionary")

        required_fields = {
            "schema_version",
            "initial_state",
            "events",
            "bug_report"
        }

        missing_fields = required_fields - trace.keys()

        if missing_fields:
            raise ValueError(
                f"Missing trace fields: {missing_fields}"
            )

        if trace["schema_version"] != cls.SCHEMA_VERSION:
            raise ValueError("Unsupported schema version")

        initial_state = trace["initial_state"]

        if not isinstance(initial_state, dict):
            raise ValueError("Invalid initial state")

        if not isinstance(initial_state.get("products"), list):
            raise ValueError("Invalid product list")

        capacity = initial_state.get("cache_capacity")

        if type(capacity) is not int or capacity <= 0:
            raise ValueError("Invalid cache capacity")

        if not isinstance(
            initial_state.get("cache_entries"), list
        ):
            raise ValueError("Invalid cache entries")

        events = trace["events"]

        if not isinstance(events, list):
            raise ValueError("Events must be a list")

        previous_sequence = 0

        for event in events:

            if not isinstance(event, dict):
                raise ValueError("Invalid event")

            sequence = event.get("sequence")

            if (
                type(sequence) is not int
                or sequence <= previous_sequence
            ):
                raise ValueError("Invalid event sequence")

            previous_sequence = sequence

            # Validate supported operation
            EventType(event.get("operation"))

            if not isinstance(event.get("payload"), dict):
                raise ValueError("Invalid event payload")

            request_id = event.get("request_id")

            if not isinstance(request_id, str) or not request_id:
                raise ValueError("Invalid request ID")

            product_id = event.get("product_id")

            if type(product_id) is not int or product_id <= 0:
                raise ValueError("Invalid product ID")

            timestamp = event.get("timestamp_ns")

            if type(timestamp) is not int or timestamp < 0:
                raise ValueError("Invalid timestamp")

        report = trace["bug_report"]

        if report is not None and not isinstance(report, dict):
            raise ValueError("Invalid bug report")

        return True

    @classmethod
    def save_trace(cls, trace, file_path):

        cls.validate_trace(trace)

        path = Path(file_path)

        # Convert trace into JSON
        content = json.dumps(
            trace,
            indent=4,
            ensure_ascii=False,
            allow_nan=False
        )

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temp_path = None

        try:

            # Write into a temporary file first
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=path.parent,
                delete=False
            ) as temp_file:

                temp_path = Path(temp_file.name)

                temp_file.write(content)

            # Replace the destination after writing succeeds
            temp_path.replace(path)

        finally:

            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

        return path

    @classmethod
    def load_trace(cls, file_path):

        path = Path(file_path)

        with path.open(
            mode="r",
            encoding="utf-8"
        ) as file:

            trace = json.load(file)

        cls.validate_trace(trace)

        return trace

if __name__ == "__main__":

    from backend.race_simulator import (
        run_recorded_simulation
    )

    # Execute the actual race condition
    trace = run_recorded_simulation()

    base_dir = Path(__file__).resolve().parent.parent

    file_path = (
        base_dir
        / "datasets"
        / "traces"
        / "stale_read.json"
    )

    # Save execution trace
    saved_path = TraceStore.save_trace(
        trace,
        file_path
    )

    print("\nTRACE SAVED SUCCESSFULLY")

    print("File:", saved_path)

    print(
        "File size:",
        saved_path.stat().st_size,
        "bytes"
    )

    # Load saved trace
    loaded_trace = TraceStore.load_trace(saved_path)

    print("\nTRACE LOADED SUCCESSFULLY")

    print(
        "Schema version:",
        loaded_trace["schema_version"]
    )

    print(
        "Total events:",
        len(loaded_trace["events"])
    )

    print(
        "Bug type:",
        loaded_trace["bug_report"]["bug_type"]
        if loaded_trace["bug_report"]
        else "No bug"
    )

    print(
        "Original and loaded traces match:",
        trace == loaded_trace
    )