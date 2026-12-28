import numpy as np
import pytest

from ghost_shoppers.config import Config
from ghost_shoppers.model import (
    browse_chance,
    buy_chance,
    open_chance,
    unsubscribe_chance,
)


def chance(config: Config, discount: int, price: int, budget: int) -> float:
    return buy_chance(
        np.array([True]),
        np.array([0.5]),
        discount,
        np.array([price]),
        np.array([budget]),
        config.buying,
    )[0]


@pytest.mark.parametrize(
    ("discount", "price", "expected"),
    [(0, 100_000, 0.279), (10, 90_000, 0.395), (20, 80_000, 0.525)],
)
def test_buying_matches_the_worked_examples(
    config: Config, discount: int, price: int, expected: float
) -> None:
    assert chance(config, discount, price, 400_000) == pytest.approx(expected, abs=5e-4)


def test_nobody_buys_what_they_cannot_afford(config: Config) -> None:
    assert chance(config, 20, 80_001, 80_000) == 0
    assert chance(config, 20, 80_000, 80_000) > 0
    assert chance(config, 20, 80_000, 0) == 0


def test_message_chances_match_the_worked_example(config: Config) -> None:
    fatigue = np.array([0.2])
    assert open_chance(fatigue, config.messages)[0] == pytest.approx(0.24)
    assert unsubscribe_chance(fatigue, config.messages)[0] == pytest.approx(0.01)


def test_opening_a_message_makes_browsing_more_likely(config: Config) -> None:
    chances = browse_chance(np.array([False, True]), config.browsing)
    assert chances.tolist() == [0.10, 0.50]
