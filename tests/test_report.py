from ghost_shoppers.config import Config
from ghost_shoppers.events import Event, EventType
from ghost_shoppers.population import create_population
from ghost_shoppers.report import Summary, across_seeds, comparison, rupees, summarise
from ghost_shoppers.world import run_worlds


def test_summary_matches_a_hand_calculated_case() -> None:
    events = [
        Event("w", 0, 1, 0, EventType.MESSAGE_SENT),
        Event("w", 1, 1, 0, EventType.UNSUBSCRIBED),
        Event("w", 2, 1, 0, EventType.ORDERED, 3, 90_000, 60_000),
        Event("w", 3, 2, 1, EventType.ORDERED, 3, 90_000, 60_000),
        Event("w", 4, 2, 2, EventType.ORDERED, 5, 45_050, 50_000),
        Event("w", 5, 2, 4, EventType.STOCKOUT, 3),
    ]
    assert summarise(events, starting_stock=2) == Summary(
        orders=3,
        revenue_paise=225_050,
        profit_paise=55_050,
        lost_orders=1,
        products_sold_out=1,
        unsubscribes=1,
    )


def test_profit_adds_up_from_individual_orders(config: Config) -> None:
    """Recalculate each order from the catalogue, not from the event's amounts."""
    products = create_population(config, 42)
    results = run_worlds(config, 42)
    for campaign in config.campaigns:
        events = results[campaign.name].events
        profit = 0
        for event in events:
            if event.type is EventType.ORDERED:
                price = int(products.price_paise[event.product])
                paid = (price * (100 - campaign.discount_percent) + 50) // 100
                profit += paid - int(products.cost_paise[event.product])
        assert profit != 0
        assert summarise(events, 30).profit_paise == profit


def test_rupees_are_rounded_for_display() -> None:
    assert rupees(123_456_750) == "₹1,234,568"
    assert rupees(-5_000) == "-₹50"
    assert rupees(5_000, signed=True) == "+₹50"
    assert rupees(0, signed=True) == "₹0"


def test_comparison_shows_change_from_the_first_world() -> None:
    text = comparison(
        {
            "none": Summary(10, 1000, 500, 0, 0, 0),
            "sale": Summary(12, 900, 300, 1, 1, 2),
        }
    )
    assert text.splitlines()[-1].split() == (
        ["sale", "vs", "none", "+2", "-₹1", "-₹2", "+1", "+1", "+2"]
    )


def test_seed_summary_shows_average_range_and_gains() -> None:
    def run(base: int, sale: int) -> dict[str, Summary]:
        return {
            "none": Summary(1, 0, base, 0, 0, 0),
            "sale": Summary(1, 0, sale, 0, 0, 0),
        }

    text = across_seeds([run(10_000, 16_000), run(10_000, 8_000), run(0, 5_000)])
    assert text.splitlines()[-1].split() == (
        ["sale", "vs", "none", "+₹30", "-₹20", "+₹60", "2", "of", "3"]
    )
