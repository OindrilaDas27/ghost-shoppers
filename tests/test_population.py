from dataclasses import fields

import numpy as np
import pytest

from ghost_shoppers.config import Config
from ghost_shoppers.population import create_population, percent_of


def test_same_seed_gives_the_same_starting_state(config: Config) -> None:
    first, second = create_population(config, 42), create_population(config, 42)
    for field in fields(first):
        np.testing.assert_array_equal(
            getattr(first, field.name), getattr(second, field.name)
        )


def test_different_seed_gives_different_shoppers(config: Config) -> None:
    first, second = create_population(config, 1), create_population(config, 2)
    assert not np.array_equal(first.budget_paise, second.budget_paise)


def test_values_stay_inside_the_configured_ranges(config: Config) -> None:
    people = create_population(config, 42)
    assert people.budget_paise.min() >= config.shoppers.budget_min_paise
    assert people.budget_paise.max() <= config.shoppers.budget_max_paise
    assert set(people.favourite_category) == set(range(5))
    assert people.price_paise.min() >= config.catalogue.price_min_paise
    assert np.bincount(people.product_category).tolist() == [4] * 5


def test_money_is_whole_paise(config: Config) -> None:
    people = create_population(config, 42)
    for amounts in (people.budget_paise, people.price_paise, people.cost_paise):
        assert np.issubdtype(amounts.dtype, np.integer)


def test_percentages_round_to_the_nearest_paisa() -> None:
    assert percent_of(np.array([100_000, 101, 105]), 90).tolist() == [90_000, 91, 95]


def test_starting_state_cannot_be_changed(config: Config) -> None:
    with pytest.raises(ValueError, match="read-only"):
        create_population(config, 42).stock[0] = 0
