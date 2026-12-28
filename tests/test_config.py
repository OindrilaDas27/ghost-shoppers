from dataclasses import replace

import pytest

from ghost_shoppers.config import Campaign, Config


def test_default_config_matches_the_plan(config: Config) -> None:
    assert (config.simulation.shoppers, config.simulation.days) == (1000, 14)
    assert [c.discount_percent for c in config.campaigns] == [0, 10, 20]
    assert config.campaigns[0].message_days == ()


@pytest.mark.parametrize(
    ("section", "change"),
    [
        ("simulation", {"shoppers": 0}),
        ("shoppers", {"budget_max_paise": 1}),
        ("shoppers", {"budget_min_paise": 100.5}),
        ("catalogue", {"starting_stock": -1}),
        ("messages", {"open_base": 1.5}),
        ("browsing", {"after_open": -0.1}),
    ],
)
def test_bad_values_are_rejected(config: Config, section: str, change: dict) -> None:
    with pytest.raises(ValueError):
        replace(getattr(config, section), **change)


def test_message_day_outside_the_run_is_rejected(config: Config) -> None:
    with pytest.raises(ValueError, match="outside the run"):
        replace(config, campaigns=(Campaign("late", 0, (15,)),))


def test_duplicate_campaign_names_are_rejected(config: Config) -> None:
    with pytest.raises(ValueError, match="unique"):
        replace(config, campaigns=(Campaign("a", 0, ()), Campaign("a", 10, ())))
