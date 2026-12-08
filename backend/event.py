from dataclasses import dataclass, asdict
from enum import StrEnum
from typing import Any


class EventType(StrEnum):

    REQUEST_START = "REQUEST_START"
    REQUEST_END = "REQUEST_END"

    CACHE_HIT = "CACHE_HIT"
    CACHE_MISS = "CACHE_MISS"

    DB_READ = "DB_READ"
    DB_UPDATE = "DB_UPDATE"

    CACHE_WRITE = "CACHE_WRITE"
    CACHE_INVALIDATE = "CACHE_INVALIDATE"

    STALE_READ = "STALE_READ"


@dataclass(frozen=True)
class Event:

    sequence: int
    timestamp_ns: int
    request_id: str
    operation: EventType
    product_id: int
    payload: dict[str, Any]

    def to_dict(self):

        data = asdict(self)

        data["operation"] = self.operation.value

        return data