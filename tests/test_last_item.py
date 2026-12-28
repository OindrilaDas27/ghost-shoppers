from dataclasses import replace

import numpy as np
import pytest

from ghost_shoppers.config import Campaign, Config
from ghost_shoppers.draws import Decision, Draws
from ghost_shoppers.events import EventType
from ghost_shoppers.world import run_worlds


@pytest.mark.parametrize("seed", range(5))
def test_first_to_arrive_gets_the_last_item(config: Config, seed: int) -> None:
    """Three shoppers are certain to want the only unit of the only product."""
    crowded = replace(
        config,
        simulation=replace(config.simulation, shoppers=3, days=1),
        catalogue=replace(
            config.catalogue, categories=1, products_per_category=1, starting_stock=1
        ),
        shoppers=replace(config.shoppers, budget_min_paise=1_000_000),
        browsing=replace(config.browsing, base=1.0),
        buying=replace(config.buying, base_score=100.0),
        campaigns=(Campaign("only", 0, ()),),
    )
    result = run_worlds(crowded, seed)["only"]
    arrival = np.argsort(Draws(seed, 3, 1).on_day(Decision.ARRIVAL, 1)).tolist()

    attempts = [e for e in result.events if e.type is not EventType.BROWSED]
    assert [e.shopper for e in attempts] == arrival
    assert [e.type for e in attempts] == [
        EventType.ORDERED,
        EventType.STOCKOUT,
        EventType.STOCKOUT,
    ]
    assert result.stock_left.tolist() == [0]
    assert (result.budget_left == 1_000_000).tolist().count(True) == 2
