import json

from copy import deepcopy
from decimal import Decimal
from pathlib import Path

from backend.event import EventType
from backend.lru_cache import LRUCache
from backend.detector import StaleDataDetector
from backend.trace_store import TraceStore


class ReplayError(ValueError):
    pass


class ReplayEngine:

    def replay(self, trace):

        TraceStore.validate_trace(trace)

        initial_state = trace["initial_state"]

        # Reconstruct an independent database
        database = {
            product["product_id"]: deepcopy(product)
            for product in initial_state["products"]
        }

        # Current MVP supports an initially empty cache
        if initial_state["cache_entries"]:
            raise ReplayError(
                "Non-empty initial cache is not supported"
            )

        cache = LRUCache(
            capacity=initial_state["cache_capacity"]
        )

        detector = StaleDataDetector()

        requests = {}
        violations = []

        for event in trace["events"]:

            operation = EventType(event["operation"])

            request_id = event["request_id"]

            product_id = event["product_id"]

            payload = event["payload"]

            request_key = (request_id, product_id)

            # Recorded diagnostic events are not
            # used as evidence of a reproduced bug.
            if operation == EventType.STALE_READ:
                continue

            if (
                operation == EventType.DB_READ
                and payload.get("role") == "reference"
            ):
                continue

            if product_id not in database:
                raise ReplayError("Unknown product")

            # 1. Start a request
            if operation == EventType.REQUEST_START:

                if request_key in requests:
                    raise ReplayError(
                        "Request already active"
                    )

                action = payload.get("action")

                if action not in ("FETCH", "UPDATE_PRICE"):
                    raise ReplayError("Unknown request action")

                requests[request_key] = {
                    "action": action,

                    # Expected committed state at request start
                    "expected": deepcopy(
                        database[product_id]
                    ),

                    "db_read": None,
                    "result": None,
                    "did_update": False
                }

                continue

            # Remaining operations require an active request
            if request_key not in requests:
                raise ReplayError(
                    f"No active request: {request_id}"
                )

            request = requests[request_key]

            # 2. Execute a cache lookup
            if operation in (
                EventType.CACHE_HIT,
                EventType.CACHE_MISS
            ):

                if request["action"] != "FETCH":
                    raise ReplayError(
                        "Invalid cache lookup"
                    )

                result = cache.get(product_id)

                actual_hit = result is not None

                recorded_hit = (
                    operation == EventType.CACHE_HIT
                )

                if actual_hit != recorded_hit:
                    raise ReplayError(
                        "Cache lookup outcome does not match"
                    )

                request["result"] = result

            # 3. Read reconstructed database
            elif operation == EventType.DB_READ:

                if request["action"] != "FETCH":
                    raise ReplayError("Invalid DB read")

                product = deepcopy(
                    database[product_id]
                )

                request["db_read"] = product

                request["result"] = product

            # 4. Execute database update
            elif operation == EventType.DB_UPDATE:

                if request["action"] != "UPDATE_PRICE":
                    raise ReplayError("Invalid DB update")

                if "new_price" not in payload:
                    raise ReplayError("Missing update price")

                new_price = Decimal(
                    str(payload["new_price"])
                )

                database[product_id]["price"] = (
                    format(new_price, ".2f")
                )

                database[product_id]["version"] += 1

                request["did_update"] = True

            # 5. Invalidate cache
            elif operation == EventType.CACHE_INVALIDATE:

                if request["action"] != "UPDATE_PRICE":
                    raise ReplayError(
                        "Invalid cache invalidation"
                    )

                cache.delete(product_id)

            # 6. Write previously read data into cache
            elif operation == EventType.CACHE_WRITE:

                if request["action"] != "FETCH":
                    raise ReplayError("Invalid cache write")

                product = request["db_read"]

                if product is None:
                    raise ReplayError(
                        "Cache write requires prior DB_READ"
                    )

                cache.put(product_id, product)

            # 7. Complete request and check consistency
            elif operation == EventType.REQUEST_END:

                if request["action"] == "FETCH":

                    observed = request["result"]

                    if observed is None:
                        raise ReplayError(
                            "Request has no product result"
                        )

                    report = detector.detect(
                        observed=observed,
                        expected=request["expected"]
                    )

                    if report is not None:

                        violations.append({
                            "request_id": request_id,
                            "sequence": event["sequence"],
                            "report": report
                        })

                elif not request["did_update"]:

                    raise ReplayError(
                        "Update request has no DB_UPDATE"
                    )

                del requests[request_key]

            else:

                raise ReplayError(
                    f"Unsupported operation: {operation}"
                )

        # Construct independently calculated replay result
        return {
            "status": (
                "BUG_REPRODUCED"
                if violations
                else "NO_BUG"
            ),

            "events_processed": len(trace["events"]),

            "violation_count": len(violations),

            "violations": violations,

            "bug_report": (
                violations[0]["report"]
                if violations
                else None
            ),

            "final_state": {
                "products": list(database.values()),
                "cache_keys": cache.get_keys()
            },

            "cache_stats": cache.get_stats()
        }


if __name__ == "__main__":

    base_dir = Path(__file__).resolve().parent.parent

    trace_path = (
        base_dir
        / "datasets"
        / "traces"
        / "stale_read.json"
    )

    trace = TraceStore.load_trace(trace_path)

    print("\nEXECUTION TRACE LOADED")

    print("Recorded events:", len(trace["events"]))

    engine = ReplayEngine()

    result = engine.replay(trace)

    print("\nREPLAY RESULT:")

    print(json.dumps(result, indent=4))

    print(
        "\nOriginal and replayed reports match:",
        result["bug_report"] == trace["bug_report"]
    )

    print(
        "Replay status:",
        result["status"]
    )