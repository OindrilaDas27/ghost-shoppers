"""Immutable records of everything that happens in a world."""

from dataclasses import dataclass
from enum import StrEnum


class EventType(StrEnum):
    MESSAGE_SENT = "message_sent"
    OPENED = "opened"
    IGNORED = "ignored"
    UNSUBSCRIBED = "unsubscribed"
    BROWSED = "browsed"
    ORDERED = "ordered"
    STOCKOUT = "stockout"


@dataclass(frozen=True, slots=True)
class Event:
    world_id: str
    seq: int
    day: int
    shopper: int
    type: EventType
    product: int | None = None
    paid_paise: int | None = None
    cost_paise: int | None = None
