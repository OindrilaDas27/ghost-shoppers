"""Random numbers. Every stream is identified by the seed and its own number.

Because streams are independent, adding a new one never changes the others.
"""

from enum import IntEnum

import numpy as np


def stream(seed: int, key: int) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(key,)))


class Decision(IntEnum):
    """Stream numbers for daily decisions. Never reuse or renumber."""

    OPEN = 0
    UNSUBSCRIBE = 1
    BROWSE = 2
    USE_FAVOURITE = 3
    PRODUCT = 4
    BUY = 5
    ARRIVAL = 6


class Draws:
    """One number in [0, 1) for each decision, shopper and day.

    Tables are made once and shared by every world. Worlds only read them, so
    what happens in one world can't change the draws used in another.
    """

    def __init__(self, seed: int, shoppers: int, days: int) -> None:
        self._tables = {
            decision: stream(seed, decision).random((shoppers, days))
            for decision in Decision
        }
        for table in self._tables.values():
            table.setflags(write=False)

    def on_day(self, decision: Decision, day: int) -> np.ndarray:
        """Return every shopper's draw for a day, counting days from 1."""
        return self._tables[decision][:, day - 1]
