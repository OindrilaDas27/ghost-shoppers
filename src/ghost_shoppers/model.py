"""The chance formulas. They hold no state and draw no random numbers."""

import numpy as np

from ghost_shoppers.config import Browsing, Buying, Messages


def open_chance(fatigue: np.ndarray, messages: Messages) -> np.ndarray:
    return messages.open_base * (1 - fatigue)


def unsubscribe_chance(fatigue: np.ndarray, messages: Messages) -> np.ndarray:
    return messages.unsubscribe_base * fatigue


def browse_chance(opened: np.ndarray, browsing: Browsing) -> np.ndarray:
    return np.where(opened, browsing.after_open, browsing.base)


def buy_chance(
    is_favourite: np.ndarray,
    sensitivity: np.ndarray,
    discount_percent: int,
    price_paid: np.ndarray,
    budget_left: np.ndarray,
    buying: Buying,
) -> np.ndarray:
    """Return a logistic chance of buying, or 0 if the shopper can't afford it."""
    budget_share = np.divide(
        price_paid, budget_left, out=np.zeros(len(price_paid)), where=budget_left > 0
    )
    score = (
        buying.base_score
        + buying.favourite_bonus * is_favourite
        + sensitivity * (discount_percent / 10)
        - buying.price_weight * budget_share
    )
    # Unaffordable items can have huge scores, so leave them out of exp().
    affordable = price_paid <= budget_left
    return np.where(affordable, 1 / (1 + np.exp(-np.where(affordable, score, 0))), 0)
