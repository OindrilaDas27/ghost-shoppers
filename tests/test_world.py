from collections import Counter
from dataclasses import FrozenInstanceError, replace

import numpy as np
import pytest

from ghost_shoppers.config import Campaign, Config
from ghost_shoppers.events import EventType
from ghost_shoppers.population import create_population
from ghost_shoppers.world import WorldResult, run_worlds


def with_stock(config: Config, units: int) -> Config:
    return replace(config, catalogue=replace(config.catalogue, starting_stock=units))


def without_world_id(result: WorldResult) -> list:
    return [replace(event, world_id="") for event in result.events]


def test_same_seed_gives_identical_results(config: Config) -> None:
    first, second = run_worlds(config, 42), run_worlds(config, 42)
    for name in first:
        assert first[name].events == second[name].events


def test_different_seed_gives_different_results(config: Config) -> None:
    first, second = run_worlds(config, 1), run_worlds(config, 2)
    assert first["20% off"].events != second["20% off"].events


def test_worlds_with_the_same_campaign_match_exactly(config: Config) -> None:
    days = (1, 4, 7)
    twins = (Campaign("a", 20, days), Campaign("other", 0, ()), Campaign("b", 20, days))
    # Tight stock makes the last-item rule part of the comparison.
    results = run_worlds(replace(with_stock(config, 3), campaigns=twins), 42)
    assert len(results["a"].events) > 0
    assert without_world_id(results["a"]) == without_world_id(results["b"])


def test_the_order_worlds_run_in_does_not_matter(config: Config) -> None:
    backwards = replace(config, campaigns=config.campaigns[::-1])
    first, second = run_worlds(config, 42), run_worlds(backwards, 42)
    for name in first:
        assert first[name].events == second[name].events


@pytest.mark.parametrize("units", [1, 30])
def test_stock_never_goes_negative(config: Config, units: int) -> None:
    for result in run_worlds(with_stock(config, units), 42).values():
        stock = Counter({product: units for product in range(20)})
        for event in result.events:
            if event.type is EventType.ORDERED:
                stock[event.product] -= 1
                assert stock[event.product] >= 0
            elif event.type is EventType.STOCKOUT:
                assert stock[event.product] == 0
        assert [stock[p] for p in range(20)] == result.stock_left.tolist()


def test_nobody_spends_more_than_their_budget(config: Config) -> None:
    start = create_population(config, 42).budget_paise
    for result in run_worlds(config, 42).values():
        spent = np.zeros(len(start), dtype=np.int64)
        for event in result.events:
            spent[event.shopper] += event.paid_paise or 0
        assert (spent <= start).all()
        np.testing.assert_array_equal(start - spent, result.budget_left)


def test_no_messages_after_unsubscribing(config: Config) -> None:
    gone = set()
    for event in run_worlds(config, 42)["20% off"].events:
        if event.type is EventType.MESSAGE_SENT:
            assert event.shopper not in gone
        if event.type is EventType.UNSUBSCRIBED:
            gone.add(event.shopper)
    assert gone


def test_no_campaign_sends_no_messages(config: Config) -> None:
    types = {event.type for event in run_worlds(config, 42)["No campaign"].events}
    assert types <= {EventType.BROWSED, EventType.ORDERED, EventType.STOCKOUT}


def test_events_cannot_be_changed(config: Config) -> None:
    event = run_worlds(config, 42)["No campaign"].events[0]
    with pytest.raises(FrozenInstanceError):
        event.day = 2
