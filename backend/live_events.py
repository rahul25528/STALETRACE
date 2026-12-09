from collections import deque
from copy import deepcopy
from datetime import datetime, timezone
from threading import Lock
from time import monotonic_ns
from uuid import uuid4


class LiveEventStore:

    def __init__(self, capacity=10000):

        if capacity <= 0:
            raise ValueError("Capacity must be positive")

        self.capacity = capacity

        self._events = deque(maxlen=capacity)

        self._lock = Lock()

        self._sequence = 0

        self._stream_id = uuid4().hex

    # ======================================
    # RECORD RUNTIME EVENT
    # ======================================

    def record(
        self,
        request_id,
        operation,
        product_id=None,
        payload=None
    ):

        with self._lock:

            self._sequence += 1

            event = {
                "sequence": self._sequence,

                "request_id": request_id,

                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat(),

                "monotonic_ns": monotonic_ns(),

                "operation": operation,

                "product_id": product_id,

                "payload": deepcopy(
                    payload or {}
                )
            }

            self._events.append(event)

            return deepcopy(event)

    # ======================================
    # RETRIEVE RECORDED EVENTS
    # ======================================

    def read(self, after=0, limit=100):

        if after < 0:
            raise ValueError("Invalid sequence")

        if not 1 <= limit <= 1000:
            raise ValueError(
                "Limit must be between 1 and 1000"
            )

        with self._lock:

            oldest = (
                self._events[0]["sequence"]
                if self._events
                else self._sequence + 1
            )

            events = [
                event
                for event in self._events
                if event["sequence"] > after
            ][:limit]

            next_after = (
                events[-1]["sequence"]
                if events
                else after
            )

            return {
                "stream_id": self._stream_id,

                "events": deepcopy(events),

                "returned": len(events),

                "next_after": next_after,

                "oldest_sequence": oldest,

                "latest_sequence": self._sequence,

                "missed_events": max(
                    0,
                    oldest - after - 1
                ),

                "has_more": (
                    next_after < self._sequence
                ),

                "cursor_ahead": (
                    after > self._sequence
                )
            }

    # ======================================
    # EVENT STATISTICS
    # ======================================

    def get_stats(self):

        with self._lock:

            return {
                "stream_id": self._stream_id,

                "capacity": self.capacity,

                "total_recorded": self._sequence,

                "retained_events": len(
                    self._events
                ),

                "discarded_events": (
                    self._sequence -
                    len(self._events)
                )
            }