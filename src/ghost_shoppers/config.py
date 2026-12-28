"""Loads and checks the model assumptions in default.toml."""

import tomllib
from dataclasses import dataclass
from importlib.resources import files


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _require_whole(name: str, value: object, minimum: int) -> None:
    is_whole = isinstance(value, int) and not isinstance(value, bool)
    _require(
        is_whole and value >= minimum,
        f"{name} must be a whole number of at least {minimum}, got {value!r}",
    )


def _require_chance(name: str, value: float) -> None:
    _require(0 <= value <= 1, f"{name} must be between 0 and 1, got {value!r}")


@dataclass(frozen=True)
class Simulation:
    shoppers: int
    days: int

    def __post_init__(self) -> None:
        _require_whole("shoppers", self.shoppers, 1)
        _require_whole("days", self.days, 1)


@dataclass(frozen=True)
class Shoppers:
    budget_min_paise: int
    budget_max_paise: int
    sensitivity_min: float
    sensitivity_max: float
    fatigue_per_message_min: float
    fatigue_per_message_max: float

    def __post_init__(self) -> None:
        _require_whole("budget_min_paise", self.budget_min_paise, 0)
        _require_whole("budget_max_paise", self.budget_max_paise, self.budget_min_paise)
        _require(
            0 <= self.sensitivity_min <= self.sensitivity_max,
            "sensitivity range must start at 0 or more and not run backwards",
        )
        _require(
            0 <= self.fatigue_per_message_min <= self.fatigue_per_message_max <= 1,
            "fatigue range must stay between 0 and 1 and not run backwards",
        )


@dataclass(frozen=True)
class Catalogue:
    categories: int
    products_per_category: int
    price_min_paise: int
    price_max_paise: int
    cost_percent: int
    starting_stock: int

    def __post_init__(self) -> None:
        _require_whole("categories", self.categories, 1)
        _require_whole("products_per_category", self.products_per_category, 1)
        _require_whole("price_min_paise", self.price_min_paise, 1)
        _require_whole("price_max_paise", self.price_max_paise, self.price_min_paise)
        _require_whole("cost_percent", self.cost_percent, 0)
        _require_whole("starting_stock", self.starting_stock, 1)


@dataclass(frozen=True)
class Messages:
    open_base: float
    unsubscribe_base: float
    fatigue_kept_per_day: float

    def __post_init__(self) -> None:
        for name, value in vars(self).items():
            _require_chance(name, value)


@dataclass(frozen=True)
class Browsing:
    base: float
    after_open: float
    favourite_share: float

    def __post_init__(self) -> None:
        for name, value in vars(self).items():
            _require_chance(name, value)


@dataclass(frozen=True)
class Buying:
    base_score: float
    favourite_bonus: float
    price_weight: float


@dataclass(frozen=True)
class Campaign:
    name: str
    discount_percent: int
    message_days: tuple[int, ...]

    def __post_init__(self) -> None:
        _require_whole("discount_percent", self.discount_percent, 0)
        _require(self.discount_percent <= 100, "discount_percent can't exceed 100")


@dataclass(frozen=True)
class Config:
    simulation: Simulation
    shoppers: Shoppers
    catalogue: Catalogue
    messages: Messages
    browsing: Browsing
    buying: Buying
    campaigns: tuple[Campaign, ...]

    def __post_init__(self) -> None:
        names = [campaign.name for campaign in self.campaigns]
        _require(len(names) > 0, "at least one campaign is needed")
        _require(len(set(names)) == len(names), "campaign names must be unique")
        for campaign in self.campaigns:
            for day in campaign.message_days:
                _require(
                    1 <= day <= self.simulation.days,
                    f"{campaign.name}: message day {day} is outside the run",
                )


def parse_config(text: str) -> Config:
    raw = tomllib.loads(text)
    campaigns = tuple(
        Campaign(**{**entry, "message_days": tuple(entry["message_days"])})
        for entry in raw["campaigns"]
    )
    return Config(
        simulation=Simulation(**raw["simulation"]),
        shoppers=Shoppers(**raw["shoppers"]),
        catalogue=Catalogue(**raw["catalogue"]),
        messages=Messages(**raw["messages"]),
        browsing=Browsing(**raw["browsing"]),
        buying=Buying(**raw["buying"]),
        campaigns=campaigns,
    )


def load_config() -> Config:
    path = files("ghost_shoppers") / "default.toml"
    return parse_config(path.read_text(encoding="utf-8"))
