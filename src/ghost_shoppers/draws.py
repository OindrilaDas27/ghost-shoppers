"""Random numbers. Every stream is identified by the seed and its own number.

Because streams are independent, adding a new one never changes the others.
"""

import numpy as np


def stream(seed: int, key: int) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(key,)))
