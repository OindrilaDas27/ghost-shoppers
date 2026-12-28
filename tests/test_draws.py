import numpy as np
import pytest

from ghost_shoppers.draws import Decision, Draws


def test_same_key_gives_the_same_draw() -> None:
    first, second = Draws(42, 50, 14), Draws(42, 50, 14)
    for decision in Decision:
        np.testing.assert_array_equal(
            first.on_day(decision, 3), second.on_day(decision, 3)
        )


def test_decisions_and_days_get_different_draws() -> None:
    draws = Draws(42, 50, 14)
    buy = draws.on_day(Decision.BUY, 1)
    assert not np.array_equal(buy, draws.on_day(Decision.OPEN, 1))
    assert not np.array_equal(buy, draws.on_day(Decision.BUY, 2))


def test_adding_shoppers_keeps_existing_draws() -> None:
    small, large = Draws(42, 50, 14), Draws(42, 80, 14)
    np.testing.assert_array_equal(
        small.on_day(Decision.BUY, 14), large.on_day(Decision.BUY, 14)[:50]
    )


def test_draws_cannot_be_changed() -> None:
    with pytest.raises(ValueError, match="read-only"):
        Draws(42, 5, 2).on_day(Decision.BUY, 1)[0] = 0.0
