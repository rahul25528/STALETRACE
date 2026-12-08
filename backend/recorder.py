import json

from copy import deepcopy
from decimal import Decimal
from threading import Lock
from time import time_ns

from backend.event import Event, EventType


class EventRecorder:

    def __init__(self):

        self._events = []
        self._sequence = 0
        self._lock = Lock()

    @staticmethod
    def _json_default(value):

        if isinstance(value, Decimal):
            return str(value)

        raise TypeError(
            f"Unsupported payload type: "
            f"{type(value).__name__}"
        )

    def record(
        self,
        request_id,
        operation,
        product_id,
        payload=None
    ):

        operation = EventType(operation)

        if payload is None:
            payload = {}

        if not isinstance(payload, dict):
            raise TypeError("Payload must be a dictionary")

        # Convert payload into JSON-compatible data
        normalized_payload = json.loads(
            json.dumps(
                payload,
                default=self._json_default,
                allow_nan=False
            )
        )

        with self._lock:

            self._sequence += 1

            event = Event(
                sequence=self._sequence,
                timestamp_ns=time_ns(),
                request_id=request_id,
                operation=operation,
                product_id=product_id,
                payload=normalized_payload
            )

            self._events.append(event)

            return deepcopy(event)

    def get_events(self):

        with self._lock:

            return deepcopy(self._events)

    def to_list(self):

        with self._lock:

            return [
                event.to_dict()
                for event in self._events
            ]

    def count(self):

        with self._lock:

            return len(self._events)

if __name__ == "__main__":

    recorder = EventRecorder()

    recorder.record(
        request_id="A",
        operation=EventType.CACHE_MISS,
        product_id=1
    )

    recorder.record(
        request_id="A",
        operation=EventType.DB_READ,
        product_id=1,
        payload={
            "price": Decimal("50000.00"),
            "version": 11
        }
    )

    recorder.record(
        request_id="B",
        operation=EventType.DB_UPDATE,
        product_id=1,
        payload={
            "price": Decimal("40000.00"),
            "version": 12
        }
    )

    print("\nRECORDED EVENTS:\n")

    print(
        json.dumps(
            recorder.to_list(),
            indent=4
        )
    )

    print("\nTotal events:", recorder.count())