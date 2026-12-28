"""Runs one campaign, day by day, on its own copy of shoppers and stock."""

from dataclasses import dataclass

import numpy as np

from ghost_shoppers.config import Campaign, Config
from ghost_shoppers.draws import Decision, Draws
from ghost_shoppers.events import Event, EventType
from ghost_shoppers.model import (
    browse_chance,
    buy_chance,
    open_chance,
    unsubscribe_chance,
)
from ghost_shoppers.population import Population, create_population, percent_of


@dataclass(frozen=True)
class WorldResult:
    events: tuple[Event, ...]
    stock_left: np.ndarray
    budget_left: np.ndarray


class World:
    def __init__(
        self, campaign: Campaign, population: Population, draws: Draws, config: Config
    ) -> None:
        self.campaign = campaign
        self.people = population
        self.draws = draws
        self.config = config
        self.price_paid = percent_of(
            population.price_paise, 100 - campaign.discount_percent
        )
        self.stock = population.stock.copy()
        self.budget = population.budget_paise.copy()
        self.fatigue = np.zeros(len(self.budget))
        self.subscribed = np.ones(len(self.budget), dtype=bool)
        self.events: list[Event] = []

    def run(self) -> WorldResult:
        for day in range(1, self.config.simulation.days + 1):
            opened = self._send_messages(day)
            browsing, product = self._browse(day, opened)
            self._buy(day, browsing, product)
        return WorldResult(tuple(self.events), self.stock, self.budget)

    def _record(self, day: int, shopper: int, type: EventType, **details: int) -> None:
        self.events.append(
            Event(
                self.campaign.name, len(self.events), day, int(shopper), type, **details
            )
        )

    def _send_messages(self, day: int) -> np.ndarray:
        """Send the day's message, if any, and return who opened it."""
        messages = self.config.messages
        self.fatigue *= messages.fatigue_kept_per_day
        if day not in self.campaign.message_days:
            return np.zeros(len(self.budget), dtype=bool)

        sent = self.subscribed.copy()
        self.fatigue[sent] += self.people.fatigue_per_message[sent]
        np.minimum(self.fatigue, 1, out=self.fatigue)
        open_draw = self.draws.on_day(Decision.OPEN, day)
        leave_draw = self.draws.on_day(Decision.UNSUBSCRIBE, day)
        opened = sent & (open_draw < open_chance(self.fatigue, messages))
        leaving = sent & (leave_draw < unsubscribe_chance(self.fatigue, messages))
        self.subscribed &= ~leaving

        for shopper in np.flatnonzero(sent):
            self._record(day, shopper, EventType.MESSAGE_SENT)
            reaction = EventType.OPENED if opened[shopper] else EventType.IGNORED
            self._record(day, shopper, reaction)
            if leaving[shopper]:
                self._record(day, shopper, EventType.UNSUBSCRIBED)
        return opened

    def _browse(self, day: int, opened: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Return who browses, and which product each shopper would look at."""
        browsing_config = self.config.browsing
        per_category = self.config.catalogue.products_per_category
        browse_draw = self.draws.on_day(Decision.BROWSE, day)
        browsing = browse_draw < browse_chance(opened, browsing_config)

        favourite_draw = self.draws.on_day(Decision.USE_FAVOURITE, day)
        product_draw = self.draws.on_day(Decision.PRODUCT, day)
        product = np.where(
            favourite_draw < browsing_config.favourite_share,
            self.people.favourite_category * per_category
            + (product_draw * per_category).astype(np.int64),
            (product_draw * len(self.stock)).astype(np.int64),
        )
        for shopper in np.flatnonzero(browsing):
            self._record(day, shopper, EventType.BROWSED, product=int(product[shopper]))
        return browsing, product

    def _buy(self, day: int, browsing: np.ndarray, product: np.ndarray) -> None:
        # Each shopper tries to buy at most once a day, so one shopper's
        # purchase can't affect another's chance, only whether stock is left.
        chance = buy_chance(
            self.people.product_category[product] == self.people.favourite_category,
            self.people.sensitivity,
            self.campaign.discount_percent,
            self.price_paid[product],
            self.budget,
            self.config.buying,
        )
        buyers = np.flatnonzero(
            browsing & (self.draws.on_day(Decision.BUY, day) < chance)
        )
        # The day's first arrivals are served first. Ties go to the lower number.
        arrival = self.draws.on_day(Decision.ARRIVAL, day)
        for shopper in buyers[np.lexsort((buyers, arrival[buyers]))]:
            self._sell(day, shopper, int(product[shopper]))

    def _sell(self, day: int, shopper: int, product: int) -> None:
        if self.stock[product] == 0:
            self._record(day, shopper, EventType.STOCKOUT, product=product)
            return
        paid = int(self.price_paid[product])
        self.stock[product] -= 1
        self.budget[shopper] -= paid
        self._record(
            day,
            shopper,
            EventType.ORDERED,
            product=product,
            paid_paise=paid,
            cost_paise=int(self.people.cost_paise[product]),
        )


def run_worlds(config: Config, seed: int) -> dict[str, WorldResult]:
    """Run every campaign on the same shoppers, stock and random draws."""
    population = create_population(config, seed)
    draws = Draws(seed, config.simulation.shoppers, config.simulation.days)
    return {
        campaign.name: World(campaign, population, draws, config).run()
        for campaign in config.campaigns
    }
