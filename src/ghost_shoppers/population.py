"""Creates the shoppers and products that every world starts with."""

from dataclasses import dataclass, fields

import numpy as np

from ghost_shoppers.config import Config
from ghost_shoppers.draws import stream

# Stream numbers for creating the starting state. Never reuse or renumber.
BUDGET, FAVOURITE, SENSITIVITY, FATIGUE, PRICE = 100, 101, 102, 103, 104


@dataclass(frozen=True)
class Population:
    """Read-only starting state. Shoppers and products are array positions."""

    budget_paise: np.ndarray
    favourite_category: np.ndarray
    sensitivity: np.ndarray
    fatigue_per_message: np.ndarray
    product_category: np.ndarray
    price_paise: np.ndarray
    cost_paise: np.ndarray
    stock: np.ndarray

    def __post_init__(self) -> None:
        for field in fields(self):
            getattr(self, field.name).setflags(write=False)


def percent_of(paise: np.ndarray, percent: int) -> np.ndarray:
    """Return a percentage of an amount, rounded to the nearest paisa."""
    return (paise * percent + 50) // 100


def create_population(config: Config, seed: int) -> Population:
    people, goods = config.shoppers, config.catalogue
    count = config.simulation.shoppers
    products = goods.categories * goods.products_per_category
    price = stream(seed, PRICE).integers(
        goods.price_min_paise, goods.price_max_paise, products, endpoint=True
    )
    return Population(
        budget_paise=stream(seed, BUDGET).integers(
            people.budget_min_paise, people.budget_max_paise, count, endpoint=True
        ),
        favourite_category=stream(seed, FAVOURITE).integers(
            goods.categories, size=count
        ),
        sensitivity=stream(seed, SENSITIVITY).uniform(
            people.sensitivity_min, people.sensitivity_max, count
        ),
        fatigue_per_message=stream(seed, FATIGUE).uniform(
            people.fatigue_per_message_min, people.fatigue_per_message_max, count
        ),
        product_category=np.arange(products) // goods.products_per_category,
        price_paise=price,
        cost_paise=percent_of(price, goods.cost_percent),
        stock=np.full(products, goods.starting_stock, dtype=np.int64),
    )
